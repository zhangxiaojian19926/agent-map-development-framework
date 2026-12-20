import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / 'skill/project-shell-bootstrap'
SYNC = SKILL / 'scripts/sync-latest.py'
ROUTE = SKILL / 'scripts/route-workflow.py'
GUIDE = ROOT / 'docs/guide/workflow-guide.md'

GIT_ENV = {
    'GIT_AUTHOR_NAME': 'Tester', 'GIT_AUTHOR_EMAIL': 'tester@example.com',
    'GIT_COMMITTER_NAME': 'Tester', 'GIT_COMMITTER_EMAIL': 'tester@example.com',
    'GIT_TERMINAL_PROMPT': '0',
}


def git(cwd, *args, check=True):
    env = dict(os.environ)
    env.update(GIT_ENV)
    completed = subprocess.run(['git', '-C', str(cwd), *args],
                               capture_output=True, text=True, env=env)
    if check and completed.returncode != 0:
        raise AssertionError('git %s failed: %s' % (' '.join(args), completed.stderr or completed.stdout))
    return completed


def snapshot(root):
    result = {}
    for path in sorted(Path(root).rglob('*')):
        if path.is_file():
            result[path.relative_to(root).as_posix()] = path.read_bytes()
    return result


class SyncLatestTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix='shell-sync-test-'))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def make_distribution(self, path):
        path.mkdir(parents=True, exist_ok=True)
        (path / 'tools').mkdir()
        (path / 'tools/framework').write_text('#!/usr/bin/env python3\n', encoding='utf-8')
        (path / 'framework-manifest.json').write_text('{"files": {}}\n', encoding='utf-8')
        return path

    def init_repo(self, path, with_remote=True):
        self.make_distribution(path)
        git(path, 'init', '-q')
        git(path, 'symbolic-ref', 'HEAD', 'refs/heads/main')
        git(path, 'add', '-A')
        git(path, 'commit', '-q', '-m', 'initial')
        return path

    def seed_remote(self):
        origin = self.tmp / 'origin.git'
        git(self.tmp, 'init', '-q', '--bare', str(origin))
        git(origin, 'symbolic-ref', 'HEAD', 'refs/heads/main')
        seed = self.init_repo(self.tmp / 'seed')
        git(seed, 'remote', 'add', 'origin', str(origin))
        git(seed, 'push', '-q', '-u', 'origin', 'main')
        return origin, seed

    def push_commit(self, seed, name, content):
        target = seed / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding='utf-8')
        git(seed, 'add', '-A')
        git(seed, 'commit', '-q', '-m', 'update ' + name)
        git(seed, 'push', '-q', 'origin', 'main')
        return git(seed, 'rev-parse', 'HEAD').stdout.strip()

    def clone_customer(self, origin):
        customer = self.tmp / 'customer'
        git(self.tmp, 'clone', '-q', str(origin), str(customer))
        return customer

    def run_sync(self, *args):
        completed = subprocess.run([sys.executable, '-B', str(SYNC), *args],
                                   capture_output=True, text=True)
        return completed.returncode, json.loads(completed.stdout)

    def test_current_then_updated_then_current(self):
        origin, seed = self.seed_remote()
        customer = self.clone_customer(origin)
        code, payload = self.run_sync('--framework', str(customer))
        self.assertEqual((code, payload['status']), (0, 'CURRENT'))

        new_head = self.push_commit(seed, 'docs/note.md', 'v2\n')
        code, payload = self.run_sync('--framework', str(customer))
        self.assertEqual((code, payload['status']), (0, 'UPDATED'))
        self.assertEqual(payload['after'], new_head)
        self.assertTrue(payload['updated'])
        self.assertEqual((customer / 'docs/note.md').read_text(encoding='utf-8'), 'v2\n')
        self.assertEqual(git(customer, 'rev-parse', 'HEAD').stdout.strip(), new_head)

        code, payload = self.run_sync('--framework', str(customer))
        self.assertEqual((code, payload['status']), (0, 'CURRENT'))

    def test_check_reports_behind_without_merging(self):
        origin, seed = self.seed_remote()
        customer = self.clone_customer(origin)
        new_head = self.push_commit(seed, 'docs/note.md', 'v2\n')
        before = git(customer, 'rev-parse', 'HEAD').stdout.strip()
        code, payload = self.run_sync('--framework', str(customer), '--check')
        self.assertEqual((code, payload['status']), (0, 'BEHIND'))
        self.assertEqual(payload['remote_head'], new_head)
        self.assertFalse(payload['updated'])
        self.assertEqual(git(customer, 'rev-parse', 'HEAD').stdout.strip(), before)
        self.assertFalse((customer / 'docs/note.md').exists())

    def test_dirty_worktree_is_refused_without_overwrite(self):
        origin, seed = self.seed_remote()
        customer = self.clone_customer(origin)
        self.push_commit(seed, 'docs/note.md', 'remote\n')
        manifest = customer / 'framework-manifest.json'
        manifest.write_text('{"files": {"local": 1}}\n', encoding='utf-8')
        code, payload = self.run_sync('--framework', str(customer))
        self.assertEqual((code, payload['status']), (3, 'DIRTY'))
        self.assertIn('framework-manifest.json', payload['changed_files'])
        self.assertEqual(manifest.read_text(encoding='utf-8'), '{"files": {"local": 1}}\n')
        self.assertFalse((customer / 'docs/note.md').exists())

    def test_diverged_history_is_refused(self):
        origin, seed = self.seed_remote()
        customer = self.clone_customer(origin)
        manifest = customer / 'framework-manifest.json'
        manifest.write_text('{"files": {"local": 1}}\n', encoding='utf-8')
        git(customer, 'add', '-A')
        git(customer, 'commit', '-q', '-m', 'local change')
        local_head = git(customer, 'rev-parse', 'HEAD').stdout.strip()
        self.push_commit(seed, 'docs/note.md', 'remote\n')
        code, payload = self.run_sync('--framework', str(customer))
        self.assertEqual((code, payload['status']), (3, 'DIVERGED'))
        self.assertEqual(git(customer, 'rev-parse', 'HEAD').stdout.strip(), local_head)
        self.assertFalse((customer / 'docs/note.md').exists())

    def test_ahead_is_reported_without_rewriting_local(self):
        origin, seed = self.seed_remote()
        customer = self.clone_customer(origin)
        (customer / 'extra.md').write_text('local commit\n', encoding='utf-8')
        git(customer, 'add', '-A')
        git(customer, 'commit', '-q', '-m', 'local ahead')
        local_head = git(customer, 'rev-parse', 'HEAD').stdout.strip()
        code, payload = self.run_sync('--framework', str(customer))
        self.assertEqual((code, payload['status']), (0, 'AHEAD'))
        self.assertEqual(payload['after'], local_head)
        self.assertFalse(payload['updated'])

    def test_missing_git_upstream_or_framework_are_reported(self):
        plain = self.make_distribution(self.tmp / 'plain')
        code, payload = self.run_sync('--framework', str(plain))
        self.assertEqual((code, payload['status']), (3, 'NO_GIT'))

        repo = self.init_repo(self.tmp / 'nolocal')
        code, payload = self.run_sync('--framework', str(repo))
        self.assertEqual((code, payload['status']), (3, 'NO_UPSTREAM'))

        origin, _ = self.seed_remote()
        other = self.clone_customer(origin)
        git(other, 'remote', 'rename', 'origin', 'upstream')
        git(other, 'branch', '--unset-upstream', check=False)
        code, payload = self.run_sync('--framework', str(other))
        self.assertEqual((code, payload['status']), (3, 'NO_UPSTREAM'))
        code, payload = self.run_sync('--framework', str(other), '--remote', 'upstream')
        self.assertEqual((code, payload['status']), (0, 'CURRENT'))

        code, payload = self.run_sync('--framework', str(self.tmp / 'missing-dist'))
        self.assertEqual((code, payload['status']), (2, 'NO_FRAMEWORK'))

    def test_fetch_failure_keeps_local_checkout(self):
        origin, seed = self.seed_remote()
        customer = self.clone_customer(origin)
        before = git(customer, 'rev-parse', 'HEAD').stdout.strip()
        git(customer, 'remote', 'set-url', 'origin', str(self.tmp / 'gone.git'))
        code, payload = self.run_sync('--framework', str(customer))
        self.assertEqual((code, payload['status']), (4, 'FETCH_FAILED'))
        self.assertEqual(git(customer, 'rev-parse', 'HEAD').stdout.strip(), before)


class RouteWorkflowTests(unittest.TestCase):
    SCENARIOS = [
        ('init', 'flow-01', '初始化工程。'),
        ('audit', 'flow-02', '先别改任何文件'),
        ('doc', 'flow-02', '只改文档'),
        ('spec-fix', 'flow-02', '<change 名> 里的场景 <Scenario ID> 实际表现和规格不符'),
        ('design-discussion', 'flow-02', '我们先谈方案'),
        ('new-behavior', 'flow-02', '我要加一个新行为'),
        ('module-lifecycle', 'flow-03', '模块结构要变'),
        ('shell-upgrade', 'flow-04', '公共工程壳发布了新版本'),
        ('knowledge-query', 'flow-05', '写代码前先查一下知识库'),
        ('knowledge-return', 'flow-05', '这个问题已经验证解决了'),
        ('reverse', 'flow-06', '我明确要求逆向'),
        ('product-recon', 'flow-07', '把刚才的观察证据整理'),
        ('design-handoff', 'flow-08', '把产品视图转成待确认'),
        ('gap-track', 'flow-09', '<change 名> 的规格已批准、代码也写完了'),
        ('market-research', 'flow-10', '我需要'),
        ('package-register', 'flow-13', '已经构建出 dist/ 了'),
        ('candidate', 'flow-11', '产物已登记'),
        ('channel', 'flow-12', '候选已 READY'),
        ('shell-ci', 'flow-14', '我在改公共工程壳本身'),
        ('shell-release', 'flow-15', '公共壳有未发布内容'),
        ('release', 'flow-13', '已经构建出 dist/ 了'),
    ]

    def run_route(self, *args, cwd=None):
        completed = subprocess.run([sys.executable, '-B', str(ROUTE), *args],
                                   capture_output=True, text=True, cwd=cwd)
        return completed.returncode, json.loads(completed.stdout)

    def test_every_workflow_is_recommended_with_verbatim_prompt(self):
        guide = GUIDE.read_text(encoding='utf-8')
        reached = set()
        for intent, expected_flow, prompt_prefix in self.SCENARIOS:
            with self.subTest(intent=intent):
                code, payload = self.run_route('--intent', intent, '--initialized', 'yes')
                self.assertEqual(code, 0)
                self.assertEqual(payload['flow'], expected_flow)
                self.assertEqual(payload['flow_skill'], 'skill/flows/%s/SKILL.md' % expected_flow)
                self.assertTrue((ROOT / payload['flow_skill']).is_file())
                flow_front = (ROOT / payload['flow_skill']).read_text(encoding='utf-8').split('---', 2)[1]
                self.assertIn('name: ' + expected_flow, flow_front)
                self.assertIn(payload['prompt'], guide)
                self.assertTrue(payload['prompt'].startswith(prompt_prefix),
                                payload['prompt'][:40])
                self.assertFalse(payload['executes'])
                self.assertEqual(payload['next_step'], 'RECOMMEND_ONLY')
                reached.add(payload['flow'])
        self.assertEqual(reached, {'flow-%02d' % number for number in range(1, 16)})

    def test_reverse_and_release_chains_are_reported(self):
        _, reverse = self.run_route('--intent', 'reverse', '--initialized', 'yes')
        self.assertEqual(reverse['next_flows'], ['flow-07', 'flow-08'])
        _, release = self.run_route('--intent', 'release', '--initialized', 'yes')
        self.assertEqual(release['next_flows'], ['flow-11', 'flow-12'])
        _, shell_ci = self.run_route('--intent', 'shell-ci', '--initialized', 'yes')
        self.assertEqual(shell_ci['next_flows'], ['flow-15'])

    def test_uninitialized_target_forces_workflow_one(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary)
            code, payload = self.run_route('--intent', 'audit', '--target', str(target))
            self.assertEqual((code, payload['flow']), (0, 'flow-01'))
            self.assertFalse(payload['initialized'])
            (target / 'framework-project.json').write_text('{}\n', encoding='utf-8')
            code, payload = self.run_route('--intent', 'audit', '--target', str(target))
            self.assertEqual((code, payload['flow']), (0, 'flow-02'))
            self.assertTrue(payload['initialized'])

    def test_routing_is_read_only(self):
        with tempfile.TemporaryDirectory() as temporary:
            target = Path(temporary) / 'project'
            target.mkdir()
            (target / 'framework-project.json').write_text('{"project": "demo"}\n', encoding='utf-8')
            (target / 'source.txt').write_text('keep\n', encoding='utf-8')
            before = snapshot(temporary)
            code, payload = self.run_route('--intent', 'new-behavior', '--target', str(target),
                                           cwd=temporary)
            self.assertEqual(code, 0)
            self.assertEqual(payload['flow'], 'flow-02')
            self.assertEqual(snapshot(temporary), before)

    def test_unknown_and_missing_intent_fail_without_writes(self):
        code, payload = self.run_route('--intent', 'no-such-intent', '--initialized', 'yes')
        self.assertEqual(code, 2)
        self.assertIn('unknown intent', payload['error'])
        completed = subprocess.run([sys.executable, '-B', str(ROUTE), '--initialized', 'yes'],
                                   capture_output=True, text=True)
        self.assertEqual(completed.returncode, 2)

    def test_list_intents_covers_all_workflows(self):
        code, payload = self.run_route('--list-intents')
        self.assertEqual(code, 0)
        flows = {item['flow'] for item in payload['intents']}
        self.assertEqual(flows, {'flow-%02d' % number for number in range(1, 16)})

    def test_skill_contract_keeps_recommendation_separate_from_start(self):
        text = (SKILL / 'SKILL.md').read_text(encoding='utf-8')
        front = text.split('---', 2)[1]
        self.assertIn('name: project-shell-bootstrap', front)
        self.assertIn('sync-latest.py', text)
        self.assertIn('route-workflow.py', text)
        self.assertIn('推荐不等于启动', text)
        self.assertIn('不得执行推荐工作流中的任何动作', text)
        self.assertIn('executes=false', text)
        self.assertIn('git merge --ff-only', text)


if __name__ == '__main__':
    unittest.main()
