import importlib.machinery
import importlib.util
import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MD = ROOT / 'docs/guide/workflow-guide.md'
HTML = ROOT / 'docs/guide/workflow-guide.html'
DATA_START = '<script type="application/json" id="guide-data">'
DATA_END = '</script>'


def guide_data():
    text = HTML.read_text(encoding='utf-8')
    start = text.index(DATA_START) + len(DATA_START)
    return json.loads(text[start:text.index(DATA_END, start)])


def plain(text):
    """The page shows plain text; Markdown wraps paths in code markers and links."""
    text = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', text)
    return text.replace('`', '')


class WorkflowGuideTests(unittest.TestCase):
    def setUp(self):
        self.md = MD.read_text(encoding='utf-8')
        self.html = HTML.read_text(encoding='utf-8')
        self.data = guide_data()

    def test_both_files_ship_in_the_manifest(self):
        manifest = json.loads((ROOT / 'framework-manifest.json').read_text(encoding='utf-8'))
        for rel in ('docs/guide/workflow-guide.md', 'docs/guide/workflow-guide.html'):
            with self.subTest(rel=rel):
                self.assertIn(rel, manifest['files'])

    def test_every_entry_prompt_is_copied_verbatim_into_the_markdown(self):
        for flow in self.data['flows']:
            with self.subTest(flow=flow['name']):
                self.assertIn(flow['prompt'], self.md)

    def test_every_flow_explanation_is_in_the_markdown(self):
        for flow in self.data['flows']:
            for field in ('when', 'does', 'done', 'stop'):
                with self.subTest(flow=flow['name'], field=field):
                    self.assertIn(plain(flow[field]), plain(self.md))

    def test_continue_stuck_and_fallback_prompts_are_in_the_markdown(self):
        prompts = [item['p'] for item in self.data['continues']]
        prompts += [item['p'] for item in self.data['stuck']]
        prompts.append(self.data['fallback'])
        for prompt in prompts:
            with self.subTest(prompt=prompt[:24]):
                self.assertIn(prompt, self.md)

    def test_glossary_and_pitfalls_are_in_the_markdown(self):
        for item in self.data['glossary']:
            with self.subTest(term=item['term']):
                self.assertIn(item['term'], self.md)
                self.assertIn(plain(item['plain']), plain(self.md))
        for item in self.data['pitfalls']:
            with self.subTest(wrong=item['wrong']):
                self.assertIn(item['wrong'], self.md)
                self.assertIn(plain(item['right']), plain(self.md))

    def test_all_fifteen_workflows_are_reachable_and_documented(self):
        numbers = sorted({flow['no'] for flow in self.data['flows']})
        self.assertEqual(numbers, list(range(1, 16)))
        for number in range(1, 16):
            with self.subTest(number=number):
                self.assertIn('### 工作流 %d ·' % number, self.md)

    def test_decision_tree_has_no_dangling_or_unreachable_branch(self):
        tree, results = self.data['tree'], self.data['results']
        known = set(tree) | set(results)
        for name, node in tree.items():
            for option in node['opts']:
                with self.subTest(node=name, option=option['t']):
                    self.assertIn(option['to'], known)
        reached = set()

        def walk(name):
            if name in reached:
                return
            reached.add(name)
            for option in tree.get(name, {}).get('opts', []):
                walk(option['to'])

        walk('q1')
        self.assertEqual(set(results) - reached, set())
        for name, result in results.items():
            key = result.get('key')
            match = [flow for flow in self.data['flows']
                     if flow['no'] == result['no'] and (not key or key in flow['name'])]
            with self.subTest(result=name):
                self.assertTrue(match, 'no flow matches this result')

    def test_page_is_self_contained_and_leaks_no_machine_path(self):
        machine_path = '/' + 'Users/'
        self.assertEqual(re.findall(r'https?://\S+', self.html), [])
        self.assertNotIn(machine_path, self.html)
        self.assertNotIn(machine_path, self.md)
        self.assertEqual(self.html.count('<script'), 2)

    def test_page_script_does_not_shadow_browser_globals(self):
        """A top-level `var history` stays the browser History object, so the
        decision tree threw on the first click while every static check passed."""
        script = self.html.split('<script>')[-1]
        for name in ('history', 'location', 'top', 'name', 'status', 'event', 'self', 'parent'):
            with self.subTest(name=name):
                self.assertNotIn('var ' + name + ' ', script)
                self.assertNotIn('var ' + name + '=', script)
        self.assertNotIn('history.', script)

    def test_markdown_links_and_bold_markers_hold(self):
        loader = importlib.machinery.SourceFileLoader('guide_checker', str(ROOT / 'tools/check-framework'))
        spec = importlib.util.spec_from_loader('guide_checker', loader)
        checker = importlib.util.module_from_spec(spec)
        loader.exec_module(checker)
        self.assertEqual(checker.link_errors(ROOT, MD), [])
        self.assertEqual(checker.emphasis_errors(ROOT, 'docs/guide/workflow-guide.md', self.md), [])


if __name__ == '__main__':
    unittest.main()
