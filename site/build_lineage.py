"""Validate the sources-we-built-on lineage record and write its web view.

The record lists outside sources the 825 founder's own portal build borrowed from,
and what came of each borrow. It is lineage, not a quality ranking. The origin
was private, so every concept must stay generic: the screen below refuses any
private or institution detail before the web view is written.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'docs' / 'sources-we-built-on.json'
WEB_VIEW = Path(__file__).resolve().parent / 'data' / 'sources-we-built-on.json'
STATUSES = ('shipped', 'docketed', 'bookmark', 'passed')
ROW_FIELDS = ('url', 'label', 'scout_batch', 'date', 'status', 'concept')
DATE = re.compile(r'\d{4}-\d{2}-\d{2}')
# Terms that would tie a public concept back to the private origin. Short terms
# match whole words only, so "its" does not trip on "commits".
BANNED_TERMS = (
    'university', 'campus', 'office', 'staff', 'student', 'course', 'canvas', 'wufoo',
    'banner', '25live', 'series25', 'academic scheduling', 'its', 'ada', 'honors', 'ucr',
    'riverside', 'jovan', 'hon portal', 'hon-ops', 'claude.md', 'conclusions.md',
    'agent_prompt_preamble', 'memory_health_scope', 'operator_habits', 'skill_uses',
    'model_playbook', 'guard-main', 'style_lint', 'memory_reaper', 'a2a', 'portal.js',
    'ws-8', '/api/', 'team_roster', 'notebooklm_sync', 'baggage_rate', 'ask_domain',
    'webhook_service', 'backend/', 'lint.yml', 'feature_flags', 'lint_flag_references',
    'reddit.com/u/',
)
PR_NUMBER = re.compile(r'(?:\bpr\s*#?\s*\d+|#\d+)', re.IGNORECASE)


def banned_hits(text: str) -> list[str]:
    """Return the banned terms found in text, case-insensitive."""
    lowered = text.lower()
    hits = [term for term in BANNED_TERMS
            if (re.search(r'\b' + re.escape(term) + r'\b', lowered) if term.isalnum() else term in lowered)]
    if PR_NUMBER.search(text):
        hits.append('pull request number')
    return hits


def load(path: Path = SOURCE) -> dict:
    return json.loads(path.read_text(encoding='utf-8'))


def validate(record: dict) -> None:
    """Raise ValueError unless the record is complete, generic and free of em dashes."""
    for field in ('title', 'as_of', 'recorded', 'provenance', 'docket_rule', 'principle'):
        if not str(record.get(field, '')).strip():
            raise ValueError(f'missing {field}')
    if set(record['status_definitions']) != set(STATUSES):
        raise ValueError('status_definitions must describe exactly: ' + ', '.join(STATUSES))
    urls = set()
    for index, row in enumerate(record['rows']):
        where = f'row {index + 1}'
        if tuple(row) != ROW_FIELDS:
            raise ValueError(f'{where}: fields must be {", ".join(ROW_FIELDS)}')
        if row['status'] not in STATUSES:
            raise ValueError(f'{where}: unknown status {row["status"]}')
        if not row['url'].startswith('https://'):
            raise ValueError(f'{where}: url must use https')
        if row['url'] in urls:
            raise ValueError(f'{where}: duplicate url')
        urls.add(row['url'])
        if not DATE.fullmatch(row['date']) or row['date'] > record['as_of']:
            raise ValueError(f'{where}: date must be on or before as_of')
        if not row['concept'].strip():
            raise ValueError(f'{where}: concept is empty')
        for field in ('concept', 'scout_batch'):
            hits = banned_hits(row[field] or '')
            if hits:
                raise ValueError(f'{where}: {field} names private details: {hits}')
    if chr(0x2014) in json.dumps(record, ensure_ascii=False):
        raise ValueError('record contains an em dash')


def render_web_json(record: dict) -> str:
    counts = {status: sum(row['status'] == status for row in record['rows']) for status in STATUSES}
    view = dict(record, counts=counts, total=len(record['rows']))
    return json.dumps(view, indent=2, ensure_ascii=False) + '\n'


def write_web_view() -> None:
    record = load()
    validate(record)
    WEB_VIEW.parent.mkdir(parents=True, exist_ok=True)
    WEB_VIEW.write_text(render_web_json(record), encoding='utf-8', newline='\n')


if __name__ == '__main__':
    write_web_view()
