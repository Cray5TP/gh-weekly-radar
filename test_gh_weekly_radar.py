"""Offline tests: the gh CLI is mocked."""

import datetime as dt
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import gh_weekly_radar as g

TODAY = dt.date(2026, 10, 17)


def fake_gh(path, **params):
    if path == "search/repositories":
        return {"items": [
            {"full_name": "a/new", "stargazers_count": 700, "created_at": "2026-10-10T00:00:00Z",
             "license": {"spdx_id": "MIT"}, "language": "Python", "description": "x | y", "html_url": "https://github.com/a/new"},
            {"full_name": "a/seen", "stargazers_count": 50, "created_at": "2026-10-01T00:00:00Z",
             "html_url": "https://github.com/a/seen"}]}
    return [{"name": "package.json"}]


class TestLogic(unittest.TestCase):
    def test_selftest(self):
        g.selftest()

    def test_created_range(self):
        self.assertEqual(g.created_range(dt.date(2026, 10, 18), 21, 7), "2026-09-27..2026-10-11")


class TestSurvey(unittest.TestCase):
    def test_survey_skips_seen_and_writes_report(self):
        with tempfile.TemporaryDirectory() as d, patch("gh_weekly_radar.gh", side_effect=fake_gh):
            out = Path(d)
            (out / "_seen.json").write_text('["a/seen"]', encoding="utf-8")
            rows = g.survey(out, {"t": "q"}, 21, 30, 4, TODAY)
            self.assertEqual([r["name"] for r in rows], ["a/new"])
            self.assertEqual(rows[0]["risk"], "runs code - review first")
            self.assertEqual(rows[0]["desc"], "x / y")  # pipe would break the table
            self.assertIn("a/new", (out / "_seen.json").read_text(encoding="utf-8"))
            text = g.report(out, rows, 21, TODAY).read_text(encoding="utf-8")
            self.assertIn("[a/new](https://github.com/a/new)", text)
            self.assertIn("No new commits.", text)

    def test_gh_failure_gives_empty_items(self):
        class Done:
            returncode, stdout, stderr = 1, "", "boom"
        with patch("subprocess.run", return_value=Done()):
            self.assertEqual(g.gh("x"), {"items": [], "error": "boom"})


if __name__ == "__main__":
    unittest.main()
