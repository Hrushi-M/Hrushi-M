#!/usr/bin/env python3
"""Build the profile README and its images, in a light and a dark edition.

    python3 tools/build_readme.py --icons PATH/TO/simple-icons/icons

Writes README.md, assets/light/*.svg and assets/dark/*.svg. Edit the facts below, then rebuild.
Needs only the Python 3 standard library. Icons: Simple Icons (npm: simple-icons, CC0).
"""
import argparse
import re
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
SERIF = "Georgia, 'Times New Roman', 'DejaVu Serif', serif"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'DejaVu Sans Mono', Menlo, Consolas, monospace"

THEMES = {
    "dark": dict(panel="#16171A", rule="#2E2F34", rule2="#45464C", ink="#EEE8DC", muted="#B0ABA0", faint="#86827A",
                 coral="#EC5B44", blue="#6FA8E2", green="#5CBD90", gold="#E6AD50", chip="#1E1F23"),
    "light": dict(panel="#FBF8F1", rule="#DED7C8", rule2="#C2BAA9", ink="#1B1A18", muted="#4F4B44", faint="#7A746A",
                  coral="#C5402A", blue="#2D6BAA", green="#2B805A", gold="#9A6A1C", chip="#F3EEE3"),
}

# ---------- facts ----------
NAME = "Hrushikesh M"
KICKER = "MYSURU, INDIA"
DECK = ["Turning ideas into working prototypes", "with web tech and AI."]
STATUS = "OPEN TO INTERNSHIPS"
LEDGER = [("STUDY", "BCA, NIE FGC Mysuru"), ("CGPA", "9.42"), ("PODIUMS", "National 2nd · State 3rd"),
          ("CLASS OF", "2028")]
EMAIL = "hrushi16mysore@gmail.com"
LINKEDIN = "https://www.linkedin.com/in/hrushikesh-m-b063a23b7"

# label, icon, one line
FOCUS = [("CYBERSECURITY", "shield", "Threat detection, SOC tools"),
         ("ARTIFICIAL INTELLIGENCE", "spark", "Agents, chatbots, ML"),
         ("FULL-STACK WEB DEV", "code", "React, Node, Flask, SQL")]

# slug, accent, label, note, title, description, stack, link
PLATES = [
    ("vision-guard", "coral", "ANDROID", "2ND PLACE · NATIONAL", "Vision Guard",
     "Privacy-first Android app that uses on-device face detection to protect your eyes, your screen and your time.",
     "Android · on-device ML", "https://github.com/Hrushi-M/Vision-Guard"),
    ("login-after-dark", "blue", "SECURITY", "SOC DASHBOARD", "Login After Dark",
     "Flags impossible travel and account takeover, then lets you authorize or block a device in one tap.",
     "Python · Flask · SQLite", "https://github.com/Hrushi-M/Login-After-Dark"),
    ("medicore", "green", "HEALTHCARE", "BUILT IN 90 MIN", "MediCore",
     "Hospital ERP for patients, appointments, beds and the emergency queue, with role-aware access.",
     "React · Vite · Express", "https://github.com/Hrushi-M/HospitalERP"),
    ("gayatri-ecc", "gold", "NON-PROFIT", "LAUNCHING SOON", "Gayatri ECC Trust",
     "A website built pro bono for an NGO, so the trust can share its work and reach more people.",
     "PHP · MySQL · JavaScript", None),
]

CHIPS = [("email", "Email", f"mailto:{EMAIL}"), ("linkedin", "LinkedIn", LINKEDIN),
         ("github", "GitHub", "https://github.com/Hrushi-M"), ("resume", "Resume (PDF)", "Resume/Hrushikesh_M_Resume.pdf")]

# Motion: each animation plays once (the switch repeats) with fill-mode backwards, so a viewer without
# animation support, or with reduced motion on, sees the finished picture.
MOTION = (".draw{stroke-dasharray:1;animation:draw 1.1s cubic-bezier(.6,0,.2,1) backwards}"
          "@keyframes draw{from{stroke-dashoffset:1}}"
          ".up{animation:up .8s cubic-bezier(.2,.7,.2,1) backwards}@keyframes up{from{opacity:0;transform:translateY(12px)}}"
          ".blink{animation:blink 1s steps(1) 2s 3}@keyframes blink{50%{opacity:0}}"
          ".ring{transform-box:fill-box;transform-origin:center;animation:ring 2.4s ease-out 1.6s infinite backwards}"
          "@keyframes ring{from{transform:scale(1);opacity:.55}to{transform:scale(3.2);opacity:0}}"
          ".knob{animation:knob 7s cubic-bezier(.6,0,.2,1) 2.4s infinite}"
          "@keyframes knob{0%,62%,100%{transform:translateX(0)}70%,88%{transform:translateX(var(--go))}}"
          "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")


# ---------- helpers ----------
def tx(x, y, s, size, fill, family=SANS, weight=400, anchor=None, spacing=None, italic=False, cls=None, delay=0):
    a = f'x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" fill="{fill}"'
    a += f' font-weight="{weight}"' if weight != 400 else ""
    a += f' text-anchor="{anchor}"' if anchor else ""
    a += f' letter-spacing="{spacing}"' if spacing else ""
    a += ' font-style="italic"' if italic else ""
    a += f' class="{cls}" style="animation-delay:{delay}s"' if cls else ""
    return f"<text {a}>{escape(s)}</text>"


def mono(x, y, s, size, fill, weight=400, anchor=None, **k):
    return tx(x, y, s, size, fill, MONO, weight, anchor, "1.4", **k)


def line(x1, y1, x2, y2, c, w=1, dash=None, draw=None):
    a = f' stroke-dasharray="{dash}"' if dash else ""
    a += f' pathLength="1" class="draw" style="animation-delay:{draw}s"' if draw is not None else ""
    d = f"M{x1} {y1}H{x2}" if y1 == y2 else f"M{x1} {y1}V{y2}"
    return f'<path d="{d}" stroke="{c}" stroke-width="{w}"{a}/>'


def svg(w, h, title, desc, body, t, panel=True):
    bg = f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t["panel"]}" stroke="{t["rule"]}"/>'
    style = f"<style>{MOTION}</style>" if "class=" in body else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{escape(title)}"><title>{escape(title)}</title><desc>{escape(desc)}</desc>'
            f'{style}{bg if panel else ""}{body}</svg>\n')


def wrap(s, n):
    out, cur = [], ""
    for w in s.split():
        if cur and len(cur) + 1 + len(w) > n:
            out, cur = out + [cur], w
        else:
            cur = f"{cur} {w}".strip()
    return out + [cur]


GLYPHS = {
    "shield": '<path d="M12 2l8 3v6c0 5-3.4 9.3-8 11-4.6-1.7-8-6-8-11V5z" stroke-linejoin="round"/><path d="M8.5 12l2.5 2.5 4.5-5"/>',
    "spark": '<path d="M12 2v5M12 17v5M2 12h5M17 12h5M5 5l3.5 3.5M15.5 15.5L19 19M19 5l-3.5 3.5M8.5 15.5L5 19"/>',
    "code": '<path d="M8 7l-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>',

    "email": '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
    "resume": '<path d="M6 2h9l5 5v15H6z" stroke-linejoin="round"/><path d="M9 12h8M9 16h8M9 8h4"/>',
    "website": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/>',
}


def icon(icons, slug, x, y, size, fill, bg):
    g = f'<g transform="translate({x:.1f} {y:.1f}) scale({size / 24:.4f})"'
    if slug == "linkedin":  # Simple Icons no longer ships this mark
        return (f'{g}><rect width="24" height="24" rx="4" fill="{fill}"/><text x="12" y="18" font-family="{SANS}" '
                f'font-size="15" font-weight="700" fill="{bg}" text-anchor="middle">in</text></g>')
    if slug in GLYPHS:
        return f'{g} fill="none" stroke="{fill}" stroke-width="2">{GLYPHS[slug]}</g>'
    d = re.search(r'<path d="([^"]+)"', (icons / f"{slug}.svg").read_text()).group(1)
    return f'{g}><path d="{d}" fill="{fill}"/></g>'


# ---------- pieces ----------
def toggle(t, x, y, dark):
    """A light/dark switch like the website's. A README can't run scripts, so it only nudges itself;
    GitHub already shows each visitor the edition that matches their theme."""
    w, h, r = 50, 24, 9
    go = w - 2 * r - 6
    cx, move = (x + 3 + r, go) if dark else (x + w - 3 - r, -go)
    moon = f'<path transform="translate({x + 7} {y + 6}) scale(0.5)" d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z" fill="{t["faint"]}"/>'
    sun = (f'<g transform="translate({x + w - 19} {y + 6}) scale(0.5)" fill="none" stroke="{t["faint"]}" stroke-width="2.4" '
           f'stroke-linecap="round"><circle cx="12" cy="12" r="4.5"/><path d="M12 1.5v2.5M12 20v2.5M1.5 12H4M20 12h2.5'
           f'M4.6 4.6l1.8 1.8M17.6 17.6l1.8 1.8M4.6 19.4l1.8-1.8M17.6 6.4l1.8-1.8"/></g>')
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}" fill="{t["chip"]}" stroke="{t["rule2"]}"/>{moon}{sun}'
            f'<circle class="knob" style="--go:{move}px" cx="{cx}" cy="{y + h / 2}" r="{r}" fill="{t["coral"]}"/>')


def masthead(t, dark):
    W, H, L, R = 1000, 400, 34, 966
    b = [line(L, 26, R, 26, t["ink"], 2.4, draw=0), line(L, 31, R, 31, t["ink"], 0.8, draw=0.12),
         mono(L, 54, "@HRUSHI-M", 12.5, t["faint"], cls="up", delay=0.5),
         tx(W / 2, 54, "THE BUILD LOG", 13, t["ink"], MONO, 700, "middle", "3", cls="up", delay=0.5),
         mono(R - 62, 54, "DARK EDITION" if dark else "LIGHT EDITION", 12.5, t["faint"], anchor="end", cls="up", delay=0.5),
         toggle(t, R - 50, 37, dark), line(L, 70, R, 70, t["rule2"], 1, draw=0.25),
         # left column
         f'<g class="up" style="animation-delay:.3s"><rect x="{L}" y="104" width="9" height="9" fill="{t["coral"]}"/>'
         + mono(L + 18, 113, KICKER, 13, t["coral"], 700) + "</g>",
         f'<g class="up" style="animation-delay:.45s"><text x="{L - 3}" y="194" font-family="{SERIF}" font-size="74" '
         f'font-weight="700" fill="{t["ink"]}" letter-spacing="-1">{escape(NAME)}<tspan class="blink" fill="{t["coral"]}">.</tspan></text></g>',
         f'<g class="up" style="animation-delay:.65s">'
         + "".join(tx(L, 240 + i * 32, d, 24, t["muted"], SERIF, italic=True) for i, d in enumerate(DECK)) + "</g>",
         f'<g class="up" style="animation-delay:.85s"><circle class="ring" cx="{L + 6}" cy="331" r="5.5" fill="{t["coral"]}"/>'
         f'<circle cx="{L + 6}" cy="331" r="5.5" fill="{t["coral"]}"/>' + mono(L + 22, 336, STATUS, 14, t["ink"], 700) + "</g>"]
    # ledger
    lx = 690
    b.append(line(660, 96, 660, 352, t["rule"], 1, draw=0.4))
    for i, (k, v) in enumerate(LEDGER):
        y = 118 + i * 64
        b.append(f'<g class="up" style="animation-delay:{0.7 + i * 0.14:.2f}s">' + mono(lx, y, k, 11.5, t["faint"])
                 + tx(lx, y + 28, v, 20, t["ink"], SERIF, 700) + "</g>")
        if i < len(LEDGER) - 1:
            b.append(line(lx, y + 42, R, y + 42, t["rule"], 1, "2 3"))
    b += [line(L, 374, R, 374, t["ink"], 0.8, draw=0.3), line(L, 379, R, 379, t["ink"], 2.4, draw=0.42)]
    desc = f"{NAME}, {KICKER.title()}. {' '.join(DECK)} {STATUS.capitalize()}. " + "; ".join(f"{k.capitalize()}: {v}" for k, v in LEDGER)
    return svg(W, H, f"{NAME}: profile masthead", desc, "".join(b), t)


def section(t, title, note):
    W, H = 1000, 58
    b = [line(0, 6, W, 6, t["ink"], 2.4, draw=0), line(0, 11, W, 11, t["ink"], 0.8, draw=0.12),
         tx(0, 42, title, 21, t["ink"], SERIF, 700, spacing="0.8"), mono(W, 42, note, 12.5, t["faint"], anchor="end"),
         line(0, 55, W, 55, t["rule"], 1)]
    return svg(W, H, title.capitalize(), title.capitalize(), "".join(b), t, panel=False)


def focus(t, icons):
    W, H = 1000, 150
    cw, acc = W / len(FOCUS), ["coral", "blue", "green"]
    b = []
    for i, (label, ic, sub) in enumerate(FOCUS):
        x = i * cw + 10
        w = cw - 20
        b += [f'<g class="up" style="animation-delay:{0.15 + i * 0.15:.2f}s">'
              f'<rect x="{x}" y="16" width="{w:.0f}" height="{H - 32}" rx="14" fill="{t["panel"]}" stroke="{t[acc[i]]}" stroke-opacity=".7"/>'
              + icon(icons, ic, x + 26, 46, 30, t[acc[i]], t["panel"]) + mono(x + 72, 60, label, 13, t[acc[i]], 700)
              + tx(x + 72, 92, sub, 16, t["muted"]) + "</g>"]
    return svg(W, H, "Focus areas", "; ".join(f"{l.capitalize()}: {s}" for l, _, s in FOCUS), "".join(b), t, panel=False)


def plate(t, p):
    slug, acc, label, note, title, desc, stk, link = p
    W, H, m = 490, 290, 9  # m: empty margin around the card, so side-by-side cards get a gap
    c = t[acc]
    b = [f'<rect x="{m + 0.5}" y="{m + 0.5}" width="{W - 2 * m - 1}" height="{H - 2 * m - 1}" rx="10" fill="{t["panel"]}" stroke="{t["rule"]}"/>',
         f'<path class="draw" pathLength="1" d="M{m + 1} {m + 11}a10 10 0 0 1 10-10h{W - 2 * m - 22}a10 10 0 0 1 10 10" fill="none" stroke="{c}" stroke-width="3"/>',
         f'<g transform="translate({m - 2} {m - 2})">', mono(28, 44, label, 12.5, c, 700), mono(W - 28 - 2 * (m - 2), 44, note, 11.5, t["faint"], anchor="end"),
         tx(28, 94, title, 31, t["ink"], SERIF, 700)]
    b += [tx(28, 132 + i * 26, ln, 17, t["muted"]) for i, ln in enumerate(wrap(desc, 46)[:3])]
    b += [line(28, 228, W - 28 - 2 * (m - 2), 228, t["rule"], 1), mono(28, 260, stk, 12.5, t["faint"]),
          mono(W - 28 - 2 * (m - 2), 260, "READ →" if link else "SOON", 12.5, t["ink"], 700, "end"), "</g>"]
    return svg(W, H, f"{title}: {stk}", desc, "".join(b), t, panel=False)


def chip(t, icons, slug, label):
    W = H = 56
    b = (f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="12" fill="{t["chip"]}" stroke="{t["rule2"]}"/>'
         + icon(icons, slug, 16, 16, 24, t["ink"], t["chip"]))
    return svg(W, H, label, f"{label} link", b, t, panel=False)


def closing(t):
    W, H = 1000, 140
    b = [tx(34, 68, "Let’s build something useful.", 36, t["ink"], SERIF, 700),
         tx(34, 104, "Open to internships and part-time roles in web development, AI and security.", 18, t["muted"])]
    return svg(W, H, "Let’s build something useful", f"Open to internships and part-time roles. Email {EMAIL}.", "".join(b), t)


# ---------- README ----------
SECTIONS = [("focus", "FOCUS", "03 AREAS"), ("work", "SELECTED WORK", "04 PROJECTS")]


def pic(name, alt, width="100%", href=None):
    p = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/dark/{name}.svg">'
         f'<img src="assets/light/{name}.svg" alt="{escape(alt, {chr(34): "&quot;"})}" width="{width}"></picture>')
    return f'<a href="{href}">{p}</a>' if href else p


def readme():
    head = {k: pic(f"section-{k}", ti.capitalize()) for k, ti, _ in SECTIONS}
    out = [pic("masthead", f"{NAME}, {KICKER.title()}. {' '.join(DECK)} {STATUS.capitalize()}."), "",
           '<p align="center">\n' + "\n".join(f"  {pic(f'chip-{s}', lab, '52', href)}" for s, lab, href in CHIPS) + "\n</p>", "",
           head["focus"], pic("focus", "; ".join(f"{l.capitalize()}: {s}" for l, _, s in FOCUS)), "",
           head["work"],
           "<p>\n" + "\n".join(f"  {pic(f'plate-{p[0]}', f'{p[4]}: {p[5]}', '49%', p[7])}" for p in PLATES) + "\n</p>", "",
           pic("closing", "Let’s build something useful. Open to internships and part-time roles.", href=f"mailto:{EMAIL}"), "",
           "<!-- Built by tools/build_readme.py. Edit the facts at the top of that file, then rebuild. -->"]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--icons", type=Path, required=True, help="simple-icons/icons folder")
    icons = ap.parse_args().icons
    for name, t in THEMES.items():
        files = {"masthead": masthead(t, name == "dark"), "focus": focus(t, icons),
                  "closing": closing(t)}
        files.update({f"section-{k}": section(t, ti, no) for k, ti, no in SECTIONS})
        files.update({f"plate-{p[0]}": plate(t, p) for p in PLATES})
        files.update({f"chip-{s}": chip(t, icons, s, lab) for s, lab, _ in CHIPS})
        out = ROOT / "assets" / name
        out.mkdir(parents=True, exist_ok=True)
        for old in out.glob("*.svg"):
            old.unlink()
        for fn, s in files.items():
            (out / f"{fn}.svg").write_text(s)
    (ROOT / "README.md").write_text(readme())
    print("built README.md and", len(files), "images per edition")


if __name__ == "__main__":
    main()
