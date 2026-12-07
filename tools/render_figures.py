import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
DATA = json.loads((ROOT / "data" / "ratings.json").read_text())
USAGE = json.loads((ROOT / "data" / "key-usage.json").read_text())["usage"]

U = 64
KEY = 58
PAD = 28
STAGGER = [0.38, 0.12, 0.0, 0.14, 0.23]

SURFACE = "#12161d"
KEYFILL = "#1b1f27"
KEYSTROKE = "#2b313d"
INK = "#e8eaf0"
INK2 = "#c3c9d4"
MUTED = "#8b93a3"
FAINT = "#4a5160"
GRID = "#242b37"
ACCENT = "#a796ff"
NEUTRAL = "#5d6574"
SWAP = "#e07b2e"
CYCLE = "#4a9bf0"
FINGERS = {"pinky": "#9887ef", "ring": "#00a888", "middle": "#338ced", "index": "#d28e05"}
FINGER_OF_COL = ["pinky", "ring", "middle", "index", "index", "index", "index", "middle", "ring", "pinky"]
RAMP = ["#0e3d7e", "#0f4a96", "#1757ac", "#1b64be", "#2370cd", "#257de0", "#338ced", "#519ced", "#6aabf1", "#84b9f3", "#9dc8f7", "#b6d5f8", "#cce3fd"]
SANS = "-apple-system, BlinkMacSystemFont, Inter, Segoe UI, Roboto, Helvetica Neue, sans-serif"
MONO = "JetBrains Mono, ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

IRIS = ["flhwkqpouj", "srntbycaei", "zxmdv'g,./"]
FOCAL = ["vlhgkqfouj", "srntbycaei", "zxmdp'w,./"]
DHORF = ["vlhkqjfou,", "srntwycaei", "zxmdbpg';."]


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def text(x, y, s, size, fill=INK, weight=500, anchor="middle", family=None, extra=""):
    fam = f' font-family="{family}"' if family else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
            f'text-anchor="{anchor}" dominant-baseline="central"{fam}{extra}>{esc(s)}</text>')


def svg(width, height, body, title):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width:.0f} {height:.0f}" role="img" '
            f'font-family="{SANS}"><title>{esc(title)}</title>'
            f'<rect width="100%" height="100%" rx="18" fill="{SURFACE}"/>' + "".join(body) + "</svg>\n")


def key_xy(col, row, x0, y0, gap):
    half = 0 if col < 5 else 1
    c = col if col < 5 else 9 - col
    x = x0 + col * U + half * gap
    y = y0 + (row + STAGGER[c]) * U
    return x, y


def key(x, y, label, fill=KEYFILL, stroke=KEYSTROKE, ink=INK, size=24, bar=None, weight=600, dash=False, width=1.5):
    d = ' stroke-dasharray="4 4"' if dash else ""
    out = [f'<rect x="{x:.1f}" y="{y:.1f}" width="{KEY}" height="{KEY}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="{width}"{d}/>']
    if bar:
        out.append(f'<rect x="{x + 10:.1f}" y="{y + KEY - 7:.1f}" width="{KEY - 20}" height="3" rx="1.5" fill="{bar}"/>')
    if label:
        out.append(text(x + KEY / 2, y + KEY / 2 - 1, label, size, ink, weight, family=MONO))
    return out


def tint(hex_color, alpha):
    r, g, b = (int(hex_color[i:i + 2], 16) for i in (1, 3, 5))
    br, bg, bb = (int(KEYFILL[i:i + 2], 16) for i in (1, 3, 5))
    mix = lambda a, c: round(c * alpha + a * (1 - alpha))
    return f"#{mix(br, r):02x}{mix(bg, g):02x}{mix(bb, b):02x}"


def board_size(gap):
    return 10 * U + gap - (U - KEY), (3 + max(STAGGER)) * U - (U - KEY)


def fig_layout():
    gap = 0.9 * U
    bw, bh = board_size(gap)
    x0, y0 = PAD, PAD
    lo, hi = math.log(0.1), math.log(14)
    shade = lambda v: (math.log(v) - lo) / (hi - lo)
    body = []
    for row, letters in enumerate(IRIS):
        for col, ch in enumerate(letters):
            x, y = key_xy(col, row, x0, y0, gap)
            if ch not in USAGE:
                body += key(x, y, ch, KEYFILL, KEYSTROKE, FAINT, 22, weight=500, dash=True)
                continue
            v = USAGE[ch]
            t = shade(v)
            fill = RAMP[min(len(RAMP) - 1, max(0, round(t * (len(RAMP) - 1))))]
            ink = "#0b0e13" if t > 0.62 else INK
            body.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{KEY}" height="{KEY}" rx="10" fill="{fill}"><title>{esc(ch)}: {v:.2f} %</title></rect>')
            body.append(text(x + KEY / 2, y + KEY / 2 - 7, ch, 26, ink, 650, family=MONO))
            body.append(text(x + KEY / 2, y + KEY / 2 + 16, f"{v:.1f}", 11, ink, 500, family=MONO))
    sy = y0 + bh + 30
    sw = bw * 0.6
    sx = x0 + (bw - sw) / 2
    for k, c in enumerate(RAMP):
        body.append(f'<rect x="{sx + k * sw / len(RAMP):.1f}" y="{sy:.1f}" width="{sw / len(RAMP) + 0.5:.1f}" height="8" fill="{c}"/>')
    for v in (0.2, 1, 5):
        body.append(text(sx + shade(v) * sw, sy + 24, f"{v:g} %", 12, MUTED, 500))
    body.append(text(x0 + bw / 2, sy + 50, "share of keystrokes, shai corpus · punctuation not counted, apostrophe counted", 13, MUTED, 500))
    return svg(bw + 2 * PAD, sy + 74, body, "The Iris layout as a heat map of key usage")


CORE_GROUPS = {"consonants": {(1, 0), (1, 1), (1, 2), (1, 3)}, "vowels": {(1, 7), (1, 8), (1, 9), (0, 7), (0, 8)},
               "familiar": {(2, 0), (2, 1), (2, 7), (2, 8), (2, 9)}}


def fig_core():
    gap = 0.9 * U
    bw, bh = board_size(gap)
    x0, y0 = PAD, PAD
    body = []
    colors = {"consonants": "#338ced", "vowels": ACCENT, "familiar": "#8b93a3"}
    for row, letters in enumerate(IRIS):
        for col, ch in enumerate(letters):
            x, y = key_xy(col, row, x0, y0, gap)
            group = next((g for g, s in CORE_GROUPS.items() if (row, col) in s), None)
            if group:
                c = colors[group]
                body += key(x, y, ch, tint(c, 0.22), tint(c, 0.7), INK, 26)
            else:
                body += key(x, y, "", "none", GRID, dash=True)
    ly = y0 + bh + 34
    items = [("consonants", "s r n t"), ("vowels", "a e i + o u"), ("familiar", "z x , . /")]
    lx = x0 + 12
    step = (bw - 24) / len(items)
    for i, (g, label) in enumerate(items):
        cx = lx + i * step
        body.append(f'<rect x="{cx:.1f}" y="{ly - 6:.1f}" width="12" height="12" rx="3" fill="{colors[g]}"/>')
        body.append(text(cx + 20, ly, label, 14, INK2, 500, "start", MONO))
    return svg(bw + 2 * PAD, ly + 30, body, "The core of Iris: srnt, aei with ou above, c on its own finger, z x , . / in place")


def arrow(x1, y1, x2, y2, color, bend=-0.35, width=3):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1
    cx, cy = mx - dy * bend, my + dx * bend
    t = 0.86
    ex = (1 - t) ** 2 * x1 + 2 * (1 - t) * t * cx + t * t * x2
    ey = (1 - t) ** 2 * y1 + 2 * (1 - t) * t * cy + t * t * y2
    ang = math.atan2(y2 - ey, x2 - ex)
    hx1, hy1 = x2 - 12 * math.cos(ang - 0.45), y2 - 12 * math.sin(ang - 0.45)
    hx2, hy2 = x2 - 12 * math.cos(ang + 0.45), y2 - 12 * math.sin(ang + 0.45)
    return [f'<path d="M{x1:.1f},{y1:.1f} Q{cx:.1f},{cy:.1f} {x2:.1f},{y2:.1f}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/>',
            f'<path d="M{hx1:.1f},{hy1:.1f} L{x2:.1f},{y2:.1f} L{hx2:.1f},{hy2:.1f}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>']


def right_hand(top, home, x0, y0, show, path, title, sub, color):
    body = []
    pos = {}
    for row, letters in enumerate((top, home)):
        for i, ch in enumerate(letters):
            col = 5 + i
            c = 9 - col
            x = x0 + i * U
            y = y0 + (row + STAGGER[c]) * U
            pos[ch] = (x + KEY / 2, y + KEY / 2)
            if ch in show:
                finger = FINGERS[FINGER_OF_COL[col]]
                body += key(x, y, ch, tint(finger, 0.2), tint(finger, 0.6), INK, 26, finger)
            else:
                body += key(x, y, "", "none", GRID, dash=True)
    (a, b) = path
    (x1, y1), (x2, y2) = pos[a], pos[b]
    if abs(x1 - x2) > U * 1.5:
        body += arrow(x1, y1 - KEY / 2 - 2, x2 + KEY / 2 - 6, y2 - 12, color, 0.32)
    else:
        body += arrow(x1 - 8, y1 - 14, x2 + 6, y2 + 16, color, -0.3)
    body.append(text(x0, y0 + 2.6 * U + 18, title, 17, INK, 650, "start"))
    body.append(text(x0, y0 + 2.6 * U + 42, sub, 14, MUTED, 500, "start"))
    return body


def fig_aei():
    x0, y0 = PAD + 4, PAD
    w = 5 * U - (U - KEY)
    sep = 84
    body = []
    body += right_hand("qpouj", "ycaei", x0, y0, set("ouaei"), ("i", "o"), "Iris: o u over a e", "io = pinky → middle", ACCENT)
    body += right_hand("'guoy", "pdeai", x0 + w + sep, y0, set("uoyeai"), ("i", "o"), "eai: u o y over e a i", "io = pinky → ring", "#ff7a85")
    return svg(2 * w + sep + 2 * PAD + 8, y0 + 2.6 * U + 70, body, "The io bigram in Iris and in an eai block")


def fig_diff(a, b, name_a, name_b, moves, title):
    gap = 0.9 * U
    bw, bh = board_size(gap)
    label_w = 104
    x0 = PAD + label_w
    body = []
    color_of = {ch: color for _, color, letters in moves for ch in letters}
    for i, (rows, name) in enumerate(((a, name_a), (b, name_b))):
        y0 = PAD + i * (bh + 34)
        body.append(text(PAD, y0 + bh / 2 - 6, name, 20, INK if i else INK2, 700, "start"))
        for row, letters in enumerate(rows):
            for col, ch in enumerate(letters):
                x, y = key_xy(col, row, x0, y0, gap)
                if a[row][col] != b[row][col]:
                    c = color_of[ch]
                    body += key(x, y, ch, tint(c, 0.24), c, INK, 26, width=2)
                else:
                    body += key(x, y, ch, KEYFILL, KEYSTROKE, FAINT, 22, weight=500)
    ly = PAD + 2 * bh + 34 + 34
    lx = x0
    for label, color, _ in moves:
        body.append(f'<rect x="{lx:.1f}" y="{ly - 7:.1f}" width="14" height="14" rx="4" fill="{tint(color, 0.24)}" stroke="{color}" stroke-width="2"/>')
        body.append(text(lx + 24, ly, label, 16, INK2, 500, "start"))
        lx += 24 + 9.4 * len(label) + 48
    return svg(bw + label_w + 2 * PAD, ly + 30, body, title)


def left_hand(rows, x0, y0, path, title, sub, color):
    body = []
    pos = {}
    for row, letters in enumerate(rows):
        for col, ch in enumerate(letters[:5]):
            x = x0 + col * U
            y = y0 + (row + STAGGER[col]) * U
            pos[ch] = (x + KEY / 2, y + KEY / 2)
            if ch in path:
                finger = FINGERS[FINGER_OF_COL[col]]
                body += key(x, y, ch, tint(finger, 0.22), tint(finger, 0.7), INK, 26, finger)
            else:
                body += key(x, y, ch, KEYFILL, KEYSTROKE, FAINT, 22, weight=500)
    (x1, y1), (x2, y2) = pos[path[0]], pos[path[1]]
    body += arrow(x1, y1 - 18, x2 + 4, y2 - 20, color, 0.45 if y1 == y2 else 0.25)
    body.append(text(x0, y0 + 3.5 * U + 14, title, 17, INK, 650, "start"))
    body.append(text(x0, y0 + 3.5 * U + 38, sub, 14, MUTED, 500, "start"))
    return body


def fig_wh():
    x0, y0 = PAD + 4, PAD + 18
    w = 5 * U - (U - KEY)
    sep = 84
    body = []
    body += left_hand(DHORF, x0, y0, "wh", "dhorf", "w on the inner column: a lateral stretch", "#ff7a85")
    body += left_hand(IRIS, x0 + w + sep, y0, "wh", "Iris", "w on the index top: a roll along the row", ACCENT)
    return svg(2 * w + sep + 2 * PAD + 8, y0 + 3.5 * U + 66, body, "Where wh lands in dhorf and in Iris")


COST = {
    "top": [89.18, 26.90, 12.34, 38.96, 26.75],
    "home": [60.07, 1.77, 1.45, 1.84, 2.03],
    "bottom": [74.79, 12.89, 17.97, 20.98, 19.97],
}


def fig_cost():
    cols = ["inner", "index", "middle", "ring", "pinky"]
    cell_w, cell_h = 104, 70
    left, top = PAD + 78, PAD + 30
    lo, hi = math.log(1.2), math.log(95)
    body = []
    for i, c in enumerate(cols):
        body.append(text(left + i * cell_w + cell_w / 2, top - 16, c, 13, MUTED, 600))
    for r, (row, values) in enumerate(COST.items()):
        y = top + r * cell_h
        body.append(text(left - 14, y + cell_h / 2, row, 13, MUTED, 600, "end"))
        for i, v in enumerate(values):
            t = (math.log(v) - lo) / (hi - lo)
            fill = RAMP[min(len(RAMP) - 1, max(0, round(t * (len(RAMP) - 1))))]
            ink = "#0b0e13" if t > 0.62 else INK
            x = left + i * cell_w
            body.append(f'<rect x="{x + 2:.1f}" y="{y + 2:.1f}" width="{cell_w - 4}" height="{cell_h - 4}" rx="8" fill="{fill}"><title>{row} {cols[i]}: {v} mJ</title></rect>')
            body.append(text(x + cell_w / 2, y + cell_h / 2 - 7, f"{v:.2f}", 19, ink, 700, family=MONO))
            body.append(text(x + cell_w / 2, y + cell_h / 2 + 15, "mJ", 11, ink, 500))
    sy = top + 3 * cell_h + 26
    sw = 5 * cell_w
    for k, c in enumerate(RAMP):
        body.append(f'<rect x="{left + k * sw / len(RAMP):.1f}" y="{sy:.1f}" width="{sw / len(RAMP) + 0.5:.1f}" height="8" fill="{c}"/>')
    for v in (1.5, 5, 15, 50):
        t = (math.log(v) - lo) / (hi - lo)
        body.append(text(left + t * sw, sy + 24, f"{v:g} mJ", 12, MUTED, 500))
    return svg(left + sw + PAD + 8, sy + 50, body, "Erg cost of one keystroke from home, right hand, millijoules")


def pct(a, b):
    return (a / b - 1) * 100


def fig_rating():
    rows = DATA["layouts"]
    iris = next(r for r in rows if r["name"] == "iris")
    others = sorted((r for r in rows if r["name"] != "iris"), key=lambda r: r["erg_j"])
    names = {"iris": "Iris", "graphite": "Graphite", "gallium": "Gallium", "focal": "Focal", "isrt": "ISRT", "dhorf": "dhorf",
             "mtgap30": "MTGAP", "canary": "Canary", "boo": "Boo", "sturdy": "Sturdy", "semimak": "Semimak", "colemak_dh": "Colemak-DH",
             "colemak": "Colemak", "halmak": "Halmak", "workman": "Workman", "dvorak": "Dvorak", "qwerty": "QWERTY"}
    left, right = PAD + 118, 150
    plot_w = 560
    row_h = 30
    top = PAD + 44
    cap = 50.0
    scale = plot_w / cap
    body = []
    for t in range(0, 51, 10):
        x = left + t * scale
        body.append(f'<line x1="{x:.1f}" y1="{top - 10}" x2="{x:.1f}" y2="{top + (len(others) + 1) * row_h}" stroke="{GRID}" stroke-width="1"/>')
        body.append(text(x, top - 24, f"+{t}%" if t else "0", 12, MUTED, 500))
    y = top
    body.append(f'<rect x="{PAD - 6:.1f}" y="{y - 1:.1f}" width="{left + plot_w + right - 2 * PAD + 12:.1f}" height="{row_h - 2}" rx="6" fill="{tint(ACCENT, 0.14)}"/>')
    body.append(text(left - 14, y + row_h / 2 - 1, "Iris", 14, INK, 700, "end"))
    body.append(f'<rect x="{left - 2:.1f}" y="{y + 5:.1f}" width="4" height="{row_h - 12}" rx="2" fill="{ACCENT}"/>')
    body.append(text(left + 14, y + row_h / 2 - 1, f"{iris['erg_j']:,.1f} J · 1st of {DATA['field']}".replace(",", " "), 13, INK, 600, "start"))
    for r in others:
        y += row_h
        p = pct(r["erg_j"], iris["erg_j"])
        w = min(p, cap) * scale
        clipped = p > cap
        body.append(text(left - 14, y + row_h / 2 - 1, names[r["name"]], 14, INK2, 500, "end"))
        body.append(f'<rect x="{left:.1f}" y="{y + 7:.1f}" width="{max(w, 2):.1f}" height="{row_h - 14}" rx="4" fill="{NEUTRAL}"><title>{names[r["name"]]}: {r["erg_j"]} J, +{p:.1f}%, place {r["erg_place"]}</title></rect>')
        if clipped:
            bx = left + w - 16
            body.append(f'<path d="M{bx:.1f},{y + 5:.1f} l6,{row_h - 10} M{bx + 7:.1f},{y + 5:.1f} l6,{row_h - 10}" stroke="{SURFACE}" stroke-width="3"/>')
        label = f"+{p:.1f}%  #{r['erg_place']}"
        body.append(text(left + w + 8, y + row_h / 2 - 1, label, 12.5, INK2 if not clipped else INK, 500, "start", MONO))
    return svg(left + plot_w + right, y + row_h + PAD + 4, body, "Erg: energy to type 100 000 characters at 150 wpm, relative to Iris")


def fig_sensitivity():
    rows = [("Iris", "iris_place", ACCENT), ("Graphite", "graphite", NEUTRAL), ("Focal", "focal", NEUTRAL), ("dhorf", "dhorf", NEUTRAL)]
    sens = DATA["sensitivity"]
    left, plot_w, row_h = PAD + 118, 640, 58
    top = PAD + 30
    lo, hi = math.log(1), math.log(DATA["field"])
    xof = lambda p: left + (math.log(p) - lo) / (hi - lo) * plot_w
    body = []
    for t in (1, 2, 5, 10, 20, 50, 100, 200, 313):
        x = xof(t)
        body.append(f'<line x1="{x:.1f}" y1="{top - 8}" x2="{x:.1f}" y2="{top + len(rows) * row_h}" stroke="{GRID}" stroke-width="1"/>')
        body.append(text(x, top + len(rows) * row_h + 18, f"{t}", 12, MUTED, 500))
    body.append(text(left + plot_w / 2, top + len(rows) * row_h + 42, f"place among {DATA['field']} layouts (log scale)", 12.5, MUTED, 500))
    for i, (name, field, color) in enumerate(rows):
        cy = top + i * row_h + row_h / 2
        body.append(text(left - 30, cy, name, 15, INK if i == 0 else INK2, 700 if i == 0 else 500, "end"))
        counts = {}
        for s in sens:
            p = s[field]
            k = counts.get(p, 0)
            counts[p] = k + 1
            dy = (k % 5 - 2) * 6 if k else 0
            base = s["variant"] == "model as is"
            fill = "none" if base else color
            stroke = INK if base else SURFACE
            r = 7 if base else 5.5
            body.append(f'<circle cx="{xof(p):.1f}" cy="{cy + dy:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{2 if base else 1.5}" opacity="{1 if base else 0.85}"><title>{name}, {s["variant"]}: place {p}</title></circle>')
    return svg(left + plot_w + PAD + 20, top + len(rows) * row_h + 66, body, "Place of Iris, Graphite, Focal and dhorf under 32 variants of the Erg model")


def main():
    OUT.mkdir(exist_ok=True)
    files = {
        "iris.svg": fig_layout(),
        "core.svg": fig_core(),
        "aei-eai.svg": fig_aei(),
        "focal-iris.svg": fig_diff(FOCAL, IRIS, "Focal", "Iris", [("swap  w ↔ g", SWAP, "wg"), ("cycle  f → v → p → f", CYCLE, "fvp")],
                                   "Focal and Iris: w and g swap, f, v and p rotate"),
        "wh.svg": fig_wh(),
        "cost-map.svg": fig_cost(),
        "erg-rating.svg": fig_rating(),
        "sensitivity.svg": fig_sensitivity(),
    }
    for name, content in files.items():
        (OUT / name).write_text(content)
        print("wrote", OUT / name, file=sys.stderr)


if __name__ == "__main__":
    main()
