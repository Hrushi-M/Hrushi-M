#!/usr/bin/env python3
"""Build every image in the profile README, in a light and a dark edition.

    python3 tools/build_readme.py --icons PATH/TO/simple-icons/icons

Writes assets/light/*.svg and assets/dark/*.svg. The README picks one with prefers-color-scheme.
Facts live in the lists below: edit them, then rebuild. Needs only the Python 3 standard library.
Icons come from the Simple Icons package (npm: simple-icons, CC0); the LinkedIn mark is drawn here.
The portrait is assets/portrait.png, a halftone print of the profile photo.
"""
import argparse
import base64
import re
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

SERIF = "Georgia, 'Times New Roman', 'DejaVu Serif', serif"
SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Noto Sans', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'DejaVu Sans Mono', Menlo, Consolas, monospace"

THEMES = {
    "dark": dict(panel="#16171A", rule="#2E2F34", rule2="#45464C", ink="#EEE8DC", muted="#A19D93", faint="#76736C",
                 coral="#EC5B44", blue="#6FA8E2", green="#5CBD90", gold="#E6AD50", chip="#1E1F23"),
    "light": dict(panel="#FBF8F1", rule="#DED7C8", rule2="#C2BAA9", ink="#1B1A18", muted="#57534B", faint="#857F74",
                  coral="#C5402A", blue="#2D6BAA", green="#2B805A", gold="#9A6A1C", chip="#F3EEE3"),
}

NAME = "Hrushikesh M"
KICKER = "MYSURU, INDIA · BCA 2025–2028"
DECK = ["Student builder turning ideas into working", "prototypes with web tech and AI."]
STATUS = "OPEN TO INTERNSHIPS AND PART-TIME ROLES"
COLOPHON = "COLOPHON · PYTHON · JAVASCRIPT · CLAUDE CODE · LINUX"
LEDGER = [("AUTHOR", "Hrushikesh M"), ("STUDY", "BCA · NIE FGC Mysuru"), ("CGPA", "9.42"),
          ("PODIUMS", "National 2nd · State 3rd"), ("PROJECTS", "4 shipped"), ("FOCUS", "Web dev + agentic AI")]

GLANCE = [("ROLE FIT", "Web + AI", "Intern in web development", "or AI-assisted product work"),
          ("PROOF", "4 builds", "Shipped projects, one of them", "built in 90 minutes"),
          ("PODIUMS", "2", "2nd at a national contest,", "3rd at a state hackathon"),
          ("ACADEMICS", "9.42", "CGPA so far, with", "SGPA 9.17 and 9.67")]

# slug, accent, plate label, right note, title, description, footer stack
PLATES = [
    ("vision-guard", "coral", "PLATE I · ANDROID", "AI-ASSISTED", "Vision Guard",
     "Privacy-first Android app. On-device face detection warns when the phone is too close to your eyes, "
     "shields the screen from onlookers and tracks screen time.", "Android · on-device ML"),
    ("login-after-dark", "blue", "PLATE II · SECURITY", "SOC DASHBOARD", "Login After Dark",
     "Catches suspicious logins such as impossible travel and multi-device takeover. A phone app authorizes or "
     "blocks a device in one tap.", "Python · Flask · SQLite · PWA"),
    ("medicore", "green", "PLATE III · HEALTHCARE", "BUILT IN 90 MIN", "MediCore",
     "Hospital ERP with role-aware modules for patients, appointments, beds and the emergency queue, plus "
     "server-side validation.", "React · Vite · Tailwind · Express"),
    ("gayatri-ecc", "gold", "PLATE IV · NON-PROFIT", "LAUNCHING SOON", "Gayatri ECC Trust",
     "A website built pro bono for an NGO, so the trust can share its work and reach the people it helps.",
     "PHP · MySQL · HTML · CSS · JS"),
]

STACK = [
    ("LANGUAGES", [("python", "Python"), ("javascript", "JavaScript"), ("openjdk", "Java"), ("c", "C"),
                   ("cplusplus", "C++"), ("php", "PHP"), ("gnubash", "Bash")]),
    ("WEB + DATA", [("html5", "HTML"), ("css", "CSS"), ("react", "React"), ("nodedotjs", "Node.js"),
                    ("express", "Express"), ("flask", "Flask"), ("mysql", "MySQL"), ("sqlite", "SQLite")]),
    ("TOOLS + AI", [("claude", "Claude Code"), ("git", "Git"), ("github", "GitHub"), ("linux", "Linux"),
                    ("vite", "Vite"), ("tailwindcss", "Tailwind")]),
]
STACK_NOTE = "Coursework-level languages; I build fast by pairing fundamentals with AI-assisted development."

# kind, title, detail, right note (None = gap)
HONOURS = [
    ("podium", "2nd place", "GSSS national-level product development competition", "NATIONAL"),
    ("podium", "3rd place", "SBRR Mahajana state-level hackathon", "STATE"),
    None,
    ("done", "Diploma", "AI Powered Chatbot Development · IISDT, 6 months", "APR 2026"),
    ("done", "Certificate", "Python with Data Science and Machine Learning · IISDT", "APR 2026"),
    ("done", "Certificate", "Claude Code 101 · Anthropic Academy", "OCT 2026"),
    ("wip", "Certificate", "Building AI Agents and Agentic Workflows · IBM, Coursera", "IN PROGRESS"),
    ("wip", "Certificate", "IBM Full-Stack JavaScript Developer · IBM, Coursera", "IN PROGRESS"),
    ("wip", "Certificate", "Google Cybersecurity Professional Certificate · Coursera", "IN PROGRESS"),
]

CHIPS = [("linkedin", "LINKEDIN", True), ("email", "EMAIL", False), ("resume", "RESUME", False),
         ("website", "WEBSITE", False)]

SECTIONS = [("glance", "WHAT TEAMS CAN EVALUATE QUICKLY", "RECRUITER BRIEF"),
            ("work", "SELECTED WORK", "04 PLATES"),
            ("toolkit", "TECHNICAL TOOLKIT", "21 TOOLS"),
            ("honours", "HONOURS AND CERTIFICATES", "2 PODIUMS · 6 COURSES")]


# ---------- helpers ----------
def tx(x, y, s, size, fill, family=SANS, weight=400, anchor=None, spacing=None, italic=False):
    a = f'x="{x:.1f}" y="{y:.1f}" font-family="{family}" font-size="{size}" fill="{fill}"'
    if weight != 400:
        a += f' font-weight="{weight}"'
    if anchor:
        a += f' text-anchor="{anchor}"'
    if spacing:
        a += f' letter-spacing="{spacing}"'
    if italic:
        a += ' font-style="italic"'
    return f'<text {a}>{escape(s)}</text>'


def mono(x, y, s, size, fill, weight=400, anchor=None):
    return tx(x, y, s, size, fill, MONO, weight, anchor, spacing="1.2")


def line(x1, y1, x2, y2, c, w=1, dash=None, cls=None, delay=0):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    if cls:
        d += f' pathLength="1" class="{cls}" style="animation-delay:{delay}s"'
    return f'<path d="M{x1} {y1}H{x2}" stroke="{c}" stroke-width="{w}"{d}/>' if y1 == y2 else \
        f'<path d="M{x1} {y1}V{y2}" stroke="{c}" stroke-width="{w}"{d}/>'


# Motion. Every animation only delays or plays once with fill-mode backwards, so a viewer without
# animation support, or with reduced motion on, sees the finished picture.
MOTION = (
    ".draw{stroke-dasharray:1;animation:draw 1.1s cubic-bezier(.6,0,.2,1) backwards}"
    "@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}"
    ".up{animation:up .8s cubic-bezier(.2,.7,.2,1) backwards}"
    "@keyframes up{from{opacity:0;transform:translateY(12px)}}"
    ".fade{animation:fade 1s ease-out backwards}@keyframes fade{from{opacity:0}}"
    ".print{opacity:0;transform-box:fill-box;transform-origin:50% 100%;animation:print 1.6s cubic-bezier(.5,0,.2,1) .6s backwards}"
    "@keyframes print{from{opacity:1;transform:scaleY(1)}to{opacity:1;transform:scaleY(0)}}"
    ".blink{animation:blink 1s steps(1) 2s 3}@keyframes blink{50%{opacity:0}}"
    ".ring{transform-box:fill-box;transform-origin:center;animation:ring 2.4s ease-out 1.6s infinite backwards}"
    "@keyframes ring{from{transform:scale(1);opacity:.55}to{transform:scale(3.2);opacity:0}}"
    ".knob{animation:knob 7s cubic-bezier(.6,0,.2,1) 2.4s infinite}"
    "@keyframes knob{0%,62%,100%{transform:translateX(0)}70%,88%{transform:translateX(var(--go))}}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)


def svg(w, h, title, desc, body, t, panel=True):
    bg = (f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="10" fill="{t["panel"]}" stroke="{t["rule"]}"/>'
          if panel else "")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="{escape(title)}"><title>{escape(title)}</title><desc>{escape(desc)}</desc>'
            f'{"<style>" + MOTION + "</style>" if "class=" in body else ""}{bg}{body}</svg>\n')


def wrap(s, n):
    out, cur = [], ""
    for w in s.split():
        if cur and len(cur) + 1 + len(w) > n:
            out.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    return out + [cur]


def icon(icons, slug, x, y, size, fill, bg):
    k = size / 24
    if slug == "linkedin":
        return (f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.4f})"><rect width="24" height="24" rx="4" fill="{fill}"/>'
                f'<text x="12" y="18" font-family="{SANS}" font-size="15" font-weight="700" fill="{bg}" text-anchor="middle">in</text></g>')
    if slug in ("email", "resume", "website"):
        paths = {"email": '<rect x="2" y="5" width="20" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="2"/>'
                          '<path d="M3 7l9 6 9-6" fill="none" stroke="currentColor" stroke-width="2"/>',
                 "resume": '<path d="M6 2h9l5 5v15H6z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>'
                           '<path d="M9 12h8M9 16h8M9 8h4" stroke="currentColor" stroke-width="2"/>',
                 "website": '<circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/>'
                            '<path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18" fill="none" stroke="currentColor" stroke-width="2"/>'}
        return f'<g transform="translate({x:.1f} {y:.1f}) scale({k:.4f})" color="{fill}">{paths[slug]}</g>'
    d = re.search(r'<path d="([^"]+)"', (icons / f"{slug}.svg").read_text()).group(1)
    return f'<path transform="translate({x:.1f} {y:.1f}) scale({k:.4f})" d="{d}" fill="{fill}"/>'


# ---------- pieces ----------
def toggle(t, x, y, dark):
    """A small light/dark switch like the one on the website. GitHub runs no scripts in a README, so it
    cannot be clicked; it nudges itself now and then, and the README follows the visitor's GitHub theme."""
    w, h, r = 46, 22, 8
    go = w - 2 * r - 6
    start, end = (x + 3 + r, go) if dark else (x + w - 3 - r, -go)
    moon = (f'<path transform="translate({x + 7} {y + 5}) scale(0.5)" d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z" '
            f'fill="{t["faint"]}"/>')
    sun = (f'<g transform="translate({x + w - 19} {y + 5}) scale(0.5)" fill="none" stroke="{t["faint"]}" stroke-width="2.4" '
           f'stroke-linecap="round"><circle cx="12" cy="12" r="4.5"/><path d="M12 1.5v2.5M12 20v2.5M1.5 12H4M20 12h2.5'
           f'M4.6 4.6l1.8 1.8M17.6 17.6l1.8 1.8M4.6 19.4l1.8-1.8M17.6 6.4l1.8-1.8"/></g>')
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h / 2}" fill="{t["chip"]}" stroke="{t["rule2"]}"/>'
            + moon + sun +
            f'<circle class="knob" style="--go:{end}px" cx="{start}" cy="{y + h / 2}" r="{r}" fill="{t["coral"]}"/>')


def masthead(t, portrait_b64, dark):
    W, H, L, R = 1000, 384, 30, 970
    ed = "DARK EDITION" if dark else "LIGHT EDITION"
    b = [line(L, 24, R, 24, t["ink"], 2.2, cls="draw"), line(L, 29, R, 29, t["ink"], 0.8, cls="draw", delay=0.12),
         f'<g class="fade" style="animation-delay:.5s">',
         mono(L, 49, "VOL. I · @HRUSHI-M", 10.5, t["faint"]),
         tx(W / 2, 49, "THE BUILD LOG", 11, t["ink"], MONO, 700, "middle", "2.4"),
         mono(R - 58, 49, ed, 10.5, t["faint"], anchor="end"), "</g>",
         toggle(t, R - 46, 33, dark),
         line(L, 60, R, 60, t["rule2"], 1, cls="draw", delay=0.25)]
    # left column
    b.append(f'<g class="up" style="animation-delay:.3s"><rect x="{L}" y="89" width="8" height="8" fill="{t["coral"]}"/>'
             + mono(L + 16, 97, KICKER, 11, t["coral"], 700) + "</g>")
    b.append(f'<g class="up" style="animation-delay:.45s"><text x="{L - 3}" y="172" font-family="{SERIF}" font-size="66" '
             f'font-weight="700" fill="{t["ink"]}" letter-spacing="-1">{escape(NAME)}<tspan class="blink" '
             f'fill="{t["coral"]}">.</tspan></text></g>')
    b.append(f'<g class="up" style="animation-delay:.65s">'
             + "".join(tx(L, 212 + i * 27, d, 20, t["muted"], SERIF, italic=True) for i, d in enumerate(DECK)) + "</g>")
    b.append(f'<g class="up" style="animation-delay:.85s">'
             f'<circle class="ring" cx="{L + 5}" cy="284" r="4.5" fill="{t["coral"]}"/>'
             f'<circle cx="{L + 5}" cy="284" r="4.5" fill="{t["coral"]}"/>' + mono(L + 18, 288, STATUS, 11.5, t["ink"], 700)
             + "</g>")
    b.append(line(L, 318, 560, 318, t["rule"], 1, cls="draw", delay=0.9))
    b.append(f'<g class="fade" style="animation-delay:1.1s">' + mono(L, 342, COLOPHON, 10, t["faint"]) + "</g>")
    # figure: the photo "prints" in from the top
    fx, fy, fw, fh = 586, 82, 126, 141
    b.append(f'<rect x="{fx - 5}" y="{fy - 5}" width="{fw + 10}" height="{fh + 10}" fill="none" stroke="{t["rule2"]}"/>')
    b.append(f'<image x="{fx}" y="{fy}" width="{fw}" height="{fh}" preserveAspectRatio="xMidYMid slice" '
             f'href="data:image/png;base64,{portrait_b64}"/>')
    b.append(f'<rect class="print" x="{fx}" y="{fy}" width="{fw}" height="{fh}" fill="{t["panel"]}"/>')
    b.append(f'<g class="fade" style="animation-delay:1.6s">'
             + mono(fx + fw / 2, fy + fh + 22, "FIG. 1 · THE AUTHOR", 9, t["faint"], anchor="middle") + "</g>")
    # ledger: rows arrive one by one
    lx = 740
    b.append(line(724, 78, 724, 352, t["rule"], 1, cls="draw", delay=0.4))
    for i, (k, v) in enumerate(LEDGER):
        y = 104 + i * 42
        b.append(f'<g class="up" style="animation-delay:{0.7 + i * 0.12:.2f}s">' + mono(lx, y, k, 9.5, t["faint"])
                 + tx(R, y, v, 14, t["ink"], SERIF, 700, "end") + "</g>")
        if i < len(LEDGER) - 1:
            b.append(line(lx, y + 18, R, y + 18, t["rule"], 1, "2 3"))
    b += [line(L, 362, R, 362, t["ink"], 0.8, cls="draw", delay=0.3),
          line(L, 367, R, 367, t["ink"], 2.2, cls="draw", delay=0.42)]
    desc = (f"{NAME}. BCA student in Mysuru, India. {' '.join(DECK)} {STATUS.capitalize()}. "
            + "; ".join(f"{k.capitalize()}: {v}" for k, v in LEDGER) + ".")
    return svg(W, H, f"{NAME}: profile masthead", desc, "".join(b), t)


def section(t, title, note):
    W, H = 1000, 50
    b = [line(0, 6, W, 6, t["ink"], 2.2, cls="draw"), line(0, 10, W, 10, t["ink"], 0.8, cls="draw", delay=0.12),
         tx(0, 36, title, 17, t["ink"], SERIF, 700, spacing="0.6"),
         mono(W, 36, note, 10.5, t["faint"], anchor="end"), line(0, 47, W, 47, t["rule"], 1)]
    return svg(W, H, title.capitalize(), title.capitalize(), "".join(b), t, panel=False)


def glance(t):
    W, H = 1000, 176
    cw = W / len(GLANCE)
    accents = ["coral", "blue", "green", "gold"]
    b = []
    for i, (k, big, d1, d2) in enumerate(GLANCE):
        x = i * cw + 28
        if i:
            b.append(line(i * cw, 24, i * cw, H - 24, t["rule"], 1))
        b.append(f'<rect x="{x}" y="31" width="7" height="7" fill="{t[accents[i]]}"/>')
        b.append(mono(x + 14, 38, k, 10.5, t[accents[i]], 700))
        b.append(f'<g class="up" style="animation-delay:{0.2 + i * 0.15:.2f}s">' + tx(x, 94, big, 38, t["ink"], SERIF, 700) + "</g>")
        b.append(tx(x, 126, d1, 13.5, t["muted"]))
        b.append(tx(x, 146, d2, 13.5, t["muted"]))
    desc = "; ".join(f"{k.capitalize()}: {big}, {d1} {d2}" for k, big, d1, d2 in GLANCE)
    return svg(W, H, "What teams can evaluate quickly", desc, "".join(b), t)


def plate(t, p):
    slug, acc, label, note, title, desc, stk = p
    W, H = 490, 262
    c = t[acc]
    b = [f'<path class="draw" pathLength="1" d="M1 11a10 10 0 0 1 10-10h468a10 10 0 0 1 10 10" fill="none" stroke="{c}" stroke-width="3"/>',
         mono(26, 40, label, 10.5, c, 700), mono(W - 26, 40, note, 9.5, t["faint"], anchor="end"),
         tx(26, 84, title, 26, t["ink"], SERIF, 700)]
    for i, l in enumerate(wrap(desc, 58)[:3]):
        b.append(tx(26, 118 + i * 22, l, 14, t["muted"]))
    b.append(line(26, 204, W - 26, 204, t["rule"], 1))
    b.append(mono(26, 232, stk, 10.5, t["faint"]))
    b.append(mono(W - 26, 232, "SOON" if slug == "gayatri-ecc" else "READ →", 10.5, t["ink"], 700, "end"))
    return svg(W, H, f"{title}: {stk}", desc, "".join(b), t)


def toolkit(t, icons):
    W, x0 = 1000, 28
    b, y = [], 30
    for gi, (label, items) in enumerate(STACK):
        b.append(mono(x0, y + 46, label, 10.5, t["faint"], 700))
        for i, (slug, name) in enumerate(items):
            x = 170 + i * 100
            b.append(icon(icons, slug, x + 36, y + 14, 28, t["ink"], t["panel"]))
            b.append(tx(x + 50, y + 70, name, 12, t["muted"], anchor="middle"))
        y += 96
        if gi < len(STACK) - 1:
            b.append(line(x0, y, W - x0, y, t["rule"], 1, "2 3"))
    b.append(tx(x0, y + 30, STACK_NOTE, 13.5, t["muted"], SERIF, italic=True))
    H = int(y + 54)
    names = ", ".join(n for _, it in STACK for _, n in it)
    return svg(W, H, "Technical toolkit", f"{names}. {STACK_NOTE}", "".join(b), t)


def honours(t):
    W, x0 = 1000, 28
    colour = dict(podium=t["coral"], done=t["green"], wip=t["gold"])
    b, y = [], 46
    for h in HONOURS:
        if h is None:
            b.append(line(x0, y - 12, W - x0, y - 12, t["rule2"], 1))
            y += 24
            continue
        kind, title, detail, note = h
        b.append(f'<rect x="{x0}" y="{y - 9}" width="7" height="7" fill="{colour[kind]}"/>')
        b.append(tx(x0 + 20, y, title, 16, t["ink"], SERIF, 700))
        b.append(tx(150, y, detail, 14, t["muted"] if kind == "wip" else t["ink"]))
        b.append(mono(W - x0, y, note, 10, colour[kind] if kind != "done" else t["faint"], 700, "end"))
        y += 38
    H = int(y - 4)
    desc = "; ".join(f"{h[1]}: {h[2]} ({h[3].lower()})" for h in HONOURS if h)
    return svg(W, H, "Honours and certificates", desc, "".join(b), t)


def chip(t, icons, slug, label, primary):
    W, H = 160, 42
    fill, ink = (t["coral"], "#FFFFFF") if primary else (t["chip"], t["ink"])
    b = (f'<rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="8" fill="{fill}" stroke="{t["coral"] if primary else t["rule2"]}"/>'
         + icon(icons, slug, 18, 12, 18, ink, fill) + mono(48, 26, label, 11.5, ink, 700))
    return svg(W, H, label.capitalize(), f"{label.capitalize()} link", b, t, panel=False)


def closing(t):
    W, H = 1000, 150
    b = [tx(28, 62, "Let’s talk about the next build", 30, t["ink"], SERIF, 700),
         tx(28, 94, "Open to internships, part-time roles and useful products that need building.", 15, t["muted"]),
         line(28, 116, W - 28, 116, t["rule"], 1),
         mono(28, 136, "HRUSHI16MYSORE@GMAIL.COM · LINKEDIN.COM/IN/HRUSHIKESH-M-B063A23B7", 9.5, t["faint"]),
         mono(W - 28, 136, "— END OF EDITION —", 9.5, t["faint"], anchor="end")]
    return svg(W, H, "Let’s talk about the next build", "Open to internships, part-time roles and useful products. "
               "Email hrushi16mysore@gmail.com.", "".join(b), t)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--icons", type=Path, required=True, help="simple-icons/icons folder")
    a = ap.parse_args()
    portrait = base64.b64encode((ASSETS / "portrait.png").read_bytes()).decode()
    for name, t in THEMES.items():
        out = ASSETS / name
        out.mkdir(parents=True, exist_ok=True)
        files = {"masthead.svg": masthead(t, portrait, name == "dark"), "glance.svg": glance(t), "toolkit.svg": toolkit(t, a.icons),
                 "honours.svg": honours(t), "closing.svg": closing(t)}
        files.update({f"section-{k}.svg": section(t, ti, no) for k, ti, no in SECTIONS})
        files.update({f"plate-{p[0]}.svg": plate(t, p) for p in PLATES})
        files.update({f"chip-{s}.svg": chip(t, a.icons, s, lab, pr) for s, lab, pr in CHIPS})
        for fn, s in files.items():
            (out / fn).write_text(s)
        print(f"wrote {len(files)} files to {out}")


if __name__ == "__main__":
    main()
