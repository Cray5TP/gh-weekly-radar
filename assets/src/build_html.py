"""Writes the HTML pages for the README images from ../../analysis (results.json, sample-report.md, terminal.json)."""
import json, pathlib, re
import kit

HERE = pathlib.Path(__file__).parent
A = HERE.parent.parent / "analysis"
R = json.loads((A / "results.json").read_text(encoding="utf-8"))
rows = []  # parsed from the real report
for line in (A / "sample-report.md").read_text(encoding="utf-8").splitlines():
    c = [x.strip() for x in line.strip("|").split("|")]
    if len(c) >= 9 and line.startswith("| ") and c[0] not in ("Topic",) and not line.startswith("|---"):
        rows.append({"topic": c[0], "name": re.sub(r"\[(.*?)\].*", r"\1", c[1]), "stars": int(c[2]), "per_day": float(c[3]), "age": int(c[4]), "risk": c[7]})
n_new, hits = R["repos_listed_new"], R["matching_total"]
code = R["by_risk"].get("runs code - review first", 0)
docs = n_new - code
cand = 5 * len(R["topics"])
tot, net = R["seconds_total"], R["seconds_net"]
AMB = "var(--fable)"

def put(name, text): (HERE / name).write_text(text, encoding="utf-8")

put("hero.html", f'''<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="common.css"><style>
.frame{{width:1280px;height:640px;padding:64px 72px;display:grid;grid-template-columns:1.25fr 1fr;gap:56px;align-items:center}}
h1{{font:800 60px/1.04 Inter;letter-spacing:-.035em;margin:22px 0 20px}}h1 em{{font-style:normal;background:linear-gradient(90deg,var(--fable),var(--sonnet));-webkit-background-clip:text;color:transparent}}
p.sub{{font:400 21px/1.45 Inter;color:var(--text-secondary);max-width:560px}}.chips{{display:flex;flex-wrap:wrap;gap:10px;margin-top:34px}}
.stat{{padding:36px 36px 30px;position:relative}}.stat .big{{white-space:nowrap;font:700 76px/1 'JetBrains Mono';letter-spacing:-.04em;margin:14px 0 10px}}.stat .lbl{{font:500 18px/1.4 Inter}}
.stat .note{{font:400 14px/1.5 Inter;color:var(--text-secondary);margin-top:14px}}.bars{{margin-top:22px;display:grid;gap:10px}}.bar{{height:14px;border-radius:4px}}
.row{{display:flex;justify-content:space-between;font:500 13px 'JetBrains Mono';color:var(--text-secondary);margin-bottom:5px}}.row b{{color:var(--text-primary);font-weight:500}}
.badge{{position:absolute;top:22px;right:22px;font:600 12px 'JetBrains Mono';color:#0b0c0e;background:var(--haiku);padding:5px 9px;border-radius:6px}}
</style></head><body><div class="frame"><div>
<div class="eyebrow">one file · standard library only · gh-weekly-radar</div>
<h1>One page a week,<br>not <em>an endless<br>trending feed</em>.</h1>
<p class="sub">Searches GitHub for repos 7 to 21 days old, skips what you have already seen, and flags which ones would run code if you installed them.</p>
<div class="chips"><span class="chip"><span class="dot" style="background:var(--fable)"></span>gh api <small>search</small></span><span class="chip"><span class="dot" style="background:var(--haiku)"></span>_seen.json <small>no repeats</small></span><span class="chip"><span class="dot" style="background:var(--sonnet)"></span>install risk <small>label</small></span></div></div>
<div class="card stat"><span class="badge">MEASURED</span><div class="eyebrow">4 topics · real run, {R["date"]}</div>
<div class="big">{hits} → {n_new}</div><div class="lbl">matching repos became {n_new} new rows on one page</div>
<div class="bars"><div><div class="row"><span>matching on GitHub</span><b>{hits}</b></div><div class="bar" style="background:var(--surface-2);border:1px solid var(--line);width:100%"></div></div>
<div><div class="row"><span>listed, first sighting</span><b>{n_new}</b></div><div class="bar" style="background:var(--fable);width:{max(n_new / hits * 100, 3):.1f}%"></div></div></div>
<div class="note">{tot:.0f} s end to end ({net:.0f} s of API time, rest is a 1 s politeness delay per request).</div></div></div></body></html>''')

put("results.html", kit.bar_fig(f"From {hits} matching repos to {n_new} rows you read", f"4 topics, repos aged {R['window_days']} days with {R['min_stars']}+ stars, run on {R['date']}",
    [("matching on GitHub", hits, str(hits), "var(--surface-2)"), (f"top {R['limit_per_topic']} per topic", cand, f"up to {cand}"),
     ("unique, never seen", n_new, str(n_new)), ("runs code: review first", code, str(code), "var(--sonnet)"), ("docs/data only: low risk", docs, str(docs), "var(--haiku)")],
    1280, 400, AMB, note=f"{R['api_calls']['search']} search calls + {R['api_calls']['contents']} file listings, {R['api_calls']['errors']} errors"))
put("fig1.html", kit.bar_fig("Matching repos per topic", "GitHub search total_count, same date window", [(k.split(" in:")[0][:26], v, str(v)) for k, v in R["matching_repos_per_topic"].items()], 640, 400, AMB))
put("fig2.html", kit.bar_fig("Stars per day, top 8 new repos", "stars divided by age in days", [(r["name"].split("/")[1][:26], r["per_day"], f"{r['per_day']:.0f}") for r in rows[:8]], 640, 400, "var(--haiku)"))
put("fig3.html", kit.bar_fig("Install risk label", f"{n_new} new repos, judged by file names in the repo root", [("runs code: review first", code, str(code), "var(--sonnet)"), ("docs/data only: low", docs, str(docs), "var(--haiku)")], 640, 400, AMB, note="a hint, not a security review"))
ages = {"7-10 days": 0, "11-14 days": 0, "15-21 days": 0}
for r in rows: ages["7-10 days" if r["age"] <= 10 else "11-14 days" if r["age"] <= 14 else "15-21 days"] += 1
put("fig4.html", kit.bar_fig("Age of the listed repos", "the window is 7 to 21 days", [(k, v, str(v)) for k, v in ages.items()], 640, 400, AMB))
put("flow.html", kit.flow([("1 · search", "gh api search/repositories, one call per topic", str(R["api_calls"]["search"])), ("2 · filter", "drop repos already in _seen.json", f"{n_new}"),
    ("3 · inspect", "list top-level files of each new repo", str(R["api_calls"]["contents"])), ("4 · report", "one Markdown table, sorted by stars per day", f"{n_new}")], AMB, head=f"{hits} matches -> {n_new} rows in {net:.0f} s of API time").replace('<h2 id="h"></h2>', '<h2>gh-weekly-radar, one weekly run</h2>'))
put("terminal.html", kit.terminal(json.loads((A / "terminal.json").read_text(encoding="utf-8")), accent="var(--fable)"))
print("html written")
