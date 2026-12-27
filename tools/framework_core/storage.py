"""Owned file transactions. Never roll back unrelated or edited files."""
from contextlib import contextmanager
from contextvars import ContextVar
import hashlib
import json
import os
from pathlib import Path
import stat
import tempfile

from .config import encoded, identity

_held_root = ContextVar('framework_write_lock', default=None)

# A file written for the project is readable by the team. Local machine state
# stays private because the layout contract keeps it out of shared facts.
DEFAULT_FILE_MODE = 0o644
PRIVATE_FILE_MODE = 0o600
LOCAL_STATE_PREFIX = '.framework/local-state/'


def safe_path(root, rel):
    root = Path(root).absolute()
    if root.is_symlink():
        raise ValueError('SYMLINK: ' + str(root))
    root = root.resolve()
    rel = Path(rel)
    if rel.is_absolute() or '..' in rel.parts:
        raise ValueError('PATH_ESCAPE: ' + str(rel))
    target = root / rel
    for part in (target, *target.parents):
        if part.is_symlink():
            raise ValueError('SYMLINK: ' + str(part))
        if part == root:
            break
    if not target.resolve().is_relative_to(root.resolve()):
        raise ValueError('PATH_ESCAPE: ' + str(rel))
    return target


def fingerprint(path):
    if path.is_symlink():
        raise ValueError('SYMLINK: ' + str(path))
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.exists() else None


def default_mode(rel):
    """The mode a file gets when the caller does not state one."""
    if str(rel).replace(os.sep, '/').startswith(LOCAL_STATE_PREFIX):
        return PRIVATE_FILE_MODE
    return DEFAULT_FILE_MODE


def current_mode(path):
    """The permission bits of a file, or None when it does not exist."""
    try:
        return stat.S_IMODE(os.stat(path).st_mode)
    except OSError:
        return None


def atomic(root, rel, content, mode=None):
    path = safe_path(root, rel)
    path.parent.mkdir(parents=True, exist_ok=True)
    path = safe_path(root, rel)
    target = default_mode(rel) if mode is None else mode
    fd, tmp = tempfile.mkstemp(prefix='.framework-tmp-', dir=str(path.parent))
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        # mkstemp creates 0600 and os.replace keeps the temporary file's mode.
        # The permission has to be set on the temporary file, before the swap.
        os.chmod(tmp, target)
        safe_path(root, rel)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


@contextmanager
def project_lock(root):
    path = safe_path(root, '.framework/local-state/lock')
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        raise ValueError('LOCKED: another writer or interrupted run; inspect lock owner before removal')
    try:
        with os.fdopen(fd, 'w') as stream:
            stream.write(str(os.getpid()))
        token = _held_root.set(Path(root).resolve())
        try:
            yield
        finally:
            _held_root.reset(token)
    finally:
        path.unlink()


def apply_files(root, changes, run_id, locked=False):
    locked = locked or _held_root.get() == Path(root).resolve()
    if not locked:
        with project_lock(root):
            return apply_files(root, changes, run_id, locked=True)
    identity(run_id)
    journal = '.framework/local-state/runs/' + run_id + '.json'
    for change in changes:
        path = safe_path(root, change['path'])
        actual = fingerprint(path)
        after = None if change.get('delete') else hashlib.sha256(change['content'].encode()).hexdigest()
        if actual not in (change['before_sha256'], after):
            raise ValueError('CONFLICT: ' + change['path'])
    record = {'schema_version': 1, 'run_id': run_id, 'changes': changes, 'completed': [], 'status': 'APPLYING'}
    atomic(root, journal, encoded(record), mode=PRIVATE_FILE_MODE)
    for change in changes:
        path = safe_path(root, change['path'])
        actual = fingerprint(path)
        after = None if change.get('delete') else hashlib.sha256(change['content'].encode()).hexdigest()
        if actual != after:
            if actual != change['before_sha256']:
                raise ValueError('CONFLICT: ' + change['path'])
            if change.get('delete'):
                path.unlink()
            else:
                atomic(root, change['path'], change['content'], mode=change.get('mode'))
        else:
            # The content already matches. A stated mode still has to be applied,
            # because the file may have been written with the wrong permission.
            mode = change.get('mode')
            if mode is not None and current_mode(path) != mode:
                os.chmod(path, mode)
        record['completed'].append({'path': change['path'], 'sha256': after})
        atomic(root, journal, encoded(record), mode=PRIVATE_FILE_MODE)
    record['status'] = 'COMPLETE'
    atomic(root, journal, encoded(record), mode=PRIVATE_FILE_MODE)
    return record


def resume_run(root, run_id, consent):
    if 'write' not in consent:
        raise ValueError('CONSENT_REQUIRED: write')
    identity(run_id)
    path = safe_path(root, '.framework/local-state/runs/' + run_id + '.json')
    record = json.loads(path.read_text())
    if record.get('schema_version') != 1 or record.get('run_id') != run_id:
        raise ValueError('INVALID_JOURNAL')
    if run_id.startswith('analysis-final-'):
        # An interrupted publication is still analysis: recheck current grants
        # and version binding, not merely permission to write old journal bytes.
        from .analysis_batches import checked_session
        from .handoff import require
        require(consent)
        checked_session(root, run_id[len('analysis-final-'):])
    for change in record['changes']:
        parts = Path(change['path']).parts
        if '.git' in parts:
            # Hook location/worktree ownership must be re-planned, not replayed from a journal.
            raise ValueError('CONSENT_REQUIRED: use refresh --allow hooks to revalidate hook scope')
        if Path(change['path']).name == 'codegraph.json' and 'index' not in consent:
            raise ValueError('CONSENT_REQUIRED: index')
    for item in record['completed']:
        if fingerprint(safe_path(root, item['path'])) != item['sha256']:
            raise ValueError('CONFLICT: ' + item['path'])
    return apply_files(root, record['changes'], run_id)


def read_json(root, rel, default=None):
    p = safe_path(root, rel)
    return json.loads(p.read_text()) if p.exists() else default


def owned_changes(root, outputs, deletions=(), modes=None):
    """Generator owns only hashes it wrote. Existing manual content is a conflict.

    `modes` states the permission each output should end up with. A file whose
    content already matches still produces a change when its permission does
    not, so that an install copy written with the wrong mode can be repaired.
    """
    registry = read_json(root, '.framework/local-state/owned.json', {})
    modes = modes or {}
    changes = []
    for rel, content in sorted(outputs.items()):
        actual = fingerprint(safe_path(root, rel))
        after = hashlib.sha256(content.encode()).hexdigest()
        mode = modes.get(rel)
        if actual == after:
            registry[rel] = after
            if mode is not None and current_mode(safe_path(root, rel)) != mode:
                changes.append({'path': rel, 'before_sha256': actual, 'content': content, 'mode': mode})
            continue
        if actual is not None and registry.get(rel) != actual:
            raise ValueError('CONFLICT: ' + rel)
        change = {'path': rel, 'before_sha256': actual, 'content': content}
        if mode is not None:
            change['mode'] = mode
        changes.append(change)
        registry[rel] = after
    for rel in sorted(set(deletions)):
        actual = fingerprint(safe_path(root, rel))
        if actual is not None and registry.get(rel) != actual:
            raise ValueError('CONFLICT: ' + rel)
        if actual is not None:
            changes.append({'path': rel, 'before_sha256': actual, 'delete': True})
        registry.pop(rel, None)
    rel = '.framework/local-state/owned.json'
    content = encoded(registry)
    if fingerprint(safe_path(root, rel)) != hashlib.sha256(content.encode()).hexdigest():
        changes.append({'path': rel, 'before_sha256': fingerprint(safe_path(root, rel)), 'content': content})
    return changes
