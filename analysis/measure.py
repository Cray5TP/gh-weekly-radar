"""Real run of gh_weekly_radar on 4 topics, with counters. Writes results.json and sample-report.md next to it.
Run from the repo root: python analysis/measure.py   (needs `gh auth login`)"""
import datetime as dt, json, pathlib, sys, tempfile, time
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE.parent))
import gh_weekly_radar as r

calls = {"search": 0, "contents": 0, "errors": 0}
hits = {}  # topic -> total matching repos GitHub reports
real_gh = r.gh
def counting_gh(path, **params):
    time.sleep(1)  # polite: at least 1 s between requests
    calls["search" if path.startswith("search") else "contents"] += 1
    data = real_gh(path, **params)
    if isinstance(data, dict) and data.get("error"):
        calls["errors"] += 1
    if path.startswith("search"):
        hits[params["q"].split(" created:")[0]] = data.get("total_count", 0)
    return data
r.gh = counting_gh

queries = json.loads((HERE / "topics.json").read_text(encoding="utf-8"))
today, days, min_age, min_stars, limit = dt.date.today(), 21, 7, 30, 5
with tempfile.TemporaryDirectory() as tmp:
    out = pathlib.Path(tmp)
    t0 = time.time()
    rows = r.survey(out, queries, days, min_stars, limit, today, min_age)
    path = r.report(out, rows, days, today, min_age)
    secs = round(time.time() - t0, 1)
    (HERE / "sample-report.md").write_text(path.read_text(encoding="utf-8"), encoding="utf-8")
by_risk = {}
for x in rows:
    by_risk[x["risk"]] = by_risk.get(x["risk"], 0) + 1
res = {"date": str(today), "topics": list(queries), "window_days": f"{min_age}-{days}", "min_stars": min_stars,
       "limit_per_topic": limit, "matching_repos_per_topic": hits, "matching_total": sum(hits.values()),
       "repos_listed_new": len(rows), "api_calls": calls, "seconds_total": secs, "seconds_polite_delay": sum(calls.values()) - calls["errors"], "seconds_net": round(secs - (sum(calls.values()) - calls["errors"]), 1), "by_risk": by_risk,
       "top": [{k: x[k] for k in ("topic", "name", "stars", "per_day", "age", "risk")} for x in rows[:5]]}
(HERE / "results.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps(res, indent=1))
