#!/usr/bin/env python3
"""Fetch the framework distribution's remote and fast-forward the local checkout.

Only git fetch plus git merge --ff-only are allowed. Local commits and dirty
tracked files are never discarded. The command prints one JSON object.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


SCHEMA = 'project-shell-sync/v1'


def run_git(root, *args, check=False):
    env = dict(os.environ)
    env.setdefault('GIT_TERMINAL_PROMPT', '0')
    env.setdefault('LC_ALL', 'C')
    completed = subprocess.run(
        ['git', '-C', str(root), *args],
        capture_output=True, text=True, env=env)
    if check and completed.returncode != 0:
        raise RuntimeError((completed.stderr or completed.stdout).strip())
    return completed


def report(status, message, **fields):
    payload = {'schema': SCHEMA, 'status': status, 'message': message}
    payload.update(fields)
    return payload


def framework_root(explicit):
    if explicit:
        root = Path(explicit).expanduser().resolve()
    else:
        root = Path(__file__).resolve().parents[3]
    if not (root / 'tools/framework').is_file() or not (root / 'framework-manifest.json').is_file():
        return None
    return root


def upstream_for(root, branch, explicit_remote):
    if explicit_remote:
        remote = explicit_remote
    else:
        configured = run_git(root, 'config', '--get', 'branch.%s.remote' % branch)
        remote = configured.stdout.strip() if configured.returncode == 0 else ''
        if not remote or remote == '.':
            return None, None
    check = run_git(root, 'remote', 'get-url', remote)
    if check.returncode != 0:
        return remote, None
    return remote, branch


def rev(root, ref):
    completed = run_git(root, 'rev-parse', '--verify', ref)
    return completed.stdout.strip() if completed.returncode == 0 else None


def is_ancestor(root, ancestor, descendant):
    return run_git(root, 'merge-base', '--is-ancestor', ancestor, descendant).returncode == 0


def sync(root, remote_arg, branch_arg, check_only):
    fields = {'framework': str(root)}
    inside = run_git(root, 'rev-parse', '--is-inside-work-tree')
    if inside.returncode != 0 or inside.stdout.strip() != 'true':
        return report('NO_GIT', '分发目录不是 Git 工作树，无法拉取远程最新内容', **fields), 3
    branch = branch_arg
    if not branch:
        current = run_git(root, 'symbolic-ref', '--short', '-q', 'HEAD')
        branch = current.stdout.strip() if current.returncode == 0 else ''
    if not branch:
        return report('NO_BRANCH', '当前不在任何分支上；请先切回分支或传入 --branch', **fields), 3
    fields['branch'] = branch
    remote, resolved_branch = upstream_for(root, branch, remote_arg)
    if remote is None:
        return report('NO_UPSTREAM', '当前分支没有配置上游远程；请设置上游或传入 --remote', **fields), 3
    fields['remote'] = remote
    if resolved_branch is None:
        return report('NO_REMOTE', '找不到远程仓库：%s' % remote, **fields), 3
    dirty = run_git(root, 'status', '--porcelain', '--untracked-files=no')
    if dirty.returncode != 0:
        return report('DIRTY', '无法读取工作树状态：%s' % (dirty.stderr or dirty.stdout).strip(), **fields), 3
    if dirty.stdout.strip():
        fields['changed_files'] = [line[3:] for line in dirty.stdout.splitlines() if line.strip()]
        return report('DIRTY', '工作树有未提交的受管改动，拒绝拉取以免覆盖；请先处理这些改动', **fields), 3
    before = rev(root, 'HEAD')
    if before is None:
        return report('NO_HEAD', '当前分支还没有任何提交，无法拉取', **fields), 3
    fields['before'] = before
    fetched = run_git(root, 'fetch', '--quiet', remote, branch)
    if fetched.returncode != 0:
        fields['git_error'] = (fetched.stderr or fetched.stdout).strip()
        return report('FETCH_FAILED', '拉取远程失败，未改动本地内容', **fields), 4
    target = rev(root, 'FETCH_HEAD')
    if target is None:
        fields['git_error'] = 'FETCH_HEAD missing after fetch'
        return report('FETCH_FAILED', '拉取后没有可用的远程提交', **fields), 4
    fields['remote_head'] = target
    if target == before:
        fields['after'] = before
        fields['updated'] = False
        return report('CURRENT', '本地分发已是最新，无需更新', **fields), 0
    if is_ancestor(root, target, before):
        fields['after'] = before
        fields['updated'] = False
        return report('AHEAD', '本地领先远程，没有可拉取的新内容', **fields), 0
    if not is_ancestor(root, before, target):
        fields['updated'] = False
        return report('DIVERGED', '本地与远程已分叉，不能快进；拒绝改写本地历史', **fields), 3
    if check_only:
        fields['updated'] = False
        return report('BEHIND', '远程有更新，--check 模式不合并；去掉 --check 再执行', **fields), 0
    merged = run_git(root, 'merge', '--ff-only', '--quiet', 'FETCH_HEAD')
    if merged.returncode != 0:
        fields['git_error'] = (merged.stderr or merged.stdout).strip()
        fields['updated'] = False
        return report('MERGE_FAILED', '快进合并不成功，本地内容保持原样', **fields), 4
    after = rev(root, 'HEAD')
    fields['after'] = after
    fields['updated'] = True
    return report('UPDATED', '已快进到远程最新提交', **fields), 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--framework', help='框架分发根；默认取本技能所在仓库')
    parser.add_argument('--remote', help='远程名；默认取当前分支的上游远程')
    parser.add_argument('--branch', help='要拉取的分支；默认取当前分支')
    parser.add_argument('--check', action='store_true', help='只报告是否落后，不合并')
    args = parser.parse_args(argv)
    root = framework_root(args.framework)
    if root is None:
        payload = report('NO_FRAMEWORK', '找不到框架分发根（需要 tools/framework 与 framework-manifest.json）')
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 2
    payload, code = sync(root, args.remote, args.branch, args.check)
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return code


if __name__ == '__main__':
    sys.exit(main())
