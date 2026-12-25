import json
import sys
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import gather_leads as leads  # noqa: E402

TODAY = date(2026, 12, 24)
FEED = """<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>http://arxiv.org/abs/2612.00001v2</id>
<title>Agents | and
 [handoffs]</title><published>2026-12-20T00:00:00Z</published></entry>
<entry><id>http://arxiv.org/abs/2501.00002v1</id><title>Known</title><published>2025-01-02T00:00:00Z</published></entry></feed>"""
CONFIG = {"authority": "leads only", "queries": [{"component": "memory-and-correction", "papers": "p", "repositories": "r"}]}


def repo(name, stars, created="2026-12-14T00:00:00Z", **extra):
    return {"full_name": name, "html_url": "https://github.com/" + name, "created_at": created,
            "stargazers_count": stars, "fork": False, "archived": False, **extra}


def fake(url, headers=None):
    if "api.github.com" in url:
        return json.dumps({"items": [repo("a/new", 40), repo("a/known", 9), repo("a/fork", 99, fork=True)]}).encode()
    if "arxiv.org" in url:
        return FEED.encode()
    return json.dumps({"results": [
        {"cited_by_count": 7, "locations": [{"landing_page_url": "https://doi.org/10.1/x"},
                                            {"landing_page_url": "http://arxiv.org/abs/2501.00002"}]}]}).encode()


class GatherLeadsTests(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.object(leads.time, "sleep")
        patcher.start()
        self.addCleanup(patcher.stop)
        self.known = {"github:a/known", "arxiv:2501.00002"}

    def test_known_and_forked_sources_are_not_leads(self):
        receipt, _, _ = leads.gather(CONFIG, self.known, {}, TODAY, fake)
        self.assertEqual(["github:a/new"], [r["key"] for r in receipt["leads"]["repositories"]])
        self.assertEqual(["arxiv:2612.00001"], [r["key"] for r in receipt["leads"]["papers"]])
        self.assertEqual("https://arxiv.org/abs/2612.00001v2", receipt["leads"]["papers"][0]["url"])
        self.assertEqual([], receipt["failures"])

    def test_growth_needs_an_earlier_reading(self):
        history = {"github:a/new": {"2026-12-23": 30, "2026-12-15": 5}, "arxiv:2501.00002": {"2026-12-17": 3}}
        receipt, updated, _ = leads.gather(CONFIG, self.known, history, TODAY, fake)
        self.assertEqual({"1d": 10, "7d": 35, "30d": None}, receipt["leads"]["repositories"][0]["growth"])
        self.assertEqual(4, receipt["rising_recorded_papers"][0]["growth"]["7d"])
        self.assertEqual(40, updated["github:a/new"]["2026-12-24"])

    def test_old_readings_expire(self):
        _, updated, _ = leads.gather(CONFIG, self.known, {"github:gone/x": {"2026-10-01": 1}}, TODAY, fake)
        self.assertNotIn("github:gone/x", updated)

    def test_one_failed_source_is_reported_and_the_rest_are_kept(self):
        def broken(url, headers=None):
            if "openalex" in url:
                raise OSError("down")
            return fake(url)
        receipt, _, _ = leads.gather(CONFIG, self.known, {}, TODAY, broken)
        self.assertEqual(1, len(receipt["failures"]))
        self.assertEqual(1, len(receipt["leads"]["papers"]))
        self.assertIsNone(receipt["leads"]["papers"][0]["count"])
        self.assertIn("## Searches that failed", leads.render(receipt))

    def test_bank_keeps_leads_over_the_cap_and_from_earlier_days(self):
        with mock.patch.object(leads, "CAP", 0):
            receipt, _, first = leads.gather(CONFIG, self.known, {}, TODAY, fake)
        self.assertEqual([], receipt["leads"]["repositories"])
        self.assertIn("github:a/new", first)
        self.assertTrue(first["github:a/known"]["in_catalog"])
        self.assertEqual({"repositories": 1, "papers": 1}, receipt["bank"])
        empty = lambda url, headers=None: json.dumps({"items": [], "results": []}).encode() if "arxiv.org" not in url else b"<feed/>"
        later, _, second = leads.gather(CONFIG, self.known, {}, date(2027, 6, 1), empty, bank=first)
        self.assertEqual(first, second)
        self.assertEqual(0, later["bank_added"])
        self.assertEqual(second, json.loads(leads.dump_bank(second)))

    def test_bank_keeps_first_seen_and_last_known_count(self):
        old = {"arxiv:1": {"title": "t", "url": "u", "created": "", "count": 5, "components": ["a"],
                           "first_seen": "2026-12-01", "last_seen": "2026-12-01", "in_catalog": False}}
        row = {"key": "arxiv:1", "title": "t", "url": "u", "created": "", "count": None, "components": ["b"]}
        got = leads.deposit(old, [row], set(), TODAY)["arxiv:1"]
        self.assertEqual((5, ["a", "b"], "2026-12-01", "2026-12-24"),
                         (got["count"], got["components"], got["first_seen"], got["last_seen"]))

    def test_components_take_turns(self):
        rows = [{"key": f"a{i}", "components": ["a"]} for i in range(9)] + [{"key": "b0", "components": ["b"]}]
        self.assertIn("b0", [r["key"] for r in leads.share_out(rows, 3)])
        self.assertEqual(10, len(leads.share_out(rows, 50)))

    def test_outside_text_cannot_act_as_markup(self):
        receipt, _, _ = leads.gather(CONFIG, self.known, {}, TODAY, fake)
        self.assertEqual("Agents and handoffs", receipt["leads"]["papers"][0]["title"])
        self.assertNotIn("@", leads.clean("ping @someone <img src=x> `run`"))

    def test_queries_cover_every_scope_component(self):
        queries = json.loads((ROOT / "docs" / "staletoast-lead-queries.json").read_text(encoding="utf-8"))["queries"]
        scope = json.loads((ROOT / "docs" / "staletoast-scope-map.json").read_text(encoding="utf-8"))["components"]
        self.assertLessEqual({c["id"] for c in scope}, {q["component"] for q in queries})


if __name__ == "__main__":
    unittest.main()
