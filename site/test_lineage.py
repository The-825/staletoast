import json
import re
import unittest
from pathlib import Path

import build_lineage

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'site'
RECORD = ROOT / 'docs' / 'sources-we-built-on.json'
STATUSES = {'shipped', 'docketed', 'bookmark', 'passed'}
# The privacy list from the brief that retired the private origin page. Written out
# here on purpose so the test does not trust the builder's own screen.
BANNED = ('university', 'campus', 'office', 'staff', 'student', 'course', 'canvas', 'wufoo',
          'banner', '25live', 'academic scheduling', 'its', 'ada', 'claude.md', 'conclusions.md',
          'agent_prompt_preamble', 'memory_health_scope', 'operator_habits.md', 'skill_uses.jsonl',
          'model_playbook', 'guard-main.sh', 'style_lint.py', 'memory_reaper.py', 'hon-ops-mcp',
          'a2a.py', 'portal.js', 'ws-8', '/api/', 'jovan', 'honors')


def has_term(text, term):
    text = text.lower()
    if term.isalnum():
        return re.search(r'\b' + re.escape(term) + r'\b', text) is not None
    return term in text


class LineageRecordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.record = json.loads(RECORD.read_text(encoding='utf-8'))
        cls.rows = cls.record['rows']

    def test_record_has_71_rows_with_known_statuses_and_https_urls(self):
        self.assertEqual(71, len(self.rows))
        self.assertEqual(len(self.rows), len({row['url'] for row in self.rows}))
        for row in self.rows:
            self.assertIn(row['status'], STATUSES, row['url'])
            self.assertTrue(row['url'].startswith('https://'), row['url'])
            self.assertRegex(row['date'], r'^2026-0[78]-\d{2}$')
        self.assertEqual(STATUSES, set(self.record['status_definitions']))

    def test_counts_match_the_retired_page(self):
        counts = {status: sum(row['status'] == status for row in self.rows) for status in STATUSES}
        self.assertEqual({'shipped': 26, 'docketed': 33, 'bookmark': 7, 'passed': 5}, counts)
        self.assertIn('34 of 72', self.record['docket_rule'])

    def test_private_account_row_is_dropped(self):
        self.assertFalse(any('reddit.com/u/' in row['url'] for row in self.rows))

    def test_concepts_are_generic_and_have_no_em_dash(self):
        for row in self.rows:
            for field in ('concept', 'scout_batch'):
                text = row[field] or ''
                for term in BANNED:
                    self.assertFalse(has_term(text, term), (row['url'], field, term))
                self.assertNotRegex(text, r'#\d+|\bPR\b', row['url'])
            self.assertNotIn(chr(0x2014), row['concept'], row['url'])
        self.assertNotIn(chr(0x2014), RECORD.read_text(encoding='utf-8'))

    def test_builder_accepts_the_record_and_refuses_a_private_detail(self):
        build_lineage.validate(self.record)
        leaked = json.loads(json.dumps(self.record))
        leaked['rows'][0]['concept'] = 'Borrowed a gate for the Canvas course sync; docketed.'
        with self.assertRaises(ValueError):
            build_lineage.validate(leaked)

    def test_web_view_adds_counts_and_matches_the_record(self):
        view = json.loads(build_lineage.render_web_json(self.record))
        self.assertEqual(71, view['total'])
        self.assertEqual(self.rows, view['rows'])
        built = SITE / 'data' / 'sources-we-built-on.json'
        if built.exists():
            self.assertEqual(build_lineage.render_web_json(self.record), built.read_text(encoding='utf-8'))


class LineagePageTests(unittest.TestCase):
    def test_page_states_lineage_is_not_a_ranking_and_is_linked_once(self):
        page = (SITE / 'lineage.html').read_text(encoding='utf-8')
        self.assertIn('Sources we built on.', page)
        self.assertIn('not a quality ranking', page)
        for ident in ('search', 'status-chips', 'count', 'lineage', 'empty', 'lineage-principles'):
            self.assertIn(f'id="{ident}"', page)
        self.assertIn('data/sources-we-built-on.json', (SITE / 'lineage.js').read_text(encoding='utf-8'))
        linking = [p.name for p in SITE.glob('*.html') if 'href="lineage.html"' in p.read_text(encoding='utf-8')]
        self.assertEqual(['methodology.html'], linking)


if __name__ == '__main__':
    unittest.main()
