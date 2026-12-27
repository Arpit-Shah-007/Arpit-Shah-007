"""Draws the README images (assets/*.svg) in the light theme of codewithappy.vercel.app.

Text is converted to outlines because GitHub does not load web fonts inside images.
Setup:  pip install fonttools uharfbuzz
Run:    python scripts/build_assets.py <fonts-dir>
fonts-dir holds the Google Fonts variable files bricolage.ttf, geist.ttf and mono.ttf
(Bricolage Grotesque, Geist, JetBrains Mono). Logos in icons.json come from Simple Icons (CC0).
"""
import io
import json
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

FONTS = Path(sys.argv[1])
OUT = Path(__file__).resolve().parent.parent / "assets"
ICONS = json.loads(Path(__file__).with_name("icons.json").read_text(encoding="utf-8"))

# The site's light theme
PAPER, INK, BODY, SOFT = "#f5f2eb", "#16171b", "#45464e", "#5f5f68"
SEAL, TEAL, SHEET, RULE = "#c2410c", "#0b7a65", "#fffdf8", "#e2ddd2"

TYPED = ["agentic workflows with humans in the loop", "RAG and document intelligence",
         "LLM products, owned end to end", "full-stack web platforms"]

INTRO = ("I'm an AI and full-stack engineer with 5+ years of shipping LLM systems, and the web products around "
         "them, into production across legal, pharmaceutical, retail, and hospitality.")
FACTS = [("Now", "AI & Full-Stack Engineer at Yum and Chill Restaurant Group, owning the AI function end to end"),
         ("Before", "Applied AI at Willkie Farr & Gallagher, data and machine learning at KMK Pharma Consulting"),
         ("Shipped", "6+ products in production, used by 2,000+ people"),
         ("Studied", "M.S. in Computer Science, Stevens Institute of Technology")]

# (group, [(label, logo or None)]); the first group is the featured tile
ARSENAL = [
    ("LLM & agentic", [("LangChain", "langchain"), ("LangGraph", "langchain"), ("OpenAI API", "openai"),
                       ("AWS Bedrock", "amazonaws"), ("Hugging Face", "huggingface"), ("LlamaIndex", None),
                       ("CrewAI", None), ("Groq SDK", None), ("multi-agent orchestration", None),
                       ("tool calling", None), ("structured output", None), ("guardrails", None)]),
    ("RAG & machine learning", [("scikit-learn", "scikitlearn"), ("pandas", "pandas"), ("NumPy", "numpy"),
                                ("Pinecone", None), ("pgvector", "postgresql"), ("FAISS", None), ("Chroma", None),
                                ("hybrid search", None), ("NLP", None)]),
    ("Languages", [("TypeScript", "typescript"), ("JavaScript", "javascript"), ("Python", "python"), ("C#", "csharp"),
                   ("SQL", None), ("PHP", "php"), ("HTML", "html5"), ("CSS", "css3"), ("Solidity", "solidity")]),
    ("Frameworks", [("React", "react"), ("Next.js", "nextdotjs"), ("Node.js", "nodedotjs"), ("Express", "express"),
                    ("Angular", "angular"), ("ASP.NET", "dotnet"), ("FastAPI", "fastapi"), ("GraphQL", "graphql"),
                    ("Tailwind CSS", "tailwindcss"), ("Hono", "hono"), ("Vite", "vite")]),
    ("Data", [("PostgreSQL", "postgresql"), ("SQL Server", "microsoftsqlserver"), ("MongoDB", "mongodb"), ("MySQL", "mysql"),
              ("Redis", "redis"), ("Supabase", "supabase"), ("Firebase", "firebase"), ("Power BI", "powerbi")]),
    ("Cloud & DevOps", [("AWS", "amazonaws"), ("Azure", "microsoftazure"), ("Docker", "docker"),
                        ("Cloudflare Workers", "cloudflare"), ("Git", "git"), ("TeamCity", "teamcity"), ("CI/CD", None)]),
]

PROJECTS = [
    ("PayHive", "Agentic payments platform",
     "AI agents earn on-chain micropayments for completed work and get a virtual card whose credit limit tracks their provable earnings in real time.",
     ["Solidity", "x402", "Monad", "TypeScript", "Node.js"]),
    ("LeaseIQ", "Enterprise lease intelligence",
     "Automates CAM audits across 38 locations: extracts rent schedules and charges from lease PDFs and flags reconciliation discrepancies.",
     ["Next.js", "Supabase", "pgvector", "Groq SDK"]),
    ("Interview Buddy", "LLM interview preparation",
     "Generates role-specific questions from a job description, then scores answers for depth and relevance to name concrete knowledge gaps.",
     ["LangChain", "OpenAI API", "React.js", "Node.js"]),
    ("MINT", "Enterprise BI platform",
     "Replaced a law firm's legacy static system with a dynamic contacts relationship database, plus a portal for roles and permissions.",
     ["Angular", "C#", ".NET", "SSMS", "TeamCity"]),
    ("PROJEX", "AI/ML project collaboration",
     "Platform for 500+ students with an ML recommendation engine that surfaces relevant projects and collaborators.",
     ["React", "Express.js", "Pinecone", "scikit-learn"]),
    ("Mega Celebrations", "Event rental platform",
     "Interactive catalog with wishlist-based quote requests, plus admin quote review and fulfillment, on Cloudflare's edge stack.",
     ["React", "Hono", "Workers", "D1", "R2"]),
]

STACK = ["LangGraph", "LangChain", "LlamaIndex", "CrewAI", "AWS Bedrock", "OpenAI", "Groq", "Hugging Face",
         "scikit-learn", "Python", "FastAPI", "TypeScript", "Next.js", "React", "Angular", "Node.js", "Express",
         "C# / .NET", "GraphQL", "Tailwind CSS", "PostgreSQL", "MongoDB", "Supabase", "Redis", "Pinecone",
         "pgvector", "AWS", "Azure", "Cloudflare Workers", "Docker"]


class Face:
    def __init__(self, key, file, **axes):
        self.key = key
        self.tt = instancer.instantiateVariableFont(TTFont(FONTS / file), axes)
        buf = io.BytesIO()
        self.tt.save(buf)
        self.hb = hb.Font(hb.Face(buf.getvalue()))
        self.glyphs, self.order = self.tt.getGlyphSet(), self.tt.getGlyphOrder()

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)
        ids = [i.codepoint for i in buf.glyph_infos]
        assert 0 not in ids, f"missing glyph in {text!r}"
        return [(self.order[g], p.x_advance, p.x_offset) for g, p in zip(ids, buf.glyph_positions)]

    def width(self, text, size, track=0):
        return sum(a + track * 1000 for _, a, _ in self.shape(text)) * size / 1000

    def outline(self, glyph):
        pen = SVGPathPen(self.glyphs, ntos=lambda v: str(round(v)))
        self.glyphs[glyph].draw(pen)
        return pen.getCommands()


DISPLAY = Face("d", "bricolage.ttf", wght=800, opsz=96, wdth=100)
HEAD = Face("h", "bricolage.ttf", wght=700, opsz=28, wdth=100)
SANS = Face("s", "geist.ttf", wght=400)
SEMI = Face("b", "geist.ttf", wght=600)
MONO = Face("m", "mono.ttf", wght=500)


class Svg:
    def __init__(self, w, h, label):
        self.w, self.h, self.label = w, h, label
        self.body, self.defs, self.css, self.used = [], [], [], {}

    def add(self, *parts):
        self.body.extend(parts)

    def text(self, face, size, x, y, text, fill, track=0, anchor="start"):
        width = face.width(text, size, track)
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        pos, uses = 0, []
        for glyph, adv, off in face.shape(text):
            if glyph not in ("space", "nbspace"):
                gid = self.used.setdefault((face.key, glyph), (f"{face.key}{len(self.used)}", face.outline(glyph)))[0]
                uses.append(f'<use href="#{gid}" x="{round(pos + off)}"/>')
            pos += adv + track * 1000
        k = size / 1000
        self.add(f'<g fill="{fill}" transform="translate({x:.2f} {y:.2f}) scale({k:g} {-k:g})">{"".join(uses)}</g>')
        return x + width

    def para(self, face, size, x, y, text, fill, width, lead):
        line = ""
        for word in text.split():
            trial = f"{line} {word}".strip()
            if line and face.width(trial, size) > width:
                self.text(face, size, x, y, line, fill)
                y, line = y + lead, word
            else:
                line = trial
        self.text(face, size, x, y, line, fill)
        return y

    def icon(self, slug, x, y, size):
        self.add(f'<path fill="{ICONS[slug]["hex"]}" transform="translate({x:.1f} {y:.1f}) scale({size / 24:.4f})" d="{ICONS[slug]["d"]}"/>')

    def page(self, width, x=0, y=0, first=False, last=False):
        """Paints this image's part of the page background: warm paper, blueprint grid, and ember and teal
        light alternating down the page. x and y say where the image sits on the page, so that the images
        join up into one continuous sheet. Only the first and last ones round their corners."""
        w, h, far = self.w, self.h, 100
        top, bottom = (0 if first else -far), (h if last else h + far)
        glows = []
        for n in range((y + h) // 620 + 2):
            color, cx, alpha = (SEAL, .88, .24 if n == 0 else .17) if n % 2 == 0 else (TEAL, .06, .13)
            self.defs.append(
                f'<radialGradient id="g{n}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" '
                f'gradientTransform="translate({width * cx - x:.1f} {n * 620 - y}) scale({width * .72:.0f} 560)">'
                f'<stop stop-color="{color}" stop-opacity="{alpha}"/><stop offset=".5" stop-color="{color}" stop-opacity="{alpha * .36:.3f}"/>'
                f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')
            glows.append(f"url(#g{n})")
        shape = f'y="{top}" width="{width}" height="{bottom - top}" rx="16"'
        self.defs.append(
            f'<clipPath id="sheet"><rect x="{-x}" {shape}/></clipPath>'
            f'<pattern id="grid" width="48" height="48" patternUnits="userSpaceOnUse" patternTransform="translate({-x} {-y})">'
            f'<path d="M48 0H0V48" fill="none" stroke="{INK}" stroke-opacity=".055"/></pattern>')
        fills = "".join(f'<rect width="{w}" height="{h}" fill="{f}"/>' for f in (PAPER, "url(#grid)", *glows))
        edge = f'<rect x="{.5 - x}" y="{top + .5}" width="{width - 1}" height="{bottom - top - 1}" rx="15.5" fill="none" stroke="{RULE}"/>'
        self.body.insert(0, f'<g clip-path="url(#sheet)">{fills}</g>{edge}')

    def heading(self, x, y, w, number, label, title, size):
        """The site's section heading: number, fading rule, label, then the big title. Returns the next y."""
        if not any('id="rule"' in d for d in self.defs):
            self.defs.append(f'<linearGradient id="rule"><stop stop-color="{SEAL}"/><stop offset="1" stop-color="{INK}" stop-opacity=".15"/></linearGradient>')
        a = self.text(MONO, 11.5, x, y, number, SEAL, .1)
        tag = MONO.width(label, 11.5, .15)
        self.text(MONO, 11.5, x + w - tag, y, label, SOFT, .15)
        self.add(f'<rect x="{a + 10:.1f}" y="{y - 4.5}" width="{x + w - tag - 14 - a - 10:.1f}" height="1" fill="url(#rule)"/>')
        self.text(DISPLAY, size, x, y + 24 + size * .72, title, INK, -.03)
        return round(y + 24 + size * .72 + 26)

    def tile(self, x, y, w, h, featured=False):
        self.add(f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="14" fill="{SHEET}" stroke="{RULE}"/>')
        if featured:
            self.defs.append(f'<radialGradient id="warm" cx="0" cy="0" r="1"><stop stop-color="{SEAL}" stop-opacity=".16"/>'
                             f'<stop offset=".7" stop-color="{SEAL}" stop-opacity="0"/></radialGradient>')
            self.add(f'<rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="14" fill="url(#warm)" stroke="{SEAL}" stroke-opacity=".4"/>')

    def chip(self, x, y, label, logo=None, size=12, h=26, warm=False):
        """Returns the chip's width; draws nothing when y is None (measuring only)."""
        pad, art = 9, (h - 12 if logo else 0)
        width = SANS.width(label, size) + 2 * pad + (art + 6 if logo else 0)
        if y is not None:
            tint = SEAL if warm else INK
            self.add(f'<rect x="{x:.1f}" y="{y}" width="{width:.1f}" height="{h}" rx="6" fill="{tint}" fill-opacity="{.06 if warm else .035}" '
                     f'stroke="{tint}" stroke-opacity="{.26 if warm else .13}"/>')
            if logo:
                self.icon(logo, x + pad, y + 6, art)
            self.text(SANS, size, x + pad + (art + 6 if logo else 0), y + h / 2 + size * .35, label, INK)
        return width

    def render(self):
        glyphs = "".join(f'<path id="{i}" d="{d}"/>' for i, d in self.used.values())
        css = "".join(self.css) + "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" '
                f'height="{self.h}" preserveAspectRatio="none" role="img" aria-label="{self.label}"><title>{self.label}</title>'
                f'<style>{css}</style><defs>{glyphs}{"".join(self.defs)}</defs>{"".join(self.body)}</svg>')

    def save(self, name):
        path = OUT / name
        path.write_text(self.render(), encoding="utf-8")
        print(f"{name:26}{path.stat().st_size / 1024:7.0f} KB")


def rings(s, cx, cy, r, end):
    """The site's counter-rotating rings, faded out above the tagline (y = end)."""
    k = r / 200
    s.defs.append(f'<linearGradient id="dim" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="{end - 90}" y2="{end}">'
                  '<stop stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
                  f'<mask id="top" maskUnits="userSpaceOnUse" x="0" y="0" width="{s.w}" height="{s.h}">'
                  f'<rect width="{s.w}" height="{s.h}" fill="url(#dim)"/></mask>')
    s.css.append(".cw,.ccw{animation:spin 90s linear infinite}.ccw{animation:spin 140s linear infinite reverse}"
                 "@keyframes spin{to{transform:rotate(360deg)}}")
    s.add(f'<g mask="url(#top)"><g transform="translate({cx} {cy}) scale({k:g})" fill="none"><g class="cw">'
          f'<circle r="192" stroke="{INK}" stroke-opacity=".12"/>'
          f'<circle r="178" stroke="{SEAL}" stroke-opacity=".5" stroke-width="1.4" stroke-dasharray="1.5 9"/>'
          f'<path d="M0-192v18M0 174v18M-192 0h18M174 0h18" stroke="{SEAL}" stroke-width="2"/></g>'
          f'<g class="ccw"><circle r="160" stroke="{TEAL}" stroke-opacity=".4" stroke-dasharray="90 40 12 40"/></g></g></g>')


NAME_FILLS = {"ARPIT": ((.3, "#16171b"), (.75, "#3b2b24"), (1, "#7a3216")),
              "SHAH": ((0, "#e8743f"), (.55, SEAL), (1, "#9f3712"))}


def name_width(word, size):
    return sum(a - 35 for _, a, _ in DISPLAY.shape(word)) * size / 1000


def name(s, word, x, base, size, delay):
    """One word of the name in the site's gradient, with the passing band of light."""
    k, pos, d = size / 1000, 0, []
    for glyph, adv, _ in DISPLAY.shape(word):
        d.append(f'<path d="{DISPLAY.outline(glyph)}" transform="translate({x + pos * k:.2f} {base}) scale({k:g} {-k:g})"/>')
        pos += adv - 35
    w = pos * k
    if not any("sheen" in rule for rule in s.css):
        s.defs.append('<linearGradient id="sheen"><stop stop-color="#fff" stop-opacity="0"/>'
                      '<stop offset=".5" stop-color="#fff" stop-opacity=".8"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')
        s.css.append(".sheen{animation:sheen 7s cubic-bezier(.85,0,.15,1) infinite}"
                     f"@keyframes sheen{{0%{{transform:translateX(0)}}28%,100%{{transform:translateX({w + size * 1.8:.0f}px)}}}}")
    s.defs.append(f'<linearGradient id="n{word}" gradientUnits="userSpaceOnUse" x1="0" x2="0" y1="{base - size * .7:.1f}" y2="{base}">'
                  + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in NAME_FILLS[word])
                  + f'</linearGradient><clipPath id="c{word}">{"".join(d)}</clipPath>')
    box = f'y="{base - size:.0f}" height="{size * 1.2:.0f}"'
    s.add(f'<g clip-path="url(#c{word})"><rect x="{x - 5:.1f}" {box} width="{w + 10:.1f}" fill="url(#n{word})"/>'
          f'<rect class="sheen" style="animation-delay:{delay}s" x="{x - size:.0f}" {box} width="{size * .7:.0f}" fill="url(#sheen)"/></g>')


def typed(s, cx, y, size):
    """Mono line that types one specialty after another; without motion it shows the first."""
    slot, total, share = 5, 5 * len(TYPED), 100 / len(TYPED)
    s.css.append(f".say{{opacity:0;animation:say {total}s step-end infinite}}.say0{{opacity:1}}"
                 f"@keyframes say{{0%{{opacity:1}}{share - .05:.3f}%,100%{{opacity:0}}}}"
                 f".caret{{animation:blink 1s step-end infinite}}@keyframes blink{{50%{{opacity:0}}}}")
    for i, phrase in enumerate(TYPED):
        w, n = MONO.width(phrase, size), len(phrase)
        x = cx - (w + 18) / 2
        s.defs.append(f'<clipPath id="t{i}"><rect class="t{i}" x="{x + 18:.1f}" y="{y - size * 1.2:.1f}" width="{w:.1f}" height="{size * 1.7:.1f}"/></clipPath>')
        s.css.append(f".say{i}{{animation-delay:{i * slot - total}s}}"
                     f".t{i},.k{i}{{animation:t{i} {slot}s steps({n}) infinite}}"
                     f"@keyframes t{i}{{0%{{transform:translateX(-{w:.1f}px)}}{n * .9:.1f}%,100%{{transform:none}}}}")
        s.add(f'<g class="say say{i}">')
        s.text(MONO, size, x, y, ">", SEAL)
        s.add(f'<g clip-path="url(#t{i})">')
        s.text(MONO, size, x + 18, y, phrase, TEAL)
        s.add(f'</g><g class="k{i}"><rect class="caret" x="{x + 20 + w:.1f}" y="{y - size * .85:.1f}" width="{size * .5:.1f}" height="{size:.1f}" fill="{SEAL}"/></g></g>')


def whoami(s, cx, y):
    size = 12
    parts = [("New York, USA", INK), ("~/codewithappy", TEAL), ("$", SOFT), ("whoami", INK)]
    pill = MONO.width(parts[0][0], size) + 36
    x = cx - (pill + 12 + sum(MONO.width(t, size) for t, _ in parts[1:]) + 14) / 2
    s.add(f'<rect x="{x:.1f}" y="{y - 17}" width="{pill:.1f}" height="26" rx="13" fill="{INK}" fill-opacity=".05" stroke="{INK}" stroke-opacity=".16"/>'
          f'<circle cx="{x + 14:.1f}" cy="{y - 4}" r="3.5" fill="{TEAL}"/>')
    s.text(MONO, size, x + 25, y, *parts[0])
    x += pill + 12
    for text, fill in parts[1:]:
        x = s.text(MONO, size, x, y, text, fill) + 7


def hero(mobile):
    s = Svg(*((400, 424) if mobile else (840, 326)), "Arpit Shah. I build AI and full-stack systems that survive production.")
    cx = s.w / 2
    rings(s, cx, 185 if mobile else 160, 215 if mobile else 300, 318 if mobile else 234)
    whoami(s, cx, 50 if mobile else 54)
    if mobile:
        for i, word in enumerate(("ARPIT", "SHAH")):
            name(s, word, cx - name_width(word, 142) / 2, 180 + i * 119, 142, 1.5 + i * .2)
        y = 342
        for i, (text, fill) in enumerate((("I build AI and full-stack systems", INK), ("that survive production.", SEAL))):
            s.text(HEAD, 22, cx, y + i * 27, text, fill, -.02, "middle")
        typed(s, cx, 404, 12.5)
    else:
        size, gap = 148, 32
        x = cx - (name_width("ARPIT", size) + gap + name_width("SHAH", size)) / 2
        name(s, "ARPIT", x, 206, size, 1.5)
        name(s, "SHAH", x + name_width("ARPIT", size) + gap, 206, size, 1.9)
        a, b = "I build AI and full-stack systems that ", "survive production."
        x = cx - (HEAD.width(a, 27, -.02) + HEAD.width(b, 27, -.02)) / 2
        s.text(HEAD, 27, s.text(HEAD, 27, x, 262, a, INK, -.02), 262, b, SEAL, -.02)
        typed(s, cx, 302, 15)
    s.page(s.w, first=True)
    s.save("hero-mobile.svg" if mobile else "hero.svg")
    return s.h


def buttons(mobile, y):
    """One image per link, side by side; the README sets their widths to the same shares."""
    width, h = (400, 64) if mobile else (840, 76)
    size, bh = (12.5, 36) if mobile else (14.5, 42)
    x = 0
    for file, label, share, side, primary in (
            ("portfolio", "My portfolio  \u2192" if mobile else "Visit my portfolio  \u2192", .39, "end", True),
            ("linkedin", "LinkedIn", .22, "middle", False), ("email", "Email me", .39, "start", False)):
        w = round(width * share, 1)
        s = Svg(w, h, label)
        bw = 128 if mobile and side != "middle" else round(width * .22) - 10
        bx = {"end": w - bw - 5, "middle": (w - bw) / 2, "start": 5}[side]
        by = (h - bh) / 2
        look = f'fill="{SEAL}"' if primary else f'fill="{SHEET}" stroke="#cfc8ba"'
        s.add(f'<rect x="{bx:.1f}" y="{by}" width="{bw}" height="{bh}" rx="{bh / 2}" {look}/>')
        s.text(SEMI, size, bx + bw / 2, h / 2 + size * .35, label, SHEET if primary else INK, 0, "middle")
        s.page(width, round(x, 1), y)
        s.save(f"btn-{file}{'-mobile' if mobile else ''}.svg")
        x += w
    return h


def about(s, x, y, w, mobile):
    y = s.para(SANS, 16 if mobile else 18, x, y + 10, INTRO, INK, w, 25 if mobile else 28) + (38 if mobile else 42)
    for label, text in FACTS:
        s.text(MONO, 11.5, x, y, label.upper(), SEAL, .08)
        if mobile:
            y = s.para(SANS, 14.5, x, y + 21, text, BODY, w, 21) + 32
        else:
            y = s.para(SANS, 15, x + 96, y, text, BODY, w - 96, 22) + 31
    return y


def stack(s, y, mobile):
    """Full-width moving band, as under the site's hero."""
    w, h, size = s.w, 58, 19
    s.defs.append('<linearGradient id="ends"><stop stop-color="#000"/><stop offset=".1" stop-color="#fff"/>'
                  '<stop offset=".9" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
                  f'<mask id="edge" maskUnits="userSpaceOnUse" x="0" y="{y}" width="{w}" height="{h}"><rect y="{y}" width="{w}" height="{h}" fill="url(#ends)"/></mask>')
    s.add(f'<rect x="1" y="{y}" width="{w - 2}" height="{h}" fill="{SHEET}" fill-opacity=".55"/>'
          f'<path d="M1 {y + .5}H{w - 1}M1 {y + h - .5}H{w - 1}" stroke="{INK}" stroke-opacity=".12"/>'
          '<g mask="url(#edge)"><g class="track"><g id="row">')
    x = 0
    for item in STACK:
        x = s.text(HEAD, size, x + 16, y + 36, item.upper(), INK, -.01) + 16
        s.add(f'<path d="M{x + 5:.1f} {y + 23}q1 5 6 6q-5 1-6 6q-1-5-6-6q5-1 6-6" fill="{SEAL}"/>')
        x += 10
    s.add(f'</g><use href="#row" x="{x:.1f}"/></g></g>')
    s.css.append(f".track{{animation:track 80s linear infinite}}@keyframes track{{to{{transform:translateX(-{x:.1f}px)}}}}")
    return y + h


def projects(s, left, top, width, mobile):
    gap, cols, card_h = 14, (1 if mobile else 2), 190
    cw = (width - (cols - 1) * gap) / cols
    for i, (title, blurb, body, chips) in enumerate(PROJECTS):
        x, y = left + (i % cols) * (cw + gap), top + (i // cols) * (card_h + gap)
        s.tile(x, y, cw, card_h)
        s.add(f'<path d="M{x + 20} {y + 1.5}h44" stroke="{SEAL}" stroke-width="3"/>')
        s.text(HEAD, 23, x + 20, y + 40, title, INK, -.02)
        s.text(MONO, 11, x + cw - 20, y + 38, f"{i + 1:02}", SEAL, 0, "end")
        s.text(MONO, 11.5, x + 20, y + 61, blurb, TEAL)
        last = s.para(SANS, 13.5, x + 20, y + 87, body, BODY, cw - 38, 19.5)
        assert last <= y + 87 + 2 * 19.5, title
        cx = x + 20
        for chip in chips:
            cx += s.chip(cx, y + 152, chip, None, 11, 22) + 5
        assert cx <= x + cw - 10, title
    rows = len(PROJECTS) // cols
    return top + rows * card_h + (rows - 1) * gap


def arsenal(s, left, y, width, mobile):
    gap, line, head = 14, 33, 58

    def flow(items, w):
        rows, x = [[]], 0
        for item in items:
            cw = s.chip(0, None, *item)
            if rows[-1] and x + cw > w:
                rows.append([])
                x = 0
            rows[-1].append((x, item))
            x += cw + 6
        return rows

    # The featured group spans the page; the rest pair up, and an odd last one spans it too.
    lines = [[g] for g in ARSENAL] if mobile else [[ARSENAL[0]]] + [ARSENAL[i:i + 2] for i in range(1, len(ARSENAL), 2)]
    number = 0
    for group_line in lines:
        w = (width - gap * (len(group_line) - 1)) / len(group_line)
        flows = [flow(items, w - 40) for _, items in group_line]
        h = head + max(map(len, flows)) * line + 12
        for i, ((title, _), rows) in enumerate(zip(group_line, flows)):
            x, number = left + i * (w + gap), number + 1
            s.tile(x, y, w, h, number == 1)
            s.text(HEAD, 23 if number == 1 else 18, x + 20, y + 38, title.upper(), INK, -.02)
            s.text(MONO, 11, x + w - 20, y + 36, f"{number:02}", SEAL, 0, "end")
            for r, row in enumerate(rows):
                for dx, (label, logo) in row:
                    s.chip(x + 20 + dx, y + head + r * line, label, logo, warm=number == 1)
        y += h + gap
    return y - gap


def body(mobile, offset):
    """Everything under the buttons, as one image."""
    s = Svg(400 if mobile else 840, 0, "About Arpit Shah, shipped systems, and the arsenal")
    pad, size, space = (16, 38, 56) if mobile else (32, 52, 72)
    w = s.w - 2 * pad
    y = s.heading(pad, 40, w, "01", "ABOUT", "HI, I'M ARPIT", size)
    y = about(s, pad, y, w, mobile)
    y = stack(s, y + 8, mobile)
    y = s.heading(pad, y + space, w, "02", "PROJECTS", "SHIPPED SYSTEMS", size)
    y = projects(s, pad, y, w, mobile)
    y = s.heading(pad, y + space, w, "03", "SKILLS", "THE ARSENAL", size)
    s.h = round(arsenal(s, pad, y, w, mobile) + pad)
    s.page(s.w, 0, offset, last=True)
    s.save("body-mobile.svg" if mobile else "body.svg")


OUT.mkdir(exist_ok=True)
for is_mobile in (False, True):
    below = hero(is_mobile)
    below += buttons(is_mobile, below)
    body(is_mobile, below)
