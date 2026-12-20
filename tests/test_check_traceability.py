"""Traceability check reports missing stable IDs without editing specs."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOL = ROOT / 'tools/check-traceability'


def run_tool(root):
    return subprocess.run([sys.executable, '-B', str(TOOL), '--root', str(root), '--json'],
                          capture_output=True, text=True, timeout=30)


class TraceabilityTests(unittest.TestCase):
    def make_root(self, requirement, scenario):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / 'ledger/specs/demo-capability').mkdir(parents=True)
        (root / 'tests').mkdir()
        (root / 'docs/maintainer').mkdir(parents=True)
        (root / 'ledger/specs/demo-capability/spec.md').write_text(
            '# demo\n\n### Requirement: %s\n\n#### Scenario: %s\n' % (requirement, scenario))
        (root / 'tests/test_demo.py').write_text('"""DEMO-01-S01"""\n')
        (root / 'docs/maintainer/traceability-baseline.json').write_text(
            json.dumps({'missing_requirement_ids': 0, 'missing_scenario_ids': 0}))
        return root

    def test_stable_ids_and_reference_are_accepted(self):
        root = self.make_root('DEMO-01 demo requirement', 'DEMO-01-S01 scenario')
        result = run_tool(root)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['status'], 'PASS')
        self.assertEqual(report['summary']['requirements_with_id'], 1)
        self.assertEqual(report['summary']['scenarios_referenced_in_tests'], 1)

    def test_missing_id_fails_against_zero_baseline(self):
        root = self.make_root('无稳定标识的需求', '无稳定标识的场景')
        result = run_tool(root)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['status'], 'FAIL')
        self.assertTrue(any('missing_requirement_ids grew' in item for item in report['problems']))
        self.assertTrue(any('missing_scenario_ids grew' in item for item in report['problems']))


if __name__ == '__main__':
    unittest.main()
