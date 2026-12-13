"""Runs the commands shown in assets/terminal.gif for real (in a scratch folder) and saves their output to terminal.json."""
import json, pathlib, shutil, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).parent
CMDS = [["python", "gh_weekly_radar.py", "--selftest"],
        ["python", "gh_weekly_radar.py", "--queries", "topics.json", "--limit", "5", "--out", "radar"]]
with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    shutil.copy(HERE.parent / "gh_weekly_radar.py", tmp); shutil.copy(HERE / "topics.json", tmp)
    steps = []
    for c in CMDS:
        r = subprocess.run(c, cwd=tmp, capture_output=True, text=True, encoding="utf-8")
        steps.append({"cmd": " ".join(c), "out": (r.stdout + r.stderr).strip()})
    report = next((tmp / "radar").glob("2*.md"))
    show = f"sed 's/(https[^)]*)//' radar/{report.name} | cut -d'|' -f2-5,9 | sed -n '5p;7,14p'"
    r = subprocess.run(["bash", "-c", show], cwd=tmp, capture_output=True, text=True, encoding="utf-8")
    steps.append({"cmd": show, "out": r.stdout.strip()})
    print(json.dumps(steps, indent=1)[:2500])
    (HERE / "terminal.json").write_text(json.dumps(steps, indent=1), encoding="utf-8")
