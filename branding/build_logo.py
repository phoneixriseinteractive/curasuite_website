"""Vector rebuild of the EXISTING CuraSuite logo + tagline.

Usage: python existing.py <out_dir> <Montserrat.ttf> <pylib_dir>
Geometry traced from docs/logo/curasuite-logo-for-website.png (1536x1024) and
regularised: the mark is point-symmetric about its centre, all slants share one angle.
"""
import os
import sys

OUT, FONT, LIB = sys.argv[1:4]
sys.path.insert(0, LIB)
from fontTools.ttLib import TTFont  # noqa: E402
from fontTools.varLib.instancer import instantiateVariableFont  # noqa: E402
from fontTools.pens.svgPathPen import SVGPathPen  # noqa: E402
from fontTools.pens.transformPen import TransformPen  # noqa: E402

PURPLE, VIOLET, WHITE = "#3614C8", "#5429E8", "#FFFFFF"
CYAN = "#22CBC6"          # existing logo's cyan (sampled #2CC8C8), lifted toward brand #20D6D0
TAG_ON_DARK = "#7FEAE6"   # soft cyan tagline on purple
INK = "#1B0F5E"

# ── Mark, in original-image pixels, centre (324, 501) ───────────────────────
H, DXS, W_ = 148, 111, 98   # bar height, horizontal slant run, bar width


def bar_back(x, y):   # "\" bar, top-left at (x, y)
    return [(x, y), (x + W_, y), (x + W_ + DXS, y + H), (x + DXS, y + H)]


def bar_fwd(x, y):    # "/" bar, top-left at (x, y)
    return [(x, y), (x + W_, y), (x + W_ - DXS, y + H), (x - DXS, y + H)]


CX, CY = 324, 501
WHITE_TOP = bar_back(277, 392)
CYAN_LEFT = bar_fwd(277, 392)


def rot(poly):
    return [(2 * CX - x, 2 * CY - y) for x, y in poly]


WHITE_BOT, CYAN_RIGHT = rot(WHITE_TOP), rot(CYAN_LEFT)
MARK_BOX = (CX - 165, CY - 109, CX + 165, CY + 109)  # x0, y0, x1, y1


def mark(fg, accent, s=1.0, ox=0.0, oy=0.0):
    def p(poly):
        return " ".join(f"{x * s + ox:.2f},{y * s + oy:.2f}" for x, y in poly)
    return (f'<polygon fill="{accent}" points="{p(CYAN_LEFT)}"/><polygon fill="{accent}" points="{p(CYAN_RIGHT)}"/>'
            f'<polygon fill="{fg}" points="{p(WHITE_TOP)}"/><polygon fill="{fg}" points="{p(WHITE_BOT)}"/>')


# ── Type (Montserrat Bold matches the existing wordmark) ────────────────────
BOLD = instantiateVariableFont(TTFont(FONT), {"wght": 640})
MED = instantiateVariableFont(TTFont(FONT), {"wght": 500})
TAG = "AI First Healthcare Solutions"


def text(font, s, size, x, y, trk=0.0):
    gs, cmap, hm = font.getGlyphSet(), font.getBestCmap(), font["hmtx"]
    k = size / font["head"].unitsPerEm
    d, cx = [], x
    for ch in s:
        g = cmap[ord(ch)]
        pen = SVGPathPen(gs)
        gs[g].draw(TransformPen(pen, (k, 0, 0, -k, cx, y)))
        d.append(pen.getCommands())
        cx += hm[g][0] * k + trk * size
    return " ".join(d), cx - x - trk * size


def cap(font, size):
    return font["OS/2"].sCapHeight / font["head"].unitsPerEm * size


def fit_tracking(font, s, size, width):
    _, w = text(font, s, size, 0, 0)
    return (width - w) / (len(s) - 1) / size


# Wordmark: original spans x 557→1381 (824 wide), cap height ≈109.
WM_X, WM_W = 557, 824
WM_TRK = 0.06


def wordmark_block(tagline, wm_cap=None):
    """Return (wm_d, tag_d) laid out in original-image coordinates."""
    # Size the wordmark so it spans the original width with the original's open letter-spacing.
    _, w1 = text(BOLD, "CURASUITE", 1, 0, 0, WM_TRK)
    size = WM_W / w1
    trk = WM_TRK
    c_wm = cap(BOLD, size)
    if not tagline:
        base = CY + c_wm / 2 + 4       # original sits slightly below mark centre
        return text(BOLD, "CURASUITE", size, WM_X, base, trk)[0], None
    tsize = 46            # sized so the (short) tagline spans the wordmark at ~0.12em tracking
    gap = 30
    blk = c_wm + gap + cap(MED, tsize)
    base = CY - blk / 2 + c_wm
    wm = text(BOLD, "CURASUITE", size, WM_X, base, trk)[0]
    ttrk = fit_tracking(MED, TAG, tsize, WM_W - 4)
    tg = text(MED, TAG, tsize, WM_X + 3, base + gap + cap(MED, tsize), ttrk)[0]
    return wm, tg


def svg(vb, w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{w:.0f}" height="{h:.0f}" '
            f'role="img" aria-label="{label}"><title>{label}</title>{body}</svg>\n')


BG = (f'<linearGradient id="bg" x1="0" y1="1" x2="1" y2="0">'
      f'<stop offset="0" stop-color="{PURPLE}"/><stop offset="1" stop-color="{VIOLET}"/></linearGradient>')
# Badge = the original purple panel (x 68→1467, y 247→773).
BX0, BY0, BX1, BY1, BR = 68, 247, 1467, 773, 24
LABEL_T = "CuraSuite — " + TAG


def badge(tagline):
    wm, tg = wordmark_block(tagline)
    body = (f"<defs>{BG}</defs><rect x='{BX0}' y='{BY0}' width='{BX1 - BX0}' height='{BY1 - BY0}' rx='{BR}' fill='url(#bg)'/>"
            + mark(WHITE, CYAN) + f"<path fill='{WHITE}' d='{wm}'/>"
            + (f"<path fill='{TAG_ON_DARK}' d='{tg}'/>" if tg else ""))
    w, h = BX1 - BX0, BY1 - BY0
    return svg(f"{BX0} {BY0} {w} {h}", w / 2, h / 2, body, LABEL_T if tagline else "CuraSuite")


def bare(tagline, on_dark):
    """No panel: for dark site sections (on_dark) or white backgrounds."""
    wm, tg = wordmark_block(tagline)
    fg, word, tagc = (WHITE, WHITE, TAG_ON_DARK) if on_dark else (PURPLE, PURPLE, INK)
    body = (mark(fg, CYAN) + f"<path fill='{word}' d='{wm}'/>"
            + (f"<path fill='{tagc}' d='{tg}'/>" if tg else ""))
    pad = 6
    x0, y0, x1, y1 = MARK_BOX[0] - pad, MARK_BOX[1] - pad, WM_X + WM_W + pad, MARK_BOX[3] + pad
    w, h = x1 - x0, y1 - y0
    return svg(f"{x0} {y0} {w} {h}", w / 2, h / 2, body, LABEL_T if tagline else "CuraSuite")


def icon(size=512, rx=112, mark_w=0.70):
    mw = MARK_BOX[2] - MARK_BOX[0]
    s = size * mark_w / mw
    ox = size / 2 - CX * s
    oy = size / 2 - CY * s
    body = f"<defs>{BG}</defs><rect width='{size}' height='{size}' rx='{rx}' fill='url(#bg)'/>" + mark(WHITE, CYAN, s, ox, oy)
    return svg(f"0 0 {size} {size}", size, size, body, "CuraSuite")


def mark_only(on_dark):
    pad = 4
    x0, y0, x1, y1 = MARK_BOX[0] - pad, MARK_BOX[1] - pad, MARK_BOX[2] + pad, MARK_BOX[3] + pad
    return svg(f"{x0} {y0} {x1 - x0} {y1 - y0}", (x1 - x0) / 2, (y1 - y0) / 2,
               mark(WHITE if on_dark else PURPLE, CYAN), "CuraSuite")


os.makedirs(OUT, exist_ok=True)
files = {
    "curasuite-logo-tagline.svg": badge(True),          # primary: existing panel logo + tagline
    "curasuite-logo.svg": badge(False),                 # existing panel logo, vector
    "curasuite-logo-tagline-white.svg": bare(True, True),   # for dark backgrounds, no panel
    "curasuite-logo-tagline-color.svg": bare(True, False),  # for white backgrounds, no panel
    "curasuite-mark.svg": mark_only(False),
    "curasuite-mark-white.svg": mark_only(True),
    "favicon.svg": icon(rx=116, mark_w=0.78),
    "curasuite-app-icon.svg": icon(rx=112, mark_w=0.68),
    "curasuite-app-icon-maskable.svg": icon(rx=0, mark_w=0.56),
}
for n, c in files.items():
    with open(os.path.join(OUT, n), "w", encoding="utf-8") as fh:
        fh.write(c)
print("ok", list(files))
