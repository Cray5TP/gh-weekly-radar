<p align="center"><img src="assets/hero.png" alt="One page a week instead of an endless trending feed: 480 matching repos became 16 new rows." width="100%"></p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-191919?style=flat-square" alt="MIT"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-338ced?style=flat-square" alt="Python 3.9+">
  <img src="https://img.shields.io/badge/dependencies-none-00a888?style=flat-square" alt="no dependencies">
  <img src="https://img.shields.io/badge/tests-4_passing-d28e05?style=flat-square" alt="tests passing">
</p>

<h1 align="center">🔭 480 matching repos → 16 rows you actually read,<br>in 30 seconds.</h1>

<h3 align="center">One Python file turns GitHub search into a weekly Markdown report of repos that are 7 to 21 days old and already collecting stars.<br>Numbers below are from a real run on 2026-12-13: 4 topics, authenticated <code>gh</code>.</h3>

<br>

<table align="center"><tr>
<td align="center" width="33%"><h2>🔭 480</h2><b>repos matched in 4 topics</b><br><sub>7 to 21 days old, 30+ stars</sub></td>
<td align="center" width="33%"><h2>📄 16</h2><b>new rows, never shown twice</b><br><sub>top 5 per topic, repeats dropped via <code>_seen.json</code></sub></td>
<td align="center" width="33%"><h2>⚠️ 12 of 16</h2><b>would run code if installed</b><br><sub>flagged "review first"; the other 4 are docs/data only</sub></td>
</tr></table>

<p align="center"><a href="#-install">🚀 Install</a> · <a href="#-results">📊 Results</a> · <a href="#%EF%B8%8F-how-it-works">⚙️ How it works</a> · <a href="README.ko.md">🇰🇷 한국어</a></p>

<p align="center"><img src="assets/results.png" alt="Funnel from 480 matching repos to 16 listed rows" width="100%"></p>

<p align="center"><img src="assets/flow.gif" alt="search, filter, inspect, report" width="88%"></p>

## Before → After

<p align="center"><img src="assets/before-after.png" alt="Before and after" width="100%"></p>

Left: the raw GitHub search API response for one repo. Right: the real report rows `gh_weekly_radar.py` produced for two topics. Regenerate with `python analysis/before_after.py` (needs an authenticated `gh`).

## 🤔 Why

"Trending" pages show what is hot today, which is mostly noise or already-famous projects. What is more useful is repos that are one to three weeks old and already have stars. This tool searches by topic for exactly that window, remembers what it has already shown you, and flags which repos would run code if you installed them. It never clones or installs anything. Run it once a week from cron or a scheduler and read one page.

| Command | What it does |
|---|---|
| `python gh_weekly_radar.py` | 7-21 days old, 30+ stars, built-in 11 topics, writes `./reports/YYYY-MM-DD.md` |
| `--queries my_topics.json` | your own topics (`{"name": "github search query"}`) |
| `--days 14 --min-age 7 --min-stars 100 --limit 6` | change the window, the star floor, rows per topic |
| `--ext-dir ~/src` | also report which of your git clones have new upstream commits (`git ls-remote`, no fetch) |
| `--selftest` | built-in checks |

## 🚀 Install

<p align="center"><img src="assets/terminal.gif" alt="selftest, a real run on 4 topics, and the first rows of the report" width="88%"></p>

Needs Python 3.9+ (standard library only) and the [GitHub CLI](https://cli.github.com/), logged in.

```sh
gh auth login
git clone https://github.com/Cray5TP/gh-weekly-radar
cd gh-weekly-radar
python gh_weekly_radar.py --queries analysis/topics.json --limit 5   # or: pip install .
```

## 📊 Results

One real run on 2026-12-13 with `analysis/topics.json` (Claude Code, MCP, Blender, LLM), `--limit 5`, window 7-21 days, 30+ stars. Reproduce: `python analysis/measure.py` (writes `analysis/results.json` and `analysis/sample-report.md`).

- **480 matches, 16 rows.** GitHub reported 480 matching repos; the top 5 per topic are up to 20 candidates, and 16 were first sightings (cross-topic repeats are dropped).
- **30 s end to end.** 4 search calls and 16 file listings, 0 errors. About 10 s is API time; the rest is a 1 s pause I added between requests to stay polite.
- **12 of 16 need a review before installing.** The label looks only at root file names such as `package.json` or `Makefile`.

<table><tr>
<td width="50%"><img src="assets/fig1.png" alt="Fig. 1 matches per topic"><br><sub><b>Fig. 1</b> Matching repos per topic: Claude Code 253, LLM 143, MCP 51, Blender 33.</sub></td>
<td width="50%"><img src="assets/fig2.png" alt="Fig. 2 stars per day"><br><sub><b>Fig. 2</b> Stars per day, top 8 of the 16 new repos.</sub></td>
</tr><tr>
<td><img src="assets/fig3.png" alt="Fig. 3 install risk"><br><sub><b>Fig. 3</b> Install risk label: 12 "runs code", 4 docs/data only.</sub></td>
<td><img src="assets/fig4.png" alt="Fig. 4 age"><br><sub><b>Fig. 4</b> Age of the listed repos, days.</sub></td>
</tr></table>

A real excerpt of that report (public repos, first rows; full file in [analysis/sample-report.md](analysis/sample-report.md)):

| Topic | Repo | Stars | Stars/day | Age | Install risk |
|---|---|--:|--:|--:|---|
| MCP | [wrong-nebula/sculta](https://github.com/wrong-nebula/sculta) | 22280 | 2025.5 | 11 | runs code - review first |
| LLM | [HKUDS/Game-Anything](https://github.com/HKUDS/Game-Anything) | 6866 | 980.9 | 7 | runs code - review first |
| LLM | [Covex-Code/covex-neuron](https://github.com/Covex-Code/covex-neuron) | 3473 | 434.1 | 8 | runs code - review first |
| LLM | [alesha-pro/llm.asm](https://github.com/alesha-pro/llm.asm) | 7259 | 403.3 | 18 | runs code - review first |
| Claude Code | [nexu-io/opengame](https://github.com/nexu-io/opengame) | 6810 | 378.3 | 18 | runs code - review first |

Stars per day is a crude heat number: a repo with thousands of stars in a week can also be star-farmed, so the table is a reading list, not a ranking of quality.

## ⚙️ How it works

1. For each topic it calls `gh api search/repositories` with `created:<today-days>..<today-min_age>` and `stars:>=min_stars`, sorted by stars.
2. Repos already in `<out>/_seen.json` are skipped; new ones are added, so each repo shows up once. Repos younger than `--min-age` are postponed, not lost.
3. It lists each repo's top-level files through the contents API. `package.json`, `setup.py`, `pyproject.toml`, `Makefile` and similar mean "runs code - review first"; docs/data-only repos are marked low risk.
4. With `--ext-dir`, each git clone there is compared with its upstream via `git ls-remote` (no fetch).

## 🛠️ Customize

Put your topics in a JSON file and pass `--queries`:

```json
{"MCP servers": "mcp-server OR model-context-protocol in:name,description",
 "Rust CLIs": "language:rust cli in:topics"}
```

Tests: `python -m unittest` (they mock `gh` and do not hit GitHub).

## ⚠️ Limits

- GitHub search API limits apply (30 search requests per minute when authenticated). The built-in 11 topics stay well below that.
- The risk label only looks at file names in the repo root. It is a hint, not a security review.
- The numbers above are one run, one day, 4 topics. New-repo counts change daily.
- Needs the `gh` CLI; there is no unauthenticated mode.

## ⭐ If this helped

Star the repo so others find it, and tell me which topics you track.

## 📄 License

MIT
