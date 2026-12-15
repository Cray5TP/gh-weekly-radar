"""Regenerate assets/before-after.png by running the tool on its own synthetic input.

    python analysis/before_after.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

BG, PANEL, FG, DIM = (22, 24, 29), (13, 17, 23), (201, 209, 217), (125, 133, 144)
RED, GREEN, AMBER = (255, 123, 114), (126, 231, 135), (240, 190, 90)
W, M, PW = 1600, 20, 770  # image width, margin, panel width


def font(size, mono=True, extra=None):
    names = extra or (["consola.ttf", "DejaVuSansMono.ttf", "LiberationMono-Regular.ttf", "Menlo.ttc"] if mono
             else ["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf", "LiberationSans-Regular.ttf", "Helvetica.ttc"])
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            pass
    return ImageFont.load_default()


def _fit(t, f, w):
    """Hard-wrap one line to pixel width w; continuation lines are indented."""
    out = []
    while f.getlength(t) > w and len(t) > 4:
        k = len(t)
        while k > 1 and f.getlength(t[:k]) > w:
            k -= 1
        cut = t.rfind(" ", 0, k)
        k = cut if cut > k // 2 else k
        out.append(t[:k])
        t = "  " + t[k:].lstrip()
    return out + [t]


def term(lines, size=14, title="terminal", width=PW, min_h=0):
    """Render text lines (str or (str, color)) as a terminal-style panel image."""
    f, lh = font(size), int(size * 1.45)
    kf = font(size, False, ["malgun.ttf", "NanumGothic.ttf", "NotoSansCJK-Regular.ttc"])  # Hangul fallback
    rows = []
    for ln in lines:
        t, c = (ln, FG) if isinstance(ln, str) else ln
        ff = kf if any(ord(ch) > 127 for ch in t) else f
        rows += [(x, c, ff) for x in _fit(t, ff, width - 24)]
    h = max(34 + len(rows) * lh + 18, min_h)
    im = Image.new("RGB", (width, h), PANEL)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, width, 26], fill=(33, 38, 45))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([10 + i * 18, 8, 20 + i * 18, 18], fill=c)
    d.text((80, 5), title, font=font(13, False), fill=DIM)
    y = 34
    for t, c, ff in rows:
        d.text((12, y), t, font=ff, fill=c)
        y += lh
    return im


def _wrap(text, f, w):
    out, cur = [], ""
    for word in text.split():
        if f.getlength((cur + " " + word).strip()) > w:
            out.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    return out + [cur]


def compose(before, after, cap_b, cap_a, out):
    """Two labelled panels on a dark background, one caption under each, 1600 px wide."""
    panels = []
    for im in (before, after):
        if im.width != PW:
            im = im.resize((PW, round(im.height * PW / im.width)), Image.LANCZOS)
        panels.append(im)
    ph = max(p.height for p in panels)
    cf, lf = font(17, False), font(26, False)
    caps = [_wrap(c, cf, PW) for c in (cap_b, cap_a)]
    H = M + 44 + ph + 14 + 24 * max(len(c) for c in caps) + M
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for i, (p, label, col, cap) in enumerate(zip(panels, ("Before", "After"), (RED, GREEN), caps)):
        x = M + i * (PW + M)
        d.text((x, M), label, font=lf, fill=col)
        img.paste(p, (x, M + 44))
        for j, ln in enumerate(cap):
            d.text((x, M + 44 + ph + 14 + j * 24), ln, font=cf, fill=(170, 177, 187))
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    img.save(out)
    print("wrote", out, img.size)


import contextlib, datetime as dt, io, json, pathlib, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import gh_weekly_radar as radar

QUERIES = {"Blender": "blender addon OR blender in:name,description,topics", "MCP": "mcp-server OR model-context-protocol in:name,description"}
tmp = pathlib.Path(tempfile.mkdtemp())
(tmp / "q.json").write_text(json.dumps(QUERIES))
today = dt.date.today()
q = f"{QUERIES['MCP']} created:{radar.created_range(today, 21, 7)} stars:>=30"

# before: what the GitHub search API hands back for ONE repo (one page of the real response)
raw = radar.gh("search/repositories", q=q, sort="stars", order="desc", per_page="1")
raw_lines = json.dumps(raw, indent=2, ensure_ascii=False).splitlines()
total = raw.get("total_count", "?")
before = [(f"$ gh api -X GET search/repositories -f q='mcp-server OR ... created:...' | head", DIM)] + \
         [(l, FG) for l in raw_lines[:30]] + [("...", DIM), (f"{len(raw_lines)} lines of JSON for this one repo; {total} matches in all.", AMBER)]

# after: the real tool, writing its report into a scratch folder
with contextlib.redirect_stdout(io.StringIO()):
    radar.main(["--out", str(tmp / "reports"), "--queries", str(tmp / "q.json"), "--limit", "4"])
md = next((tmp / "reports").glob("*.md")).read_text(encoding="utf-8").splitlines()
rows = [[c.strip() for c in l.strip("|").split("|")] for l in md if l.startswith("|") and not l.startswith("|---")][1:]
after = [("$ python gh_weekly_radar.py --queries topics.json   # one row per repo", DIM),
         (f"{'Topic':8}{'Repo':34}{'Stars':>7}{'/day':>8}{'Age':>5}  Install risk", DIM)]
for t, repo, stars, per_day, age, lang, lic, risk, desc in rows:
    name = repo[1:repo.index("]")]
    after.append((f"{t:8}{name[:33]:34}{stars:>7}{per_day:>8}{age:>5}  {risk}", GREEN))
after += [("", FG), (f"{len(rows)} rows, newest repos first-seen only, sorted by stars per day.", AMBER)]
h = 34 + 33 * 21
compose(term([(l[:96], c) for l, c in before], 13, "raw GitHub API", min_h=h), term(after, 12, "gh_weekly_radar.py", min_h=h),
        "The raw search API response for a single repo (public GitHub data, via gh api).",
        "Real output of gh_weekly_radar.py for two topics: repos aged 7 to 21 days, ranked by stars per day, with an install-risk flag.",
        str(ROOT / "assets" / "before-after.png"))
