import copy
import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from repository_landscape import validate
from validate_corpus_expansion import reading_errors
from build_catalogs import repository_catalog, research_catalog
from intake_state import IntakeState, validate_catalog_semantics


class CorpusExpansionTests(unittest.TestCase):
    def setUp(self):
        self.landscape = json.loads((ROOT / 'docs/collaborative-intelligence-repository-landscape.json').read_text(encoding='utf-8'))
        self.batch = json.loads((ROOT / 'docs/staletoast-expansion-2026-11-01.json').read_text(encoding='utf-8'))
        self.state = IntakeState(ROOT / 'docs')

    def test_relevance_screens_have_no_mechanism_or_claim_findings(self):
        rows = [row for row in self.landscape['repositories'] if row['evidence_depth'] == 'readme-relevance-screened']
        # Rejected intake stays in the landscape, so the count follows the batch rather than a fixed total.
        self.assertEqual({row['id'] for row in self.batch['repositories']}, {row['id'] for row in rows})
        self.assertEqual([], validate(self.landscape))
        for change in ('claim', 'mechanism', 'digest', 'status', 'date'):
            data = copy.deepcopy(self.landscape)
            row = next(item for item in data['repositories'] if item['evidence_depth'] == 'readme-relevance-screened')
            if change == 'claim':
                row['claims'] = ['CI-006']
            elif change == 'mechanism':
                row['mechanisms'][next(iter(row['mechanisms']))] = 'V'
            elif change == 'digest':
                row['readme_content_sha256'] = ''
            elif change == 'date':
                row['stars_observed'] = row['stars_observed'] or 1
                row.pop('popularity_observed_date', None)
            else:
                row['assessment_status'] = 'mechanism-screened'
            with self.subTest(change=change):
                self.assertTrue(validate(data))

    def test_unappraised_research_has_no_order_grade_or_claim(self):
        rows = research_catalog()
        automated = [row for row in rows if row['appraisal_state'] == 'automated-screen']
        active_batch = {row['id'] for row in self.batch['research']} - self.state.held_ids('research') - set(self.state.readings)
        self.assertEqual(active_batch, {row['id'] for row in automated})
        for row in automated:
            for field in ('evidenceOrder', 'directness', 'directnessValue', 'horizon', 'horizonValue'):
                self.assertIsNone(row[field], field)
            self.assertEqual([], row['claims'])
            self.assertEqual('candidate-not-promoted', row['record_state'])

    def test_backlog_queue_lists_active_batch_papers_once_at_their_pinned_version(self):
        text = (ROOT / 'docs/staletoast-backlog-reading.md').read_text(encoding='utf-8')
        rows = re.findall(r'^\| (\d+) \| (C-\d+) \| \[.+\]\((\S+)\) \|', text, re.M)
        self.assertEqual([str(n) for n in range(1, len(rows) + 1)], [row[0] for row in rows])
        self.assertEqual(len(rows), len({row[1] for row in rows}))
        self.assertEqual(len(rows), len(re.findall(r'^\| \d', text, re.M)))
        active = {row['id']: row['url'] for row in self.batch['research'] if row['id'] not in self.state.held}
        for _, identity, url in rows:
            self.assertEqual(active.get(identity), url, identity)
        self.assertLessEqual(set(self.state.readings), {row[1] for row in rows})

    def test_backlog_reading_rows_must_state_depth_version_and_no_claim(self):
        url = 'https://arxiv.org/abs/2601.00001v1'
        app = ['C-026', '[Full text](https://arxiv.org/pdf/2601.00001v1)', 'D2 adjacent', 'FAM', 'single', 'selected-full-text: read.', '']
        paper = ['C-026', 'title', 'Experiment', 'A finding.', 'impact', 'limits', 'Candidate, not promoted']
        self.assertEqual([], reading_errors('C-026', app, paper, url))
        for cell, value in ((1, '[Full text](https://arxiv.org/pdf/2601.00001v11)'), (2, 'D0 unappraised'),
                            (5, 'abstract-only: screen'), (6, 'CI-003')):
            with self.subTest(cell=cell):
                self.assertEqual(1, len(reading_errors('C-026', app[:cell] + [value] + app[cell + 1:], paper, url)))
        self.assertTrue(reading_errors('C-026', app, paper[:2] + ['Automated primary-abstract relevance screen'] + paper[3:], url))
        self.assertTrue(reading_errors('C-026', None, paper, url))

    def test_appraised_research_keeps_its_contiguous_order_ahead_of_automated_intake(self):
        rows = research_catalog()
        ranked = [row for row in rows if row['appraisal_state'] == 'source-screened']
        self.assertGreaterEqual(len(ranked), 123)
        self.assertEqual(list(range(1, len(ranked) + 1)), [row['evidenceOrder'] for row in ranked])
        self.assertEqual(rows[:len(ranked)], ranked)
        self.assertTrue(all(row['evidenceOrderCount'] == len(ranked) for row in rows))
        self.assertTrue(all(isinstance(row['directnessValue'], int) for row in ranked))

    def test_repository_catalog_states_dates_and_held_exclusion(self):
        research, repositories = research_catalog(), repository_catalog()
        validate_catalog_semantics(research, repositories)
        self.assertEqual(set(), self.state.held_ids('repository') & {row['id'] for row in repositories})
        self.assertEqual(set(), self.state.held_ids('research') & {row['id'] for row in research})
        active_batch = {row['id'] for row in self.batch['repositories']} - self.state.held_ids('repository')
        automated = [row for row in repositories if row['appraisal_state'] == 'automated-screen']
        self.assertEqual(active_batch, {row['id'] for row in automated})
        for row in automated:
            self.assertEqual({'U'}, set(row['mechanisms'].values()))
            self.assertEqual('github-reported-unverified', row['licenseBasis'])
            if row['stars_observed'] is not None:
                self.assertEqual(row['popularity_observed_date'], row['starsObservedDate'])
        self.assertGreaterEqual(len(repositories), self.batch['totals']['repositories'])
        self.assertTrue(all(row['appraisal_state'] in {'automated-screen', 'source-screened'} for row in repositories))


if __name__ == '__main__':
    unittest.main()
