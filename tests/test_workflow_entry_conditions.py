import importlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))

ROOT = Path(__file__).resolve().parents[1]


def write_json(path, value):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


class EntryConditionCase(unittest.TestCase):
    """每条路由在自己的进入条件成立时，能被机器判定单独选中。"""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.catalog = importlib.import_module('framework_core.workflows.catalog')

    def make_business(self):
        write_json(self.root / 'framework-project.json', {'project_id': 'demo', 'agent': 'current'})

    def make_shell(self):
        write_json(self.root / 'framework-manifest.json', {'schema': 'framework-manifest/v1', 'files': {}})

    def route(self, **request):
        body = {'schema': 'workflow-request/v1', 'operation': 'route'}
        body.update(request)
        return self.catalog.route(self.root, body)

    def ids(self, report, bucket):
        return [entry['id'] for entry in report['classification'][bucket]]


class FreshProjectEntryTest(EntryConditionCase):
    def test_empty_project_enters_the_bootstrap_route(self):
        """一个空目录加一次新行为请求，机器指向工程初始化。"""
        report = self.route(task_category='new_behavior', acceptance_impact='interface',
                            modifies_files=True)
        self.assertIn('flow-01', self.ids(report, 'main'))
        self.assertNotIn('flow-01', self.ids(report, 'needs_confirmation'))
        self.assertEqual(len(self.ids(report, 'main')), 1)

    def test_an_initialized_project_still_avoids_the_bootstrap_route(self):
        """已初始化工程的行为不变：初始化路由仍然不适用。"""
        self.make_business()
        report = self.route(task_category='new_behavior', acceptance_impact='interface',
                            modifies_files=True)
        self.assertNotIn('flow-01', self.ids(report, 'main'))
        self.assertIn('flow-01', self.ids(report, 'not_applicable'))


class ReverseChainEntryTest(EntryConditionCase):
    def test_an_explicit_reverse_request_enters_the_evidence_route(self):
        """明确要求逆向时，逆向取证是主路由，不再说成等条件满足。"""
        self.make_business()
        report = self.route(task_category='new_behavior', reverse_requested=True, modifies_files=False)
        self.assertIn('flow-06', self.ids(report, 'main'))
        for entry in report['classification']['main']:
            if entry['id'] == 'flow-06':
                self.assertNotIn('满足条件后进入', entry['why'])

    def test_the_reverse_chain_next_item_runs_evidence_then_handoff(self):
        """逆向链的下一项按取证、归并、交接排序。"""
        self.make_business()
        report = self.route(task_category='new_behavior', reverse_requested=True, modifies_files=False)
        joined = ' '.join(report['next_actions'])
        self.assertLess(joined.find('reverse'), joined.find('design-handoff') + 1)

    def test_a_plain_task_keeps_the_reverse_chain_out_of_main(self):
        """不带逆向要求的普通请求，逆向三条仍在条件桶里。"""
        self.make_business()
        report = self.route(task_category='new_behavior', acceptance_impact='interface',
                            modifies_files=True)
        for flow_id in ('flow-06', 'flow-07', 'flow-08'):
            self.assertNotIn(flow_id, self.ids(report, 'main'))


class OtherRouteEntryTest(EntryConditionCase):
    def test_module_lifecycle_owns_a_module_change(self):
        """模块结构变了，指向模块生命周期。"""
        self.make_business()
        report = self.route(task_category='new_behavior', acceptance_impact='none',
                            modifies_files=True, module_lifecycle=True)
        self.assertIn('flow-03', self.ids(report, 'main'))

    def test_shell_upgrade_owns_a_new_shell_version(self):
        """公共壳出新版要跟进，指向公共壳升级。"""
        self.make_business()
        report = self.route(task_category='new_behavior', acceptance_impact='none',
                            modifies_files=True, shell_upgrade=True)
        self.assertIn('flow-04', self.ids(report, 'main'))

    def test_parity_owns_an_approved_spec_with_implementation(self):
        """规格已批准且实现之后，指向差距追踪。"""
        self.make_business()
        report = self.route(task_category='new_behavior', acceptance_impact='none',
                            modifies_files=False, spec_approved=True, implemented=True)
        self.assertIn('flow-09', self.ids(report, 'main'))

    def test_market_research_owns_an_external_fact_request(self):
        """需要市场或竞品事实，指向公开市场研究交接。"""
        self.make_business()
        report = self.route(task_category='new_behavior', acceptance_impact='none',
                            modifies_files=False, market_research=True)
        self.assertIn('flow-10', self.ids(report, 'main'))

    def test_shell_release_owns_an_unreleased_shell(self):
        """公共壳有未发布内容，指向壳版本发布。"""
        self.make_shell()
        report = self.route(task_category='new_behavior', acceptance_impact='none',
                            modifies_files=True, shell_release=True)
        self.assertIn('flow-15', self.ids(report, 'main'))

    def test_only_one_route_is_main_at_a_time(self):
        """任何时候主路由只有一条。"""
        self.make_business()
        cases = [
            dict(task_category='new_behavior', acceptance_impact='interface', modifies_files=True),
            dict(task_category='new_behavior', acceptance_impact='none', modifies_files=True,
                 module_lifecycle=True),
            dict(task_category='new_behavior', reverse_requested=True, modifies_files=False),
            dict(task_category='device_release'),
            dict(task_category='pure_doc'),
        ]
        for request in cases:
            with self.subTest(request=request):
                report = self.route(**request)
                self.assertEqual(len(self.ids(report, 'main')), 1)


class NextItemOrderTest(EntryConditionCase):
    def test_the_release_chain_starts_with_package_registration(self):
        """发布链下一项先登记产物，再查候选，最后适配渠道。"""
        self.make_business()
        report = self.route(task_category='device_release')
        actions = report['next_actions']
        self.assertTrue(any('package' in action for action in actions))
        self.assertTrue(any('candidate' in action for action in actions))
        self.assertTrue(any('channel' in action for action in actions))
        first_package = min(index for index, action in enumerate(actions) if 'package' in action)
        first_candidate = min(index for index, action in enumerate(actions) if 'candidate' in action)
        first_channel = min(index for index, action in enumerate(actions) if 'channel' in action)
        self.assertLess(first_package, first_candidate)
        self.assertLess(first_candidate, first_channel)


class GuideNameConsistencyTest(unittest.TestCase):
    """同一工作流在指南里只有一个名字。"""

    def guide_names(self):
        text = (ROOT / 'docs/guide/from-zero-to-one.md').read_text(encoding='utf-8')
        section = text.split('## 15 条一览', 1)[1].split('\n## ', 1)[0]
        names = {}
        for line in section.splitlines():
            if not line.startswith('|'):
                continue
            cells = [cell.strip() for cell in line.strip().strip('|').split('|')]
            if len(cells) == 5 and cells[0].isdigit():
                names[int(cells[0])] = cells[1]
        return names

    def skill_table_names(self):
        text = (ROOT / 'docs/guide/from-zero-to-one.md').read_text(encoding='utf-8')
        section = text.split('### 每条工作流用到的技能', 1)[1].split('\n## ', 1)[0]
        names = {}
        for line in section.splitlines():
            if not line.startswith('|'):
                continue
            cells = [cell.strip() for cell in line.strip().strip('|').split('|')]
            if len(cells) == 3 and cells[0].isdigit():
                names[int(cells[0])] = cells[1]
        return names

    def test_the_two_guide_tables_use_the_same_name_per_workflow(self):
        """教程两张表对同一条工作流写同一个名字。"""
        overview = self.guide_names()
        skills = self.skill_table_names()
        for number in range(1, 16):
            with self.subTest(number=number):
                self.assertEqual(overview[number], skills[number])

    def test_the_section_titles_use_the_same_name(self):
        """教程每个小节标题用目录里的名字。"""
        overview = self.guide_names()
        text = (ROOT / 'docs/guide/from-zero-to-one.md').read_text(encoding='utf-8')
        import re
        titles = dict((int(number), name.strip())
                      for number, name in re.findall(r'^## 工作流 (\d+)：(.+)$', text, re.M))
        for number in range(1, 16):
            with self.subTest(number=number):
                self.assertEqual(overview[number], titles[number])

    def test_the_tutorial_shows_the_design_discussion_path(self):
        """教程的工作流 2 里有方案讨论这一条路径。"""
        text = (ROOT / 'docs/guide/from-zero-to-one.md').read_text(encoding='utf-8')
        section = text.split('## 工作流 2：日常开发', 1)[1].split('\n---\n', 1)[0]
        self.assertIn('方案讨论', section)

    def test_the_tutorial_points_device_release_at_the_release_chain(self):
        """教程说清设备发布走发布链，而不是日常开发自己的一条路由。"""
        text = (ROOT / 'docs/guide/from-zero-to-one.md').read_text(encoding='utf-8')
        section = text.split('## 工作流 2：日常开发', 1)[1].split('\n---\n', 1)[0]
        self.assertIn('工作流 13 登记产物', section)
        self.assertIn('工作流 11 检查候选', section)
        self.assertIn('工作流 12 适配渠道', section)
