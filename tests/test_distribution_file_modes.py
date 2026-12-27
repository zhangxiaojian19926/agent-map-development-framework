"""Distribution copies keep the source file mode.

`tempfile.mkstemp` creates 0600 files and `os.replace` keeps that mode, so
every file the framework wrote was owner-only and every distributed script
lost its execute bit. These tests pin the corrected behaviour at the seams
that caused it.
"""
import importlib.machinery
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))

from framework_core.generation import generation_changes
from framework_core.storage import apply_files, atomic, fingerprint, owned_changes

REPO = Path(__file__).resolve().parents[1]
CHECKER = REPO / 'tools/check-framework'


def load_checker():
    loader = importlib.machinery.SourceFileLoader('mode_checker', str(CHECKER))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def mode_of(path):
    return stat.S_IMODE(os.stat(path).st_mode)


class AtomicModeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_written_document_is_group_readable(self):
        atomic(self.root, 'docs/project/overview.md', '# Overview\n')
        self.assertEqual(mode_of(self.root / 'docs/project/overview.md'), 0o644)

    def test_local_state_stays_private(self):
        atomic(self.root, '.framework/local-state/owned.json', '{}\n')
        self.assertEqual(mode_of(self.root / '.framework/local-state/owned.json'), 0o600)

    def test_explicit_mode_is_applied(self):
        atomic(self.root, 'skill/demo/scripts/run.sh', '#!/bin/sh\n', mode=0o755)
        self.assertEqual(mode_of(self.root / 'skill/demo/scripts/run.sh'), 0o755)

    def test_rewrite_keeps_the_requested_mode(self):
        atomic(self.root, 'skill/demo/scripts/run.sh', '#!/bin/sh\n', mode=0o755)
        atomic(self.root, 'skill/demo/scripts/run.sh', '#!/bin/sh\necho hi\n', mode=0o755)
        self.assertEqual(mode_of(self.root / 'skill/demo/scripts/run.sh'), 0o755)


class OwnedChangeModeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def test_same_content_with_wrong_mode_still_produces_a_change(self):
        target = self.root / 'skill/demo/scripts/run.sh'
        target.parent.mkdir(parents=True)
        target.write_text('#!/bin/sh\n')
        os.chmod(target, 0o644)
        changes = [change for change in owned_changes(
            self.root, {'skill/demo/scripts/run.sh': '#!/bin/sh\n'},
            modes={'skill/demo/scripts/run.sh': 0o755})
            if change['path'] == 'skill/demo/scripts/run.sh']
        self.assertEqual(len(changes), 1)
        self.assertEqual(changes[0]['mode'], 0o755)
        apply_files(self.root, changes, 'mode-fix')
        self.assertEqual(mode_of(target), 0o755)

    def test_matching_mode_produces_no_change(self):
        target = self.root / 'skill/demo/scripts/run.sh'
        target.parent.mkdir(parents=True)
        target.write_text('#!/bin/sh\n')
        os.chmod(target, 0o755)
        changes = [change for change in owned_changes(
            self.root, {'skill/demo/scripts/run.sh': '#!/bin/sh\n'},
            modes={'skill/demo/scripts/run.sh': 0o755})
            if change['path'] == 'skill/demo/scripts/run.sh']
        self.assertEqual(changes, [])

    def test_edited_content_is_still_a_conflict(self):
        target = self.root / 'docs/project/overview.md'
        target.parent.mkdir(parents=True)
        target.write_text('human edit\n')
        with self.assertRaises(ValueError):
            owned_changes(self.root, {'docs/project/overview.md': 'generated\n'},
                          modes={'docs/project/overview.md': 0o644})


class GenerationModeTests(unittest.TestCase):
    def test_installed_copy_keeps_the_execute_bit(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / 'target'
            root.mkdir()
            distribution = Path(d) / 'distribution'
            distribution.mkdir()
            manifest = json.loads((REPO / 'framework-manifest.json').read_text(encoding='utf-8'))
            shutil_copy = {
                rel: manifest['files'][rel]
                for rel in manifest['files']
                if rel.startswith(('skill/', 'templates/', 'tools/framework_core/', 'docs/framework/', 'docs/guide/'))
                or rel in ('AGENTS.md', 'BOOTSTRAP.md', 'README.md', 'LICENSE', 'THIRD_PARTY_NOTICES.md',
                           'docs/project-intake.md', 'docs/bootstrap.md', 'docs/integrations.md',
                           'tools/framework', 'tools/check-project')
            }
            for rel in shutil_copy:
                source = REPO / rel
                target = distribution / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(source.read_bytes())
                os.chmod(target, 0o755 if os.access(source, os.X_OK) else 0o644)
            (distribution / 'framework-manifest.json').write_text(
                json.dumps({'files': shutil_copy}), encoding='utf-8')
            changes = generation_changes(root, {'project_id': 'demo'}, distribution)
            apply_files(root, changes, 'generate')
            script = root / '.agent-framework/skill/llm-wiki/scripts/ingest.sh'
            self.assertTrue(script.is_file())
            self.assertTrue(os.access(script, os.X_OK), 'distributed script lost its execute bit')
            plain = root / '.agent-framework/skill/llm-wiki/SKILL.md'
            self.assertEqual(mode_of(plain), 0o644)


class CheckFrameworkModeTests(unittest.TestCase):
    def setUp(self):
        self.checker = load_checker()

    def test_missing_execute_bit_is_reported_with_its_path(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'skill/demo').mkdir(parents=True)
            script = root / 'skill/demo/run.sh'
            script.write_text('#!/bin/sh\n')
            os.chmod(script, 0o644)
            errors = self.checker.mode_errors(root, {'skill/demo/run.sh'}, {'skill/demo/run.sh'})
            self.assertTrue(any('skill/demo/run.sh' in error for error in errors), errors)

    def test_unexpected_execute_bit_is_reported(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'docs').mkdir(parents=True)
            doc = root / 'docs/readme.md'
            doc.write_text('# doc\n')
            os.chmod(doc, 0o755)
            errors = self.checker.mode_errors(root, {'docs/readme.md'}, set())
            self.assertTrue(any('docs/readme.md' in error for error in errors), errors)

    def test_matching_modes_report_no_error(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'skill/demo').mkdir(parents=True)
            script = root / 'skill/demo/run.sh'
            script.write_text('#!/bin/sh\n')
            os.chmod(script, 0o755)
            doc = root / 'skill/demo/readme.md'
            doc.write_text('# doc\n')
            os.chmod(doc, 0o644)
            self.assertEqual(self.checker.mode_errors(root, {'skill/demo/run.sh', 'skill/demo/readme.md'},
                                                     {'skill/demo/run.sh'}), [])

    def test_mode_check_does_not_write(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / 'skill/demo').mkdir(parents=True)
            script = root / 'skill/demo/run.sh'
            script.write_text('#!/bin/sh\n')
            os.chmod(script, 0o644)
            before = fingerprint(script)
            self.checker.mode_errors(root, {'skill/demo/run.sh'}, {'skill/demo/run.sh'})
            self.assertEqual(fingerprint(script), before)
            self.assertEqual(mode_of(script), 0o644)

    def test_distribution_declares_its_executable_files(self):
        manifest = json.loads((REPO / 'framework-manifest.json').read_text(encoding='utf-8'))
        declared = set(manifest['executables'])
        actual = set()
        for rel in manifest['files']:
            path = REPO / rel
            if path.is_file() and os.access(path, os.X_OK):
                actual.add(rel)
        self.assertEqual(declared, actual)
        self.assertIn('skill/llm-wiki/scripts/ingest.sh', declared)
        self.assertNotIn('skill/llm-wiki/SKILL.md', declared)


class InstalledCopyModeTests(unittest.TestCase):
    """The project side reports a copy that lost its execute bit."""

    def setUp(self):
        sys.path.insert(0, str(REPO / 'tools'))
        from framework_core.closure import distribution_mode_problems
        self.check = distribution_mode_problems
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)

    def install(self, executables):
        package = self.root / '.agent-framework'
        package.mkdir(parents=True)
        (package / 'framework-manifest.json').write_text(
            json.dumps({'executables': executables}), encoding='utf-8')
        for rel in executables:
            path = package / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('#!/bin/sh\n', encoding='utf-8')
            os.chmod(path, 0o755)

    def test_lost_execute_bit_is_reported(self):
        self.install(['skill/demo/run.sh'])
        os.chmod(self.root / '.agent-framework/skill/demo/run.sh', 0o644)
        problems = self.check(self.root)
        self.assertEqual(len(problems), 1)
        self.assertEqual(problems[0]['kind'], 'LOST_EXECUTABLE')
        self.assertIn('skill/demo/run.sh', problems[0]['detail'])

    def test_correct_copy_reports_no_problem(self):
        self.install(['skill/demo/run.sh'])
        self.assertEqual(self.check(self.root), [])

    def test_missing_file_is_reported(self):
        self.install(['skill/demo/run.sh'])
        (self.root / '.agent-framework/skill/demo/run.sh').unlink()
        problems = self.check(self.root)
        self.assertEqual(problems[0]['kind'], 'MISSING_FILE')

    def test_project_without_a_distribution_reports_nothing(self):
        self.assertEqual(self.check(self.root), [])

    def test_executable_the_package_never_ships_is_not_a_missing_copy(self):
        """The manifest lists every executable in the distribution, not only the
        ones the runtime package carries. A gate the shell keeps for itself must
        not be reported as an absent copy in every installed project."""
        package = self.root / '.agent-framework'
        package.mkdir(parents=True)
        (package / 'framework-manifest.json').write_text(
            json.dumps({'executables': ['skill/demo/run.sh', 'tools/check-framework']}), encoding='utf-8')
        shipped = package / 'skill/demo/run.sh'
        shipped.parent.mkdir(parents=True)
        shipped.write_text('#!/bin/sh\n', encoding='utf-8')
        os.chmod(shipped, 0o755)
        self.assertEqual(self.check(self.root), [])

    def test_a_copy_the_package_does_ship_still_reports_when_absent(self):
        """Narrowing the check must not turn a real gap into silence: a shipped
        executable that is absent from the package is still debt."""
        package = self.root / '.agent-framework'
        package.mkdir(parents=True)
        (package / 'framework-manifest.json').write_text(
            json.dumps({'executables': ['skill/demo/run.sh', 'tools/check-framework']}), encoding='utf-8')
        problems = self.check(self.root)
        self.assertEqual([item['kind'] for item in problems], ['MISSING_FILE'])
        self.assertIn('skill/demo/run.sh', problems[0]['detail'])

    def test_the_real_distribution_reports_no_phantom_copy(self):
        """A project installed from this distribution must start with no
        permission debt: every executable the manifest lists and the runtime
        package ships is present and executable, and the ones it does not ship
        are not reported as absent."""
        from framework_core.generation import (RUNTIME_DIRECTORIES, RUNTIME_DOC_FILES,
                                              RUNTIME_ROOT_FILES, RUNTIME_SHIPPED_FILES)
        manifest = json.loads((REPO / 'framework-manifest.json').read_text(encoding='utf-8'))
        shipped = tuple(RUNTIME_DIRECTORIES) + RUNTIME_ROOT_FILES + RUNTIME_DOC_FILES + RUNTIME_SHIPPED_FILES
        package = self.root / '.agent-framework'
        package.mkdir(parents=True)
        (package / 'framework-manifest.json').write_text(
            json.dumps({'executables': manifest['executables']}), encoding='utf-8')
        present = []
        for rel in manifest['executables']:
            if not (rel.startswith(shipped) or rel in shipped):
                continue
            path = package / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text('#!/bin/sh\n', encoding='utf-8')
            os.chmod(path, 0o755)
            present.append(rel)
        self.assertTrue(present, 'the runtime package ships executable scripts')
        self.assertEqual(self.check(self.root), [])


if __name__ == '__main__':
    unittest.main()
