"""Weekly radar for newly popular GitHub repos, written as one Markdown report.

It never clones or installs anything. It only reads GitHub search results through the `gh` CLI.

  python gh_weekly_radar.py                          # repos 7-21 days old, 30+ stars -> ./reports/YYYY-MM-DD.md
  python gh_weekly_radar.py --days 14 --min-age 7 --min-stars 100 --out ./reports
  python gh_weekly_radar.py --queries topics.json    # your own {"topic name": "github search query"}
  python gh_weekly_radar.py --ext-dir ~/tools        # also check git clones there for new upstream commits
  python gh_weekly_radar.py --selftest

Repos already reported are stored in <out>/_seen.json and skipped next week.
Repos younger than --min-age days are neither reported nor remembered; they are picked up once old enough.
Needs the GitHub CLI (`gh`) logged in (`gh auth login`).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
from pathlib import Path

# topic -> GitHub search query (override with --queries)
QUERIES = {
    "Claude skills and plugins": "claude-code skill OR plugin in:name,description,readme",
    "MCP servers": "mcp-server OR model-context-protocol in:name,description",
    "Video and motion": "motion-graphics OR video-generation OR remotion in:name,description,topics",
    "Infographics and charts": "infographic OR dataviz OR chart-animation in:name,description,topics",
    "ComfyUI and images": "comfyui custom-node OR lora in:name,description",
    "Video analysis and subtitles": "video-analysis OR subtitle OR whisper in:name,description",
    "Blender and 3D": "blender addon OR 3d-pipeline in:name,description,topics",
    "Kinetic typography": "kinetic-typography OR lyric-video OR text-animation in:name,description,topics",
    "Beat and music analysis": "beat-tracking OR music-analysis OR source-separation in:name,description,topics",
    "Music and sound generation": "music-generation OR text-to-music OR sound-effects in:name,description,topics",
    "Realtime engines": "unreal-engine OR godot OR threejs shader in:name,description,topics",
}
# files whose presence means installing the repo would run code
RUNS_CODE = ("package.json", "setup.py", "pyproject.toml", "install.sh", "Cargo.toml", "Makefile", "action.yml")
# no flashing console windows when run from a Windows scheduler
NO_WINDOW: int = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def gh(path: str, **params) -> dict:
    args = ["gh", "api", "-X", "GET", path]
    for key, value in params.items():
        args += ["-f", f"{key}={value}"]
    # force utf-8: the Windows default codepage garbles emoji and CJK in descriptions
    try:
        done = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120,
                              creationflags=NO_WINDOW)
    except subprocess.TimeoutExpired:  # one slow call must not kill the whole run
        return {"items": [], "error": "timeout (120s)"}
    if done.returncode:
        return {"items": [], "error": done.stderr.strip()[:200]}
    return json.loads(done.stdout)


def age_days(created: str, today: dt.date) -> int:
    return max((today - dt.date.fromisoformat(created[:10])).days, 1)


def heat(repo: dict, today: dt.date) -> float:
    """Average stars per day, so a brand-new repo and an older one are judged on the same scale."""
    return round(repo["stargazers_count"] / age_days(repo["created_at"], today), 1)


def risk(names: list[str]) -> str:
    if any(n in RUNS_CODE for n in names):
        return "runs code - review first"
    if any(n.lower().endswith((".md", ".json", ".csv", ".yaml", ".yml")) for n in names):
        return "docs/data only - low"
    return "check manually"


def created_range(today: dt.date, days: int, min_age: int) -> str:
    """GitHub `created:` range covering repos between min_age and days old."""
    return f"{today - dt.timedelta(days=days)}..{today - dt.timedelta(days=min_age)}"


def survey(out: Path, queries: dict, days: int, min_stars: int, limit: int, today: dt.date, min_age: int = 7) -> list[dict]:
    seen_path = out / "_seen.json"
    seen = set(json.loads(seen_path.read_text(encoding="utf-8"))) if seen_path.exists() else set()
    found = []
    for field, query in queries.items():
        data = gh("search/repositories", q=f"{query} created:{created_range(today, days, min_age)} stars:>={min_stars}",
                  sort="stars", order="desc", per_page=str(limit))
        for repo in data.get("items", [])[:limit]:
            if repo["full_name"] in seen:
                continue
            seen.add(repo["full_name"])
            files = gh(f"repos/{repo['full_name']}/contents")
            names = [f["name"] for f in files] if isinstance(files, list) else []
            found.append({"topic": field, "name": repo["full_name"], "stars": repo["stargazers_count"],
                          "per_day": heat(repo, today), "age": age_days(repo["created_at"], today),
                          "license": (repo.get("license") or {}).get("spdx_id") or "none",
                          "lang": repo.get("language") or "-", "risk": risk(names),
                          "desc": (repo.get("description") or "").replace("|", "/")[:120], "url": repo["html_url"]})
    out.mkdir(parents=True, exist_ok=True)
    seen_path.write_text(json.dumps(sorted(seen), ensure_ascii=False, indent=0), encoding="utf-8")
    return sorted(found, key=lambda r: -r["per_day"])


def git_out(args: list[str], timeout: int = 60) -> str:
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          timeout=timeout, check=True, creationflags=NO_WINDOW).stdout.strip()


def repo_slug(url: str) -> str:
    """https://github.com/owner/name(.git) -> owner/name"""
    return url.strip().removesuffix(".git").split("github.com/")[-1].strip("/")


def updates(ext_dir: Path | None) -> list[str]:
    """Report clones in ext_dir whose upstream HEAD moved. Uses ls-remote only, so nothing is downloaded
    (a full fetch of large repos once exceeded the 120 s timeout)."""
    rows = []
    for repo in sorted(p for p in (ext_dir.glob("*") if ext_dir else []) if (p / ".git").exists()):
        git = ["git", "-C", str(repo)]
        try:
            remote = git_out(git + ["ls-remote", "origin", "HEAD"]).split()
            local = git_out(git + ["rev-parse", "HEAD"])
            slug = repo_slug(git_out(git + ["remote", "get-url", "origin"]))
        except (subprocess.TimeoutExpired, subprocess.CalledProcessError) as e:
            rows.append(f"| {repo.name} | check failed | {str(e)[:80]} |")
            continue
        if remote and remote[0] != local:
            c = gh(f"repos/{slug}/commits/{remote[0]}").get("commit") or {}
            last = f"{(c.get('committer') or {}).get('date', '')[:10]} {(c.get('message') or '').splitlines()[0] if c.get('message') else ''}"
            rows.append(f"| {repo.name} | new commits | {last[:100]} |")
    return rows


def report(out: Path, rows: list[dict], days: int, today: dt.date, min_age: int = 7, ext_rows: list[str] | None = None) -> Path:
    head = [f"# New GitHub repos report - {today} (aged {min_age}-{days} days, first-time sightings only)", "",
            "Install rule of thumb: `docs/data only` repos are safe to read and adopt; "
            "`runs code` repos need a manual review before installing.", "",
            "| Topic | Repo | Stars | Stars/day | Age (days) | Language | License | Install risk | Description |",
            "|---|---|---|---|---|---|---|---|---|"]
    body = [f"| {r['topic']} | [{r['name']}]({r['url']}) | {r['stars']} | {r['per_day']} | {r['age']} | {r['lang']} | "
            f"{r['license']} | {r['risk']} | {r['desc']} |" for r in rows]
    tail = ["", f"{len(rows)} repos in total.", "", "## Updates to local clones (upstream HEAD only; review before `git pull`)", ""]
    tail += (["| Repo | Status | Last commit |", "|---|---|---|"] + ext_rows) if ext_rows else ["No new commits."]
    path = out / f"{today}.md"
    path.write_text("\n".join(head + body + tail) + "\n", encoding="utf-8")
    return path


def selftest() -> None:
    today = dt.date(2026, 10, 17)
    assert age_days("2026-10-10T00:00:00Z", today) == 7
    assert age_days("2026-10-17T00:00:00Z", today) == 1  # same day never divides by zero
    assert heat({"stargazers_count": 700, "created_at": "2026-10-10T00:00:00Z"}, today) == 100.0
    assert risk(["package.json", "README.md"]) == "runs code - review first"
    assert risk(["README.md", "cases.json"]) == "docs/data only - low"
    assert risk(["LICENSE"]) == "check manually"
    assert created_range(dt.date(2026, 10, 18), 21, 7) == "2026-09-27..2026-10-11"
    assert repo_slug("https://github.com/owner/name.git\n") == "owner/name"
    print("selftest passed")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Weekly report of newly popular GitHub repos (uses the gh CLI).")
    ap.add_argument("--days", type=int, default=21, help="oldest repo age to include (default 21)")
    ap.add_argument("--min-age", type=int, default=7, help="younger repos are postponed to next week (default 7)")
    ap.add_argument("--min-stars", type=int, default=30)
    ap.add_argument("--limit", type=int, default=4, help="repos per topic (default 4)")
    ap.add_argument("--out", type=Path, default=Path("reports"), help="report folder (default ./reports)")
    ap.add_argument("--queries", type=Path, help="JSON file {topic: github search query} replacing the built-in topics")
    ap.add_argument("--ext-dir", type=Path, help="folder of git clones to check for new upstream commits")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.selftest:
        selftest()
        return 0
    queries = json.loads(args.queries.read_text(encoding="utf-8")) if args.queries else QUERIES
    today = dt.date.today()
    rows = survey(args.out, queries, args.days, args.min_stars, args.limit, today, args.min_age)
    path = report(args.out, rows, args.days, today, args.min_age, updates(args.ext_dir))
    print(f"[report] {path} / {len(rows)} repos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
