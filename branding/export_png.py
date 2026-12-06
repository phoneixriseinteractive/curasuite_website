"""Export the CuraSuite logo kit as PNGs.

Usage: python branding/export_png.py [out_dir]          (default: docs/logo/kit)

Everything is built from the vector files in static/img/brand/ (made by build_logo.py),
so every PNG is pixel-identical in shape and colour to the logo the site uses. Rendering
is done by headless Microsoft Edge (transparent background); Pillow downsizes favicons
and writes favicon.ico. It also writes the plain horizontal logos (no panel, no tagline)
back to static/img/brand/ as curasuite-logo-color.svg and curasuite-logo-white.svg, plus
curasuite-logo-tagline-color.png for the site header, curasuite-logo-color.png,
curasuite-logo-white.png for emails and
og-default.png (default share image).
"""
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "static" / "img" / "brand"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs" / "logo" / "kit"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

PURPLE, VIOLET, CYAN, WHITE, INK = "#3614C8", "#5429E8", "#22CBC6", "#FFFFFF", "#1B0F5E"
GRAD = (f'<linearGradient id="g" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="{PURPLE}"/>'
        f'<stop offset="1" stop-color="{VIOLET}"/></linearGradient>')


# ── Pieces, read from the site's SVGs ──────────────────────────────────────
def read_svg(name):
    s = (SRC / name).read_text(encoding="utf-8")
    vb = tuple(float(v) for v in re.search(r'viewBox="([^"]+)"', s).group(1).split())
    inner = re.sub(r"^<svg[^>]*>|</svg>\s*$", "", s.strip())
    inner = re.sub(r"<title>.*?</title>", "", inner)
    return inner, vb


def paths(name):
    return re.findall(r"<path fill='[^']*' d='([^']*)'/>", (SRC / name).read_text(encoding="utf-8"))


def bbox(d):
    """Bounds of an absolute path (M/L/Q/C/H/V/Z, as fontTools' SVGPathPen writes it)."""
    xs, ys, x, y = [], [], 0.0, 0.0
    for cmd, args in re.findall(r"([MLQCHVZ])([^MLQCHVZ]*)", d):
        n = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?(?:e-?\d+)?", args)]
        if cmd == "H":
            x = n[-1]
        elif cmd == "V":
            y = n[-1]
        elif n:
            xs += n[0::2]
            ys += n[1::2]
            x, y = n[-2], n[-1]
        xs.append(x)
        ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


WORD = paths("curasuite-logo.svg")[0]                 # CURASUITE, centred on the mark
MARK_COLOR, MARK_VB = read_svg("curasuite-mark.svg")
MARK_WHITE, _ = read_svg("curasuite-mark-white.svg")
CX, CY, MW, MH = 324, 501, 330, 218                    # mark centre and size (build_logo.py)


def horizontal(fg):
    """Mark + CURASUITE, no panel, no tagline (same box as the tagline lockups)."""
    _, vb = read_svg("curasuite-logo-tagline-color.svg")
    mark = MARK_COLOR if fg == PURPLE else MARK_WHITE
    return mark + f"<path fill='{fg}' d='{WORD}'/>", vb


def stacked(fg):
    """Mark above CURASUITE, as in the square social logo."""
    x0, y0, x1, y1 = bbox(WORD)
    s = (x1 - x0) * 0.85 / MW
    cx, gap = (x0 + x1) / 2, MH * s * 0.2
    my = y0 - gap - MH / 2 * s
    mark = MARK_COLOR if fg == PURPLE else MARK_WHITE
    body = (f'<g transform="translate({cx - CX * s:.2f} {my - CY * s:.2f}) scale({s:.4f})">{mark}</g>'
            f"<path fill='{fg}' d='{WORD}'/>")
    pad = 8
    top = my - MH / 2 * s
    return body, (x0 - pad, top - pad, x1 - x0 + 2 * pad, y1 - top + 2 * pad)


def nested(art, x, y, w, h):
    body, vb = art
    return (f'<svg x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'viewBox="{" ".join(f"{v:g}" for v in vb)}">{body}</svg>')


def fit(art, cw, ch, max_w, max_h):
    """Centre `art` in a cw×ch canvas, as large as fits in max_w×max_h."""
    _, (_, _, w, h) = art
    k = min(max_w / w, max_h / h)
    return nested(art, (cw - w * k) / 2, (ch - h * k) / 2, w * k, h * k)


def doc(body, w, h):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f"<defs>{GRAD}</defs>{body}</svg>")


# ── Rendering ───────────────────────────────────────────────────────────────
TMP = Path(tempfile.mkdtemp(prefix="cs-logo-"))


def render(svg, w, h, out):
    html = TMP / "page.html"
    html.write_text(f'<html><body style="margin:0;background:transparent;overflow:hidden">{svg}</body></html>',
                    encoding="utf-8")
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--user-data-dir={TMP / 'profile'}", "--default-background-color=00000000",
                    f"--window-size={w},{h}", f"--screenshot={out}", html.as_uri()],
                   check=True, capture_output=True)
    with Image.open(out) as im:
        assert im.size == (w, h), (out, im.size)


def export(art, out, width):
    _, (_, _, vw, vh) = art
    h = round(width * vh / vw)
    render(doc(nested(art, 0, 0, width, h), width, h), width, h, OUT / out)


def square(art, out, size, *, rx=0.0, bg=True, inset=0.0):
    rect = f'<rect width="{size}" height="{size}" rx="{size * rx:.2f}" fill="url(#g)"/>' if bg else ""
    m = size * (1 - inset)
    render(doc(rect + fit(art, size, size, m, m), size, size), size, size, OUT / out)


written = []


def write_svg(art, name):
    body, vb = art
    w, h = vb[2] / 2, vb[3] / 2
    (SRC / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(f"{v:g}" for v in vb)}" '
        f'width="{w:g}" height="{h:g}" role="img" aria-label="CuraSuite"><title>CuraSuite</title>{body}</svg>\n',
        encoding="utf-8", newline="\n")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    write_svg(horizontal(PURPLE), "curasuite-logo-color.svg")
    write_svg(horizontal(WHITE), "curasuite-logo-white.svg")
    panel = read_svg("curasuite-logo.svg")
    panel_t = read_svg("curasuite-logo-tagline.svg")
    tag_color = read_svg("curasuite-logo-tagline-color.svg")
    tag_white = read_svg("curasuite-logo-tagline-white.svg")
    h_color, h_white = horizontal(PURPLE), horizontal(WHITE)
    s_color, s_white = stacked(PURPLE), stacked(WHITE)
    mark_c, mark_w = (MARK_COLOR, MARK_VB), (MARK_WHITE, MARK_VB)

    # 1. Horizontal logos — web (800 px) and high-res (2400 px)
    for name, art in [("curasuite-logo-color", h_color), ("curasuite-logo-white", h_white),
                      ("curasuite-logo-tagline-color", tag_color), ("curasuite-logo-tagline-white", tag_white),
                      ("curasuite-logo-panel", panel), ("curasuite-logo-panel-tagline", panel_t)]:
        for w in (800, 2400):
            export(art, f"1-horizontal/{name}-{w}w.png", w)
    # The site header uses the colour PNG (800 px wide = sharp up to ~3.5x at 40 px tall).
    (SRC / "curasuite-logo-color.png").write_bytes((OUT / "1-horizontal/curasuite-logo-color-800w.png").read_bytes())
    # The site header shows the tagline version (AI First Healthcare Solutions).
    (SRC / "curasuite-logo-tagline-color.png").write_bytes(
        (OUT / "1-horizontal/curasuite-logo-tagline-color-800w.png").read_bytes())
    # White PNG for HTML emails (templates/emails/base.html); email clients don't show SVG.
    (SRC / "curasuite-logo-white.png").write_bytes((OUT / "1-horizontal/curasuite-logo-white-800w.png").read_bytes())

    # 2. Stacked logos
    for name, art in [("curasuite-logo-stacked-color", s_color), ("curasuite-logo-stacked-white", s_white)]:
        for w in (600, 1800):
            export(art, f"2-stacked/{name}-{w}w.png", w)

    # 3. Symbol only
    for name, art in [("curasuite-mark-color", mark_c), ("curasuite-mark-white", mark_w)]:
        for w in (256, 1024):
            export(art, f"3-mark/{name}-{w}w.png", w)

    # 4. Favicons & app icons — drawn at 1024 and downsized so small sizes stay crisp
    big = OUT / "4-favicon" / "_master.png"
    square(mark_w, big.relative_to(OUT).as_posix(), 1024, rx=116 / 512, inset=0.22)
    with Image.open(big) as master:
        for s in (16, 32, 48, 64, 96, 128, 192, 256, 512):
            master.resize((s, s), Image.LANCZOS).save(OUT / f"4-favicon/favicon-{s}.png", optimize=True)
        master.save(OUT / "4-favicon/favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
    big.unlink()
    square(mark_w, "4-favicon/apple-touch-icon-180.png", 180, inset=0.32)       # iOS rounds the corners
    square(mark_w, "4-favicon/app-icon-1024.png", 1024, rx=112 / 512, inset=0.32)
    square(mark_w, "4-favicon/app-icon-maskable-512.png", 512, inset=0.44)       # Android safe zone

    # 5. Social
    square(s_white, "5-social/profile-picture-1080.png", 1080, inset=0.42)    # circle-crop safe
    render(doc('<rect width="1200" height="630" fill="url(#g)"/>' + fit(tag_white, 1200, 630, 840, 300), 1200, 630),
           1200, 630, OUT / "5-social/share-image-1200x630.png")
    # Default og:image for pages without their own (templates/base/base.html).
    (SRC / "og-default.png").write_bytes((OUT / "5-social/share-image-1200x630.png").read_bytes())

    # Preview sheet of every lockup on light and dark
    rows = [h_color, tag_color, s_color, mark_c]
    dark = [h_white, tag_white, s_white, mark_w]
    W, RH = 1600, 260
    body = f'<rect width="{W}" height="{RH * 5}" fill="#F4F2FB"/><rect x="{W / 2}" width="{W / 2}" height="{RH * 4}" fill="url(#g)"/>'
    for i, (a, b) in enumerate(zip(rows, dark)):
        body += f'<g transform="translate(0 {i * RH})">{fit(a, W / 2, RH, 640, 150)}</g>'
        body += f'<g transform="translate({W / 2} {i * RH})">{fit(b, W / 2, RH, 640, 150)}</g>'
    body += f'<g transform="translate(0 {RH * 4})">{fit(panel_t, W / 2, RH, 640, 200)}</g>'
    icon = f'<rect width="200" height="200" rx="{200 * 116 / 512:.1f}" fill="url(#g)"/>' + fit(mark_w, 200, 200, 156, 156)
    body += f'<svg x="{W * 0.75 - 100}" y="{RH * 4 + 30}" width="200" height="200" viewBox="0 0 200 200">{icon}</svg>'
    render(doc(body, W, RH * 5), W, RH * 5, OUT / "preview.png")

    for p in sorted(OUT.rglob("*.png")) + sorted(OUT.rglob("*.ico")):
        with Image.open(p) as im:
            print(f"{p.relative_to(OUT).as_posix():55} {im.size[0]}x{im.size[1]}  {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
