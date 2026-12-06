"""Initialization stops waiting for a design approval; the discussion stage owns it."""
import json
import tempfile
import unittest
from pathlib import Path

from test_bootstrap_config import invoke
from test_project_docs import PROJECT_FIELDS
from framework_core.config import encoded
from framework_core.storage import fingerprint


DESIGN_PATH = 'docs/project/design-input.md'
DECIDED = '## 已确认决策\n\n- 采用单一入口\n\n## 未决项\n\n无\n'
UNSETTLED = '## 已确认决策\n\n- 采用单一入口\n\n## 未决项\n\n- 部署方式还没定\n'


def plain_dossier():
    """A no-source dossier: the goal is known from the user's brief, nothing is designed yet."""
    project = {}
    for key in PROJECT_FIELDS:
        if key in ('goal', 'non_goals'):
            project[key] = {'value': '家庭任务助手', 'status': 'NOT_VERIFIED', 'provenance': 'INFERRED',
                            'evidence': [], 'reason': '来自用户启动输入，未在仓库内核对'}
        else:
            project[key] = {'value': '方案讨论尚未进行', 'status': 'NOT_APPLICABLE', 'provenance': 'INFERRED',
                            'evidence': [], 'reason': '无源码且尚未做方案讨论'}
    return {'project': project, 'modules': [], 'blockers': [], 'rule_conflicts': [], 'planning_refs': []}


def decided_dossier(root, body):
    """A dossier that cites the discussion output as its only planning evidence."""
    path = root / DESIGN_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding='utf-8')
    ref = {'path': DESIGN_PATH, 'anchor': '已确认决策', 'sha256': fingerprint(path)}
    project = {key: {'value': '任务助手 ' + key, 'status': 'KNOWN', 'provenance': 'DECLARED',
                     'evidence': [ref]} for key in PROJECT_FIELDS}
    return {'project': project, 'modules': [], 'blockers': [], 'rule_conflicts': [], 'planning_refs': [ref]}


class DesignGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve() / 'project'

    def prepare(self):
        result = invoke('prepare', '--target', self.root, '--project-id', 'demo', '--yes', '--allow', 'write')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def accept(self, dossier, approve=None):
        payload = self.root.parent / 'dossier.json'
        payload.write_text(encoded(dossier), encoding='utf-8')
        args = ('accept-docs', '--target', self.root, '--result', payload,
                '--allow', 'write', '--allow', 'agent')
        if approve:
            args = args + ('--approve', approve)
        return invoke(*args)

    def report(self):
        result = invoke('doctor', '--target', self.root)
        return json.loads(result.stdout)

    def test_new_requirement_initialization_completes_without_a_design_draft(self):
        self.prepare()
        accepted = self.accept(plain_dossier())
        self.assertEqual(accepted.returncode, 0, accepted.stdout)
        report = self.report()
        self.assertEqual(report['handoff']['status'], 'READY_FOR_PLANNING')
        self.assertEqual(report['initialization'], 'COMPLETE')
        self.assertEqual(report['runtime'], 'NOT_RUN')
        self.assertFalse((self.root / DESIGN_PATH).exists())
        self.assertFalse((self.root / '.git').exists())
        self.assertFalse((self.root / 'modules').exists())
        summary = invoke('doctor', '--target', self.root, '--summary').stdout
        self.assertIn('docs/project/design-input.md：方案讨论尚未产出结论', summary)
        self.assertIn('initialization=COMPLETE', summary)

    def test_discussion_output_without_approval_is_pending_but_initialization_is_complete(self):
        self.prepare()
        dossier = decided_dossier(self.root, DECIDED)
        accepted = self.accept(dossier)
        self.assertEqual(accepted.returncode, 0, accepted.stdout)
        report = self.report()
        self.assertEqual(report['handoff']['status'], 'NEEDS_DESIGN_APPROVAL')
        self.assertEqual(report['initialization'], 'COMPLETE')
        self.assertFalse((self.root / '.git').exists())

    def test_approval_needs_both_sections_and_an_empty_open_item_list(self):
        self.prepare()
        dossier = decided_dossier(self.root, 'Task manager: CLI calls domain.\n')
        dossier['planning_refs'][0] = dict(dossier['planning_refs'][0], anchor='Task manager')
        for field in dossier['project'].values():
            field['evidence'] = [dossier['planning_refs'][0]]
        ref = dossier['planning_refs'][0]
        self.accept(dossier)
        rejected = self.accept(dossier, approve='design=' + ref['sha256'])
        self.assertNotEqual(rejected.returncode, 0, rejected.stdout)
        self.assertIn('INVALID_DESIGN_STRUCTURE', rejected.stdout)
        self.assertEqual(self.report()['handoff']['status'], 'NEEDS_DESIGN_APPROVAL')

    def test_approval_is_refused_while_open_items_remain(self):
        self.prepare()
        dossier = decided_dossier(self.root, UNSETTLED)
        ref = dossier['planning_refs'][0]
        self.accept(dossier)
        rejected = self.accept(dossier, approve='design=' + ref['sha256'])
        self.assertNotEqual(rejected.returncode, 0, rejected.stdout)
        self.assertIn('UNDECIDED_DESIGN', rejected.stdout)
        self.assertEqual(self.report()['handoff']['status'], 'NEEDS_DESIGN_APPROVAL')

    def test_approved_design_is_recorded_and_lost_after_the_file_changes(self):
        self.prepare()
        dossier = decided_dossier(self.root, DECIDED)
        ref = dossier['planning_refs'][0]
        self.accept(dossier)
        approved = self.accept(dossier, approve='design=' + ref['sha256'])
        self.assertEqual(approved.returncode, 0, approved.stdout)
        report = self.report()
        self.assertEqual(report['handoff']['status'], 'READY_FOR_PLANNING')
        self.assertEqual(report['initialization'], 'COMPLETE')
        changed = decided_dossier(self.root, DECIDED + '\n- 又改了一行\n')
        self.accept(changed)
        self.assertEqual(self.report()['handoff']['status'], 'NEEDS_DESIGN_APPROVAL')

    def test_summary_points_at_the_discussion_instead_of_a_missing_draft(self):
        self.prepare()
        dossier = decided_dossier(self.root, DECIDED)
        self.accept(dossier)
        summary = invoke('doctor', '--target', self.root, '--summary').stdout
        self.assertIn('handoff=NEEDS_DESIGN_APPROVAL', summary)
        self.assertIn('确认 docs/project/design-input.md 的讨论结论', summary)

    def test_other_fields_still_need_evidence(self):
        self.prepare()
        dossier = plain_dossier()
        dossier['project']['architecture'] = {'value': '架构尚未讨论', 'status': 'NOT_VERIFIED',
                                              'provenance': 'INFERRED', 'evidence': [],
                                              'reason': '还没有可核对的来源'}
        rejected = self.accept(dossier)
        self.assertNotEqual(rejected.returncode, 0, rejected.stdout)
        self.assertIn('INVALID_EVIDENCE', rejected.stdout)


if __name__ == '__main__':
    unittest.main()
