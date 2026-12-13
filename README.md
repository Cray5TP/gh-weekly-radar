# gh-weekly-radar

**A one-file script that turns GitHub search into a weekly Markdown report of new, fast-rising repos, and never downloads or installs anything.**

## Why

"Trending" pages show what is hot today, which is mostly noise or already-famous projects. What is more useful is repos that are one to three weeks old and already collected stars. This tool searches by topic for exactly that window, remembers what it has already shown you, and flags which repos would run code if you installed them. Run it from cron or a scheduler once a week and read one page.

## Install

Needs Python 3.9+ (standard library only) and the [GitHub CLI](https://cli.github.com/), logged in:

```
gh auth login
pip install .      # optional; or just run python gh_weekly_radar.py
```

## Usage

```
python gh_weekly_radar.py                                  # 7-21 days old, 30+ stars -> ./reports/YYYY-MM-DD.md
python gh_weekly_radar.py --days 14 --min-age 7 --min-stars 100
python gh_weekly_radar.py --out ~/radar --limit 6
python gh_weekly_radar.py --queries my_topics.json         # your own topics
python gh_weekly_radar.py --ext-dir ~/src/vendored         # also report new upstream commits in your clones
python gh_weekly_radar.py --selftest
```

`my_topics.json` maps a topic name to a GitHub search query:

```json
{"MCP servers": "mcp-server OR model-context-protocol in:name,description",
 "Rust CLIs": "language:rust cli in:topics"}
```

The report has one table row per repo: topic, link, stars, stars per day, age, language, license, install risk, description.

## How it works

1. For each topic it calls `gh api search/repositories` with `created:<today-days>..<today-min_age>` and `stars:>=min_stars`, sorted by stars.
2. Repos already listed in `<out>/_seen.json` are skipped; new ones are added, so each repo shows up once.
3. It lists each repo's top-level files through the contents API. Files like `package.json`, `setup.py`, `pyproject.toml`, `Makefile` mean "runs code - review first"; docs/data-only repos are marked low risk.
4. With `--ext-dir`, each git clone there is compared against its upstream with `git ls-remote` (no fetch), so you see which ones have new commits.

## Limits

- GitHub search API rate limits apply (30 search requests/minute when authenticated). The built-in 11 topics stay well below that.
- The risk label looks only at file names in the repo root. It is a hint, not a security review.
- Stars per day is a crude heat measure; star-farmed repos can rank high.
- Repos younger than `--min-age` are postponed, not lost, since they are not marked as seen.
- Tests mock `gh`; they do not hit GitHub.

## Tests

```
python -m unittest
```

## License

MIT
