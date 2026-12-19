"""Rebuild the JP & Co. site pages with semantic, framework-free markup (Brand Guidelines v5.0).

Content source: the reviewed Markdown bodies in seo-work/markdown/source (same revision as the
current HTML). Head metadata and JSON-LD are copied unchanged from the existing pages.
Run once; the output HTML is the maintained source afterwards.
"""
import html
import json, os, re, sys
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
SRC = Path(__file__).resolve().parent / "content"
ORIGIN = "https://www.jpandcotech.com"

SERVICES = [
    ("ai-workflow-automation", "AI Agents & Workflow Automation"),
    ("saas-software-engineering", "Integration & Software Engineering"),
    ("product-design-ux", "Product Design & UX"),
    ("product-strategy", "Product & AI Strategy"),
]
NAV = [("/services/", "Desks"), ("/packages/", "Build"), ("/work/", "Clients"), ("/about/", "About")]

ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 12h15M13 6l6 6-6 6"/></svg>'
ICON = {
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="5" width="18" height="14" rx="1.5"/><path d="m4 6.5 8 6 8-6"/></svg>',
    "phone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M5.5 3.5h3l1.5 4-2 1.5a11 11 0 0 0 7 7l1.5-2 4 1.5v3a2 2 0 0 1-2 2A16.5 16.5 0 0 1 3.5 5.5a2 2 0 0 1 2-2Z"/></svg>',
    "globe": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.7 3.8 5.7 3.8 9s-1.3 6.3-3.8 9c-2.5-2.7-3.8-5.7-3.8-9S9.5 5.7 12 3Z"/></svg>',
    "linkedin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M8 10.5V16M8 7.5v.01M12 16v-5.5M12 13a2.5 2.5 0 0 1 5 0v3"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0c0 5.4-6.5 11-6.5 11Z"/><circle cx="12" cy="10" r="2.3"/></svg>',
    "sun": '<svg class="icon-sun" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true" focusable="false"><circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M4.6 4.6l1.4 1.4M18 18l1.4 1.4M2.5 12h2M19.5 12h2M4.6 19.4 6 18M18 6l1.4-1.4"/></svg>',
    "moon": '<svg class="icon-moon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5Z"/></svg>',
    "menu": '<svg class="icon-open" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true" focusable="false"><path d="M4 8h16M4 16h16"/></svg>',
    "close": '<svg class="icon-close" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true" focusable="false"><path d="m6 6 12 12M18 6 6 18"/></svg>',
    "pause": '<svg class="icon-pause" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false"><rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/></svg>',
    "play": '<svg class="icon-play" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false"><path d="M7 5.5v13a1 1 0 0 0 1.5.9l10-6.5a1 1 0 0 0 0-1.8l-10-6.5A1 1 0 0 0 7 5.5Z"/></svg>',
}


# ------------------------------------------------------------------ inline markdown
def local(url):
    if url.startswith(ORIGIN + "/"):
        return url[len(ORIGIN):]
    if url == ORIGIN:
        return "/"
    return url


def inline(text):
    out, pos = [], 0
    for m in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)|\*\*([^*]+)\*\*", text):
        out.append(html.escape(text[pos:m.start()], quote=False))
        if m.group(1):
            url = local(m.group(2))
            ext = url.startswith("http")
            attrs = ' target="_blank" rel="noopener noreferrer"' if ext else ""
            sr = '<span class="visually-hidden"> (opens in a new tab)</span>' if ext else ""
            out.append(f'<a href="{html.escape(url)}"{attrs}>{html.escape(m.group(1), quote=False)}{sr}</a>')
        else:
            out.append(f"<strong>{html.escape(m.group(3), quote=False)}</strong>")
        pos = m.end()
    out.append(html.escape(text[pos:], quote=False))
    return "".join(out)


def links_only(line):
    parts = [p.strip() for p in line.split(" · ")]
    found = []
    for p in parts:
        m = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", p)
        if not m:
            return None
        found.append((m.group(1), local(m.group(2))))
    return found


# ------------------------------------------------------------------ markdown parser
def parse(name):
    text = (SRC / f"{name}.md").read_text(encoding="utf-8")
    page = {"pre": [], "h1": "", "lead": [], "crumbs": [], "sections": []}
    cur, para_target = None, None
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        i += 1
        if not line:
            continue
        if line.startswith("# "):
            page["h1"] = line[2:]
            continue
        if line.startswith("## "):
            cur = {"h2": line[3:], "blocks": []}
            page["sections"].append(cur)
            continue
        target = cur["blocks"] if cur else None
        if line.startswith("### "):
            if target is None:
                continue
            target.append(("h3", line[4:]))
            continue
        if line.startswith("- "):
            items = [line[2:]]
            while i < len(lines) and lines[i].startswith("- "):
                items.append(lines[i][2:].rstrip())
                i += 1
            if target is None:
                page["crumbs"] = items
            else:
                target.append(("ul", items))
            continue
        m = re.fullmatch(r"\*\*(.+)\*\*", line)
        if m and target is not None:
            target.append(("dt", m.group(1)))
            continue
        lk = links_only(line)
        if lk and target is not None:
            target.append(("links", lk))
            continue
        if target is None:
            (page["lead"] if page["h1"] else page["pre"]).append(line)
        else:
            target.append(("p", line))
    return page


def groups(blocks):
    """Split blocks into (h3, [blocks]) groups; leading blocks get h3=None."""
    out = [[None, []]]
    for b in blocks:
        if b[0] == "h3":
            out.append([b[1], []])
        else:
            out[-1][1].append(b)
    return out


def paras(blocks):
    return [b[1] for b in blocks if b[0] == "p"]


def first(blocks, kind):
    for b in blocks:
        if b[0] == kind:
            return b[1]
    return None


# ------------------------------------------------------------------ components
def btn(label, href, kind="primary", arrow=True):
    return f'<a class="btn btn-{kind}" href="{html.escape(href)}"><span>{html.escape(label)}</span>{ARROW if arrow else ""}</a>'


def arrow_link(label, href, sr=""):
    srh = f'<span class="visually-hidden"> {html.escape(sr)}</span>' if sr else ""
    return f'<a class="arrow-link" href="{html.escape(href)}">{html.escape(label)}{srh}{ARROW}</a>'


def eyebrow(text):
    # Section labels removed site-wide (Dec 2026): they read as a template. Only the guide contents label stays.
    return f'<p class="eyebrow">{html.escape(text)}</p>' if text == "On this page" else ""


def section_head(h2, eb="", lead="", link=None, hid=None):
    idattr = f' id="{hid}"' if hid else ""
    lead_html = f'<p class="lead">{inline(lead)}</p>' if lead else ""
    link_html = f"<div>{arrow_link(*link)}</div>" if link else ""
    return f'<div class="section-head"><div>{eyebrow(eb)}<h2{idattr}>{inline(h2)}</h2>{lead_html}</div>{link_html}</div>'


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:40]


def cta_section(sec, page_service=None):
    h2 = sec["h2"]
    m = re.match(r"^(.+?[.?])\s+(.+)$", h2)
    title = f'{inline(m.group(1))} <span class="sub">{inline(m.group(2))}</span>' if m else inline(h2)
    p = "".join(f"<p>{inline(x)}</p>" for x in paras(sec["blocks"]))
    links = first(sec["blocks"], "links") or []
    acts = []
    for n, (label, href) in enumerate(links):
        if href == "/contact/" and page_service:
            href = f"/contact/?service={page_service}"
        acts.append(btn(label, href, "primary" if n == 0 else "secondary", arrow=n == 0))
    return (f'<section class="cta-section" aria-labelledby="cta-title"><div class="container"><div class="cta-box">'
            f'<h2 id="cta-title">{title}</h2>{p}<div class="actions">{"".join(acts)}</div></div></div></section>')


def card_grid(items, cols, numbered=False, linked=False, cls=""):
    lis = []
    for n, (h3, body, link) in enumerate(items, 1):
        num = ""
        ln = arrow_link(*link) if link else ""
        lis.append(f'<li><article class="card{" card-linked" if link else ""}{(" " + cls) if cls else ""}">{num}<h3>{inline(h3)}</h3>{body}{ln}</article></li>')
    return f'<ul class="grid grid-{cols}" role="list">{"".join(lis)}</ul>'



def rhythm(main):
    """Alternate paper / stone backgrounds after the hero; a dark band resets the run."""
    n = [0]
    def fix(m):
        cls = m.group(1).split()
        if {"hero", "page-hero"} & set(cls):
            return m.group(0)
        if {"band-dark", "statement-band"} & set(cls):
            n[0] = 0
            return m.group(0)
        cls = [c for c in cls if c != "section-alt"]
        if n[0] % 2 == 1:
            cls.append("section-alt")
        n[0] += 1
        return f'<section class="{" ".join(cls)}"'
    return re.sub(r'<section class="([^"]*)"', fix, main)

def faq(sec, eb="Questions", alt=False, split=True):
    items = [(h, paras(b)) for h, b in groups(sec["blocks"]) if h]
    body = "".join(f'<div class="faq-item"><h3>{inline(q)}</h3>{"".join(f"<p>{inline(a)}</p>" for a in ans)}</div>' for q, ans in items)
    hid = "faq-title"
    head = f'<div class="sticky">{eyebrow(eb)}<h2 id="{hid}">{inline(sec["h2"])}</h2></div>'
    return (f'<section class="section{" section-alt" if alt else ""}" aria-labelledby="{hid}"><div class="container">'
            f'<div class="split split-wide">{head}<div class="faq">{body}</div></div></div></section>')


def lists_block(blocks):
    """'What it can include' / 'What you receive' lists, plus a closing note."""
    cols, note = [], []
    for h, b in groups(blocks):
        if h in ("What it can include", "What you receive"):
            ul = first(b, "ul") or []
            cls = "check-list" if h == "What it can include" else "dash-list"
            cols.append(f'<div><p class="list-title">{html.escape(h)}</p><ul class="{cls}" role="list">{"".join(f"<li>{inline(x)}</li>" for x in ul)}</ul></div>')
            note += paras(b)
    notes = "".join(f'<p class="note">{inline(n)}</p>' for n in note)
    return f'<div><div class="service-lists">{"".join(cols)}</div>{notes}</div>'


# ------------------------------------------------------------------ page chrome
def head_from(existing_html, extra=""):
    head = re.search(r"<head>(.*?)</head>", existing_html, re.S).group(1)
    head = re.sub(r'\s*<link rel="stylesheet" href="/css/site.css" />', "", head)
    head = re.sub(r"\s*<!-- Without JavaScript.*?</noscript>", "", head, flags=re.S)
    head = re.sub(r'\s*<link rel="preload" as="image" type="image/webp" href="/assets/hero/jp-co-hero-wave-poster.webp"[^>]*>', "", head)
    head = re.sub(r'\s*<meta name="color-scheme"[^>]*>', "", head)
    head = re.sub(r"\s*<script>\s*\(function \(\) \{\s*var d = document.documentElement.*?</script>", "", head, flags=re.S)
    head = re.sub(r'\s*<link rel="stylesheet" href="/css/styles.css" />', "", head)
    head = head.replace('href="/assets/brand/jp-co-lockup-on-dark.webp" />', 'href="/assets/brand/jp-co-lockup-on-light.webp" />')
    head = re.sub(r'<meta name="theme-color" content="[^"]*" />', '<meta name="theme-color" content="#041229" />\n    <meta name="color-scheme" content="light" />', head)
    theme = ("\n    <script>\n      (function () {\n        var d = document.documentElement, dark = matchMedia('(prefers-color-scheme: dark)').matches;\n"
             "        try { var c = localStorage.getItem('jp-theme'); d.dataset.theme = (c === 'light' || c === 'dark') ? c : (dark ? 'dark' : 'light'); }\n"
             "        catch (_) { d.dataset.theme = dark ? 'dark' : 'light'; }\n      })();\n    </script>")
    css = '\n    <link rel="stylesheet" href="/css/styles.css" />'
    head = head.replace('<link rel="manifest" href="/site.webmanifest" />', '<link rel="manifest" href="/site.webmanifest" />' + extra + css)
    return "<head>" + head.rstrip() + "\n  </head>"


def header(active):
    items = "".join(
        f'<li><a href="{h}"{" aria-current=\"page\"" if h == active else ""}>{l}</a></li>' for h, l in NAV)
    mobile = "".join(
        f'<li><a href="{h}"{" aria-current=\"page\"" if h == active else ""}>{l}</a></li>' for h, l in NAV)
    logo = ('<picture class="logo-for-light"><source srcset="/assets/brand/jp-co-lockup-on-light.webp" type="image/webp" />'
            '<img src="/assets/brand/jp-co-lockup-on-light.png" width="468" height="128" alt="JP &amp; Co." /></picture>'
            '<picture class="logo-for-dark"><source srcset="/assets/brand/jp-co-lockup-on-dark.webp" type="image/webp" />'
            '<img src="/assets/brand/jp-co-lockup-on-dark.png" width="468" height="128" alt="" /></picture>'
            )
    return f"""<a class="skip-link" href="#main">Skip to main content</a>
    <header class="site-header">
      <div class="container header-inner">
        <a class="brand" href="/" aria-label="JP &amp; Co. Technologies, home">{logo}</a>
        <nav class="primary-nav" aria-label="Primary"><span class="nav-lens" aria-hidden="true"></span><ul>{items}</ul></nav>
        <div class="header-actions">
          <a class="btn btn-primary header-cta" href="/contact/"><span>Book a scoping call</span></a>
          <button type="button" class="icon-btn menu-toggle" aria-expanded="false" aria-controls="mobile-navigation" aria-label="Open menu">{ICON["menu"]}{ICON["close"]}</button>
        </div>
      </div>
    </header>
    <nav id="mobile-navigation" class="mobile-nav" aria-label="Mobile" hidden>
        <div class="container mobile-nav-inner">
          <ul>{mobile}</ul>
          <div>
            <a class="btn btn-primary" href="/contact/"><span>Book a scoping call</span>{ARROW}</a>
            <div class="mobile-contact"><a href="mailto:info@jpandcotech.com">info@jpandcotech.com</a></div>
          </div>
        </div>
      </nav>"""


import subprocess as _sp
try:
    BUILD = _sp.run(["git", "rev-parse", "--short", "HEAD"], cwd=str(SITE.parent), capture_output=True, text=True).stdout.strip() or "local"
except Exception:
    BUILD = "local"


def footer():
    explore = "".join(f'<li><a href="{h}">{l}</a></li>' for h, l in [("/", "Home")] + NAV[:3] + [("/approach/", "Approach")] + NAV[3:] + [("/guides/", "Guides"), ("/contact/", "Contact")])
    svc = "".join(f'<li><a href="/services/{s}/">{html.escape(n)}</a></li>' for s, n in SERVICES)
    return f"""<footer class="site-footer on-dark">
      <div class="container">
        <div class="footer-top">
          <div class="footer-brand">
            <a href="/" aria-label="JP &amp; Co. Technologies, home"><picture><source srcset="/assets/brand/jp-co-lockup-on-dark.webp" type="image/webp" /><img src="/assets/brand/jp-co-lockup-on-dark.png" width="468" height="128" alt="JP &amp; Co." loading="lazy" decoding="async" /></picture></a>
            <p>AI desks for small businesses, run inside the tools you already use. Based in Hyderabad, working worldwide.</p>
          </div>
          <nav class="footer-col" aria-labelledby="footer-explore"><h2 id="footer-explore">Explore</h2><ul>{explore}</ul></nav>
          <nav class="footer-col" aria-labelledby="footer-services"><h2 id="footer-services">Services</h2><ul>{svc}</ul></nav>
          <div class="footer-col"><h2>Contact</h2><ul>
            <li><a href="mailto:info@jpandcotech.com">{ICON["mail"]}info@jpandcotech.com</a></li>
            <li><a href="https://www.linkedin.com/company/jp-co-technologies/" target="_blank" rel="noopener noreferrer">{ICON["linkedin"]}LinkedIn<span class="visually-hidden"> (opens in a new tab)</span></a></li>
            <li><a href="/contact/">{ICON["pin"]}Hyderabad, Telangana, India</a></li>
            <li class="local-time" data-local-time aria-live="off">Hyderabad, India (IST, UTC+5:30)</li>
          </ul></div>
        </div>
        <div class="footer-bottom">
          <p>© <span data-year>2026</span> JP &amp; Co. Technologies. All rights reserved.</p>
          <p><a href="/privacy/">Privacy Policy</a> · <a href="/terms/">Terms of Service</a> · Hyderabad, Telangana, India</p>
        </div>
      </div>
    </footer>"""


def page_hero(eb, h1, lead, crumbs=None):
    bc = ""
    if crumbs:
        lis = []
        for c in crumbs:
            m = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", c)
            lis.append(f'<li><a href="{local(m.group(2))}">{html.escape(m.group(1))}</a></li>' if m else f'<li aria-current="page">{html.escape(c)}</li>')
        bc = f'<nav class="breadcrumb" aria-label="Breadcrumb"><ol>{"".join(lis)}</ol></nav>'
    leads = "".join(f'<p class="hero-lead enter enter-3">{inline(x)}</p>' for x in lead)
    return f"""<section class="page-hero on-dark" aria-labelledby="page-title">
        <picture><source srcset="/assets/hero/jp-co-hero-wave-poster.webp" type="image/webp" /><img class="hero-media" src="/assets/hero/jp-co-hero-wave-poster.jpg" alt="" width="1920" height="1080" fetchpriority="high" decoding="async" /></picture>
        <div class="container page-hero-content">
          {bc}
          <h1 id="page-title" class="enter enter-2">{inline(h1)}</h1>
          {leads}
        </div>
      </section>"""


def doc(path, active, main, extra_head=None):
    if extra_head is None:
        extra_head = '\n    <link rel="preload" as="image" type="image/webp" href="/assets/hero/jp-co-hero-wave-poster.webp" fetchpriority="high" />'
    existing = (SITE / path).read_text(encoding="utf-8")
    return f"""<!doctype html>
<html lang="en">
  {head_from(existing, extra_head)}
  <body>
    {header(active)}
    <main id="main" tabindex="-1">
      {rhythm(main)}
    </main>
    {footer()}
    <script src="/js/main.js" defer></script>
    <script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon='{{"token": "f53c7a9c3ee34856ae9c9b719f8c4a26"}}'></script>
  </body>
</html>
"""


def founder_photo(cls, lazy=True, sizes="(min-width: 1024px) 420px, 90vw", name="ram-founder-v2"):
    ld = ' loading="lazy"' if lazy else ""
    return (f'<picture class="{cls}"><source type="image/webp" srcset="/assets/team/{name}-480.webp 480w, /assets/team/{name}-800.webp 800w" sizes="{sizes}" />'
            f'<img src="/assets/team/{name}-800.jpg" srcset="/assets/team/{name}-480.jpg 480w, /assets/team/{name}-800.jpg 800w" sizes="{sizes}" '
            f'width="800" height="1000" alt="Lakshmi Narayana (Ram), CEO and Founder of JP &amp; Co. Technologies"{ld} decoding="async" /></picture>')


PERSONAS = [
    ("You have an idea and need a first version.",
     "You have talked to customers and you know the problem. You need someone to agree a scope, design it properly and build something people can sign up for.",
     ("Product Discovery Sprint", "/packages/#discovery-sprint")),
    ("A manual process is eating your team’s week.",
     "People copy data between tools, chase the same follow-ups and sort the same documents. Nothing is broken, but it will not scale.",
     ("AI Workflow Pilot", "/packages/#ai-workflow-pilot")),
    ("Your product needs AI, and users need to trust it.",
     "Customers are asking for it and competitors have shipped something. You want one AI feature done properly, not a demo that never leaves staging.",
     ("AI Feature Sprint", "/packages/#ai-feature-sprint")),
]


def personas():
    cards = "".join(
        f'<li><article class="card persona-card card-linked"><h3>{html.escape(h)}</h3><p>{html.escape(b)}</p>'
        f'<p class="persona-fit">Start with: <strong>{html.escape(n)}</strong></p>{arrow_link("See the package", u, f": {n}")}</article></li>'
        for h, b, (n, u) in PERSONAS)
    return (f'<section class="section section-alt personas" aria-labelledby="personas-title"><div class="container">'
            f'<p class="eyebrow eyebrow-center">Where are you now?</p><h2 id="personas-title" class="center-title">Which one sounds like you?</h2>'
            f'<ul class="grid grid-3" role="list" style="margin-top:48px">{cards}</ul></div></section>')


def checklist_teaser():
    return (f'<section class="section band-dark on-dark" aria-labelledby="check-title"><div class="container split">'
            f'<div>{eyebrow("Free checklist")}<h2 id="check-title">Is your workflow worth automating?</h2></div>'
            f'<div><p class="lead">Answer ten yes-or-no questions about one task your team repeats. You get a score, what to fix first, and which package fits. It takes about two minutes and asks for no email.</p>'
            f'<div class="actions" style="margin-top:28px">{btn("Take the checklist", "/checklist/")}</div></div></div></section>')


LOOP_SVG = ('<svg class="loop-svg" viewBox="0 0 240 240" role="img" aria-label="The JP &amp; Co. process: Discover, Design, Build, Improve, then back to Discover">'
            '<defs><marker id="loop-arrow" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 10 5 0 10z" fill="var(--gold)"/></marker></defs>'
            '<circle cx="120" cy="120" r="84" fill="none" stroke="var(--gold)" stroke-width="1"/>'
            + "".join(f'<path d="{d}" fill="none" stroke="var(--gold)" stroke-width="1.2" marker-end="url(#loop-arrow)"/>' for d in
                      ["M150 42 A84 84 0 0 1 198 90", "M198 150 A84 84 0 0 1 150 198", "M90 198 A84 84 0 0 1 42 150", "M42 90 A84 84 0 0 1 90 42"])
            + "".join(f'<g><circle cx="{x}" cy="{y}" r="30" fill="var(--raised)" stroke="var(--accent)" stroke-width="1.2"/>'
                      f'<text x="{x}" y="{y - 3}" text-anchor="middle" font-size="8" font-weight="600" letter-spacing="1" fill="var(--accent)" font-family="Inter Variable, Inter, sans-serif">{n:02d}</text>'
                      f'<text x="{x}" y="{y + 10}" text-anchor="middle" font-size="10" font-weight="600" fill="var(--text)" font-family="Inter Variable, Inter, sans-serif">{w}</text></g>'
                      for n, (x, y, w) in enumerate([(120, 36, "Discover"), (204, 120, "Design"), (120, 204, "Build"), (36, 120, "Improve")], 1))
            + '<text x="120" y="112" text-anchor="middle" font-size="8" letter-spacing="2" fill="var(--accent)" font-family="Inter Variable, Inter, sans-serif">THE</text>'
            + '<text x="120" y="134" text-anchor="middle" font-size="20" font-style="italic" fill="var(--text)" font-family="Playfair Display Variable, Playfair Display, serif">JP &amp; Co.</text></svg>')

CHECK_QS = [
    "Does the task happen at least once a week?",
    "Do people follow roughly the same steps each time?",
    "Does it involve copying information between two or more tools?",
    "Is the information mostly digital: emails, forms, PDFs or spreadsheets?",
    "Do the tools involved have integrations or an API? Most CRMs, Google Workspace, Microsoft 365, Shopify and Xero do.",
    "Would a mistake be caught before it caused real harm, for example by a person checking it?",
    "Does it take more than three hours a week across the team?",
    "Is there one person who owns the process and can answer questions about it?",
    "Do delays in this task cost you money or customers, such as slow replies to leads or late invoices?",
    "Could you explain the steps to a new hire in under ten minutes?",
]


def checklist_page():
    items = "".join(
        f'<li class="check-q"><fieldset><legend><span class="q-num">{n:02d}</span>{html.escape(q)}</legend>'
        f'<div class="q-opts"><label><input type="radio" name="q{n}" value="1" required /> Yes</label>'
        f'<label><input type="radio" name="q{n}" value="0" /> No</label></div></fieldset></li>'
        for n, q in enumerate(CHECK_QS, 1))
    form = (f'<section class="section section-alt" aria-label="Checklist"><div class="container narrow">'
            f'<form class="checklist" data-checklist novalidate><ol class="check-list-q" role="list">{items}</ol>'
            f'<p class="form-note" data-check-error hidden role="alert">Please answer all ten questions.</p>'
            f'<div class="actions" style="margin-top:32px"><button type="submit" class="btn btn-primary"><span>See my result</span>{ARROW}</button></div></form>'
            f'<div class="check-result" data-check-result tabindex="-1" hidden></div></div></section>')
    main = (page_hero("Free checklist", "Is your workflow worth automating?",
                      ["Pick one task your team repeats and answer ten yes-or-no questions. Your answers stay in your browser. Nothing is sent or stored."],
                      ["[Home](https://www.jpandcotech.com/)", "Checklist"])
            + form)
    out = doc("checklist/index.html", "", main)
    return out.replace('<script src="/js/main.js" defer></script>', '<script src="/js/main.js" defer></script>\n    <script src="/js/checklist.js" defer></script>')


from product_art import art_svg
PRODUCTS = [
    ("andhrapatham", "Andhrapatham", "News app", "AP",
     "A digital news platform for regional news and information, designed for quick reading on mobile."),
    ("godownwala", "GodownWala", "Inventory", "GW",
     "Stock, orders, billing and day-to-day operations in one place, for businesses that run a godown or warehouse."),
    ("hospital-hub", "Hospital Hub", "Health app", "HH",
     "A platform for running hospital and healthcare operations."),
    ("ap-dandora", "AP Dandora", "News app", "AD",
     "A news platform focused on timely regional news and updates from Andhra Pradesh."),
    ("comeachieve", "ComeAchieve", "Education", "CA",
     "Full technology partner for ComeAchieve’s upskilling programmes for working engineers: brand identity, website and learning platform, designed, deployed and managed by us.",
     "https://comeachieve.com/"),
    ("mee24news", "Mee24 News", "News app", "M24",
     "Telugu news for Andhra Pradesh and Telangana, with national and international stories, video clips and an e-paper.",
     "https://mee24news.com/"),
    ("meebuddy", "MeeBuddy", "Shopping", "MB",
     "Local shopping, daily needs, services, a farm market and local jobs for towns and villages in Andhra Pradesh.",
     "https://meebuddy.com/"),
    ("livebreak", "LiveBreak", "News app", "LB",
     "A personalised news feed with local and topic feeds, short video clips, groups and reader-submitted stories.",
     "https://livebreak.co/"),
    ("careercova", "CareerCova", "Careers", "CC",
     "Job listings, career guidance, resume and interview tools, and study-abroad support in one place.",
     "https://careercova.com/"),
]
PRODUCT_ICON = {
    "News app": '<path d="M5 5h11v14H6a1 1 0 0 1-1-1V5Z"/><path d="M16 9h3v9a1 1 0 0 1-1 1h-2"/><path d="M8 9h5M8 12h5M8 15h3"/>',
    "Inventory": '<path d="M3 9 12 4l9 5v10H3V9Z"/><path d="M7 19v-6h10v6"/><path d="M7 16h10"/>',
    "Shopping": '<path d="M5 9h14l-1.5 10h-11Z"/><path d="M9 9a3 3 0 0 1 6 0"/>',
    "Careers": '<rect x="4" y="8" width="16" height="11" rx="2"/><path d="M9 8V6h6v2M4 13h16"/>',
    "Health app": '<rect x="4" y="4" width="16" height="16" rx="2"/><path d="M12 8v8M8 12h8"/>',
    "Education": '<path d="M2.5 9.5 12 5l9.5 4.5L12 14Z"/><path d="M6.5 11.5V16c0 1.4 2.5 3 5.5 3s5.5-1.6 5.5-3v-4.5"/><path d="M21.5 9.5V15"/>',
}
# What we did for each client (shown as tags on the client cards). Default: Design, Build.
PRODUCT_TAGS = {"comeachieve": ("Branding", "Website", "Learning platform", "Deploy & manage")}
# Client testimonials on the client cards. Quotes are DRAFTS written for each client to approve or
# change: keep approved=False until the client has OKed the exact words and given their name and role.
# A draft shows a visible "Draft" label, so an unapproved quote can never pass as a real one.
TESTIMONIALS = {
    "comeachieve": {"quote": "JP & Co. built ComeAchieve with us from the start: the brand, the website and the learning platform our learners use. They still run it for us, so we can stay focused on teaching.",
                    "name": "Rohith Sreeram", "linkedin": "https://www.linkedin.com/in/rohith-sreeram/", "role": "Co-Founder & Executive Director, ComeAchieve", "approved": False},
    "mee24news": {"quote": "JP & Co. designed and built the Mee24 News app, from the reading experience to video and the e-paper. It is simple for our readers and easy for our team to keep up to date.",
                  "name": "Raja Sekhar Malireddy", "linkedin": "https://www.linkedin.com/in/malireddyraja/", "role": "Founder and CEO, MeeBuddy", "approved": False},
    "meebuddy": {"quote": "We wanted one app for shopping, services and local jobs in our towns. JP & Co. designed and built it to feel simple for everyone who uses it.",
                 "name": "Raja Sekhar Malireddy", "linkedin": "https://www.linkedin.com/in/malireddyraja/", "role": "Founder and CEO, MeeBuddy", "approved": False},
    "livebreak": {"quote": "JP & Co. designed and built LiveBreak’s feed, video clips and groups. They understood what we wanted our readers to feel, and delivered it cleanly.",
                  "name": "Raja Sekhar Malireddy", "linkedin": "https://www.linkedin.com/in/malireddyraja/", "role": "Founder and CEO, MeeBuddy", "approved": False},
    "careercova": {"quote": "JP & Co. brought jobs, career guidance, resume tools and study-abroad support together in one clear app. Working with them was straightforward from start to finish.",
                   "name": "Raja Sekhar Malireddy", "linkedin": "https://www.linkedin.com/in/malireddyraja/", "role": "Founder and CEO, MeeBuddy", "approved": False},
}


def testimonial_html(slug_, company):
    t = TESTIMONIALS.get(slug_)
    # Live build shows only approved quotes; set PREVIEW_DRAFTS=1 to see drafts in a review preview.
    if not t or (not t["approved"] and os.environ.get("PREVIEW_DRAFTS") != "1"):
        return ""
    who = t["name"] or "Name and role to come"
    org = t["role"] or company
    li = t.get("linkedin")
    name_html = (f'<a class="t-name t-link" href="{li}" target="_blank" rel="noopener noreferrer">{html.escape(who)}'
                 f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.34V9h3.42v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28ZM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13ZM7.12 20.45H3.56V9h3.56v11.45ZM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0Z"/></svg>'
                 f'<span class="visually-hidden"> on LinkedIn (opens in a new tab)</span></a>') if li else f'<span class="t-name">{html.escape(who)}</span>'
    draft = "" if t["approved"] else '<span class="draft-badge">Draft, awaiting client approval</span>'
    return (f'<figure class="testimonial">{draft}<blockquote><p>{html.escape(t["quote"])}</p></blockquote>'
            f'<figcaption>{name_html}<span class="t-company">{html.escape(org)}</span></figcaption></figure>')


def partner_section():
    return (f'<section class="section partner-band" aria-labelledby="partner-title"><div class="container split">'
            f'<div>{eyebrow("Core partner")}<h2 id="partner-title" class="partner-logo"><picture><source srcset="/assets/partners/azlogic-solutions-logo.webp" type="image/webp" /><img src="/assets/partners/azlogic-solutions-logo.png" width="280" height="61" alt="AZLogic Solutions" loading="lazy" decoding="async" /></picture></h2></div>'
            f'<div><p class="lead">AZLogic Solutions is our core technology partner, based in Mesa, Arizona. They build custom web and mobile software, AI agents, cloud and cybersecurity for startups and growing companies.</p>'
            f'<p class="muted" style="margin-top:16px">We work together on client projects.</p>'
            f'<div style="margin-top:24px"><a class="arrow-link" href="https://azlogicsolutions.com/" target="_blank" rel="noopener noreferrer">Visit AZLogic Solutions<span class="visually-hidden"> (opens in a new tab)</span>{ARROW}</a></div></div>'
            f'</div></section>')


APP_ICONS = {"mee24news": "/assets/clients/mee24news-icon"}
APP_LOGOS = {"comeachieve": 108, "careercova": 142, "meebuddy": 187, "livebreak": 154,
             "andhrapatham": 86, "godownwala": 74, "hospital-hub": 101, "ap-dandora": 84}  # height at 560 px wide


def app_media(slug_, name):
    if slug_ in APP_LOGOS:
        b = f"/assets/clients/{slug_}-logo"
        return (f'<div class="product-icon-media"><div class="logo-plate"><picture><source srcset="{b}.webp" type="image/webp" />'
                f'<img src="{b}.png" width="560" height="{APP_LOGOS[slug_]}" alt="{html.escape(name)} logo" loading="lazy" decoding="async" /></picture></div></div>')
    if slug_ in APP_ICONS:
        b = APP_ICONS[slug_]
        return (f'<div class="product-icon-media"><picture><source srcset="{b}.webp" type="image/webp" />'
                f'<img src="{b}.png" width="128" height="128" alt="{html.escape(name)} app icon" loading="lazy" decoding="async" /></picture></div>')
    return art_svg(slug_, name)


def product_cards(items, with_next=True):
    cards = []
    for n, (slug_, name, cat, mono, desc, *url) in items:
        cards.append(
            f'<li id="product-{slug_}"><article class="card product-card card-linked">'
            f'<div class="product-media on-dark">{app_media(slug_, name)}</div>'
            f'<div class="product-body"><p class="product-cat">{html.escape(cat)}</p><h3>{html.escape(name)}</h3>'
            f'{testimonial_html(slug_, name) or f"<p>{html.escape(desc)}</p>"}<ul class="tag-list" role="list">{"".join(f"<li>{html.escape(t)}</li>" for t in PRODUCT_TAGS.get(slug_, ("Design", "Build")))}</ul>'
            + (f'<a class="arrow-link" href="{url[0]}" target="_blank" rel="noopener noreferrer">Visit {html.escape(name)}<span class="visually-hidden"> (opens in a new tab)</span>{ARROW}</a>' if url
               else arrow_link("Start a similar project", "/contact/?service=saas-software-engineering", f": like {name}"))
            + '</div></article></li>')
    if with_next:
        cards.append('<li><article class="card product-card product-next card-linked"><div class="product-media product-media-next" aria-hidden="true">'
                     f'<span class="next-plus">+</span></div>'
                     '<div class="product-body"><p class="product-cat">Your project</p><h3>Your app could be next</h3>'
                     '<p>Tell us what you want to build. We reply with a scope, a timeline and a fixed price.</p>'
                     + arrow_link("Book a scoping call", "/contact/", "") + '</div></article></li>')
    return "".join(cards)


FEATURED = ("meebuddy", "livebreak", "careercova")


def featured_work():
    items = list(enumerate([p for p in PRODUCTS if p[0] in FEATURED], 1))
    return (f'<section class="section section-alt" id="work" aria-labelledby="work-title"><div class="container">'
            f'{section_head("Selected client work", "Work", "Apps JP & Co. designed and built for clients. All of them are live and in use today.", ("See all nine apps", "/work/"), "work-title")}'
            f'<ul class="grid grid-3 product-grid" role="list">{product_cards(items, with_next=False)}</ul></div></section>')


VISION_IMG = "/assets/vision/jp-co-ai-transformation-journey"


JR_SVG = {
    # small heading icons
    "layers": '<path d="M12 3 3 7.5 12 12l9-4.5z"/><path d="m3 12 9 4.5 9-4.5"/><path d="m3 16.5 9 4.5 9-4.5"/>',
    "alert": '<path d="M12 3.5 2.8 19.5h18.4z"/><path d="M12 9.5v4.5"/><circle cx="12" cy="16.8" r=".6" fill="currentColor"/>',
    "node": '<rect x="7" y="7" width="10" height="10" rx="2"/><path d="M12 2.5V7M12 17v4.5M2.5 12H7M17 12h4.5"/>',
    "bolt": '<path d="M13.5 2.5 5 13.5h6l-1 8 8.5-11h-6z"/>',
    "bars": '<path d="M4 20.5h16"/><path d="M6 17v-3M10 17v-6M14 17v-8.5M18 17V5"/>',
}
JR_SCENE = {
    "eco": '<g class="sc-eco">'
           '<rect x="18" y="22" width="56" height="36" rx="4"/><path d="M12 62h68l-6 6H18z"/><rect class="led" x="24" y="28" width="22" height="3" rx="1.5"/><rect class="led l2" x="24" y="35" width="34" height="3" rx="1.5"/><rect class="led l3" x="24" y="42" width="16" height="3" rx="1.5"/>'
           '<ellipse cx="104" cy="26" rx="18" ry="6"/><path d="M86 26v12c0 3.3 8 6 18 6s18-2.7 18-6V26"/><path d="M86 38v12c0 3.3 8 6 18 6s18-2.7 18-6V38"/>'
           '<rect x="128" y="34" width="30" height="34" rx="4"/><circle cx="143" cy="46" r="5"/><path d="M134 62c1.5-4.5 5-6.5 9-6.5s7.5 2 9 6.5"/></g>',
    "friction": '<g class="sc-fr">'
           '<g class="papers"><path d="M22 58h54l4-6H26z"/><path class="p2" d="M24 50h54l4-6H28z"/><path class="p3" d="M26 42h54l4-6H30z"/><path class="p4" d="M28 34h54l4-6H32z"/><path class="p5" d="M30 26h54l4-6H34z"/></g>'
           '<circle cx="124" cy="42" r="22"/><path class="hand-m" d="M124 42V27"/><path class="hand-h" d="M124 42h9"/><circle cx="124" cy="42" r="1.6" fill="currentColor"/>'
           '<g class="fixed"><circle cx="124" cy="42" r="22"/><path d="m114 42 7 7 13-14"/></g></g>',
    "core": '<g class="sc-core"><path class="plate-b" d="M100 82 L172 108 L100 134 L28 108Z"/><path class="tile" d="M72 103 L85 108 L72 113 L59 108Z"/><path class="tile" d="M100 93 L113 98 L100 103 L87 98Z"/><path class="tile" d="M128 103 L141 108 L128 113 L115 108Z"/><path class="tile" d="M100 113 L113 118 L100 123 L87 118Z"/><path class="wire w1" d="M72 50V108"/><path class="wire w2" d="M100 40V98"/><path class="wire w3" d="M128 50V108"/><path class="wire w4" d="M100 60V118"/><g class="top"><path class="plate-t" d="M100 24 L172 50 L100 76 L28 50Z"/><circle class="node" cx="72" cy="50" r="3.2"/><circle class="node" cx="100" cy="40" r="3.2"/><circle class="node" cx="128" cy="50" r="3.2"/><circle class="node" cx="100" cy="60" r="3.2"/><path class="mesh" d="M72 50L100 40L128 50L100 60Z"/></g><circle class="pulse p1" cx="0" cy="0" r="1.8" style="offset-path:path(\'M72 50V108\')"/><circle class="pulse p2" cx="0" cy="0" r="1.8" style="offset-path:path(\'M100 40V98\')"/><circle class="pulse p3" cx="0" cy="0" r="1.8" style="offset-path:path(\'M128 50V108\')"/><circle class="pulse p4" cx="0" cy="0" r="1.8" style="offset-path:path(\'M100 60V118\')"/><text class="tag" x="100" y="16" text-anchor="middle">agents + automation</text><text class="tag tag-b" x="100" y="144" text-anchor="middle">your systems, unchanged</text></g>',
    "flow": '<g class="sc-flow"><path class="tangle" d="M14 22C60 22 50 72 146 70"/><path class="tangle" d="M14 38C70 10 90 70 146 22"/><path class="tangle" d="M14 54C40 90 110 0 146 54"/><path class="tangle" d="M14 70C80 60 60 30 146 38"/><path class="line l1" d="M14 22H146"/><path class="line l2" d="M14 38H146"/><path class="line l3" d="M14 54H146"/><path class="line l4" d="M14 70H146"/><circle class="nd" cx="14" cy="22" r="3.4"/><circle class="nd nd-r" cx="146" cy="22" r="3.4"/><circle class="nd" cx="14" cy="38" r="3.4"/><circle class="nd nd-r" cx="146" cy="38" r="3.4"/><circle class="nd" cx="14" cy="54" r="3.4"/><circle class="nd nd-r" cx="146" cy="54" r="3.4"/><circle class="nd" cx="14" cy="70" r="3.4"/><circle class="nd nd-r" cx="146" cy="70" r="3.4"/><circle class="pk pk1" cx="0" cy="0" r="2" style="offset-path:path(\'M14 22H146\')"/><circle class="pk pk2" cx="0" cy="0" r="2" style="offset-path:path(\'M14 38H146\')"/><circle class="pk pk3" cx="0" cy="0" r="2" style="offset-path:path(\'M14 54H146\')"/><circle class="pk pk4" cx="0" cy="0" r="2" style="offset-path:path(\'M14 70H146\')"/><text class="cap c-off" x="80" y="10" text-anchor="middle">tangled hand-offs</text><text class="cap c-on" x="80" y="10" text-anchor="middle">clean, automatic flow</text></g>',
    "grow": '<g class="sc-grow"><defs><linearGradient id="jr-area" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D4B483" stop-opacity=".45"/><stop offset="1" stop-color="#D4B483" stop-opacity="0"/></linearGradient></defs><path class="grid" d="M8 22h144M8 46h144M8 70h144"/><path class="axis" d="M8 80h144"/><path class="before" d="M8 72C50 71 100 69 152 66"/><path class="area" d="M8 72C52 70 82 60 106 42S138 14 152 10V80H8z"/><path class="after" d="M8 72C52 70 82 60 106 42S138 14 152 10"/><circle class="ring" cx="152" cy="10" r="7"/><circle class="end" cx="152" cy="10" r="3"/><text class="lbl" x="10" y="26">10×</text><text class="lbl-sm" x="10" y="38">after</text><text class="lbl-sm" x="150" y="62" text-anchor="end">before</text></g>',
}
# ---- redrawn scene art for the vision journey (cards 01, 02, 04, 05) ----
_TOOL = json.loads((Path(__file__).parent / "tool_icons.json").read_text())


def _app(cx, cy, s, key, name=""):
    """A small app tile: white rounded square with the tool's real icon (Tally has none, so its name)."""
    r = s * .24
    out = (f'<rect x="{cx - s / 2:.1f}" y="{cy - s / 2 + 1.5:.1f}" width="{s}" height="{s}" rx="{r:.1f}" fill="#020a18" stroke="none" opacity=".45"/>'
           f'<rect x="{cx - s / 2:.1f}" y="{cy - s / 2:.1f}" width="{s}" height="{s}" rx="{r:.1f}" fill="#FFFFFF" stroke="none"/>')
    ic = _TOOL.get(key)
    if ic:
        q = s * .56
        out += (f'<svg x="{cx - q / 2:.1f}" y="{cy - q / 2:.1f}" width="{q:.1f}" height="{q:.1f}" viewBox="0 0 24 24">'
                f'<path fill="#{ic["hex"]}" stroke="none" d="{ic["path"]}"/></svg>')
    else:
        out += f'<text x="{cx}" y="{cy + s * .12:.1f}" text-anchor="middle" class="app-word" style="font-size:{s * .27:.1f}px">{name}</text>'
    return out


def _person(cx, cy, k=1.0, cls="pp"):
    return (f'<g class="{cls}"><circle cx="{cx}" cy="{cy - 5 * k:.1f}" r="{3.6 * k:.1f}"/>'
            f'<path d="M{cx - 7 * k:.1f},{cy + 6 * k:.1f} c1.4-5 4-6.6 {7 * k:.1f}-6.6 s5.6 1.6 {7 * k:.1f} 6.6"/></g>')


def _check(cx, cy, cls="ok"):
    return (f'<g class="{cls}"><circle cx="{cx}" cy="{cy}" r="5.2" fill="#D4B483" stroke="none"/>'
            f'<path d="M{cx - 2.4},{cy} l1.7,1.8 l3.1,-3.5" fill="none" stroke="#041229" stroke-width="1.5"/></g>')


_eco_apps = [(15, 40, "gmail"), (42, 30, "googlesheets"), (70, 25, "whatsapp"), (98, 30, "tally"), (125, 40, "hubspot")]
JR_SCENE["eco"] = ('<g class="sc-eco2">'
    '<path class="arc" d="M15,40 Q70,4 125,40"/>'
    + "".join(f'<g class="app a{i}">{_app(x, y, 25, k, "Tally")}</g>' for i, (x, y, k) in enumerate(_eco_apps))
    + _person(50, 73, .95) + _person(70, 71, 1.05) + _person(90, 73, .95)
    + '</g>')

JR_SCENE["friction"] = ('<g class="sc-fr2">'
    + _app(17, 28, 27, "gmail")
    + '<g class="badge"><circle cx="29" cy="15" r="8" fill="#E3A08C" stroke="none"/><text x="29" y="18.2" text-anchor="middle" class="bn">12</text></g>'
    + '<path class="hop" d="M32,28 C42,28 46,21 54,22"/><path class="hop" d="M90,22 C98,21 103,28 117,28"/>'
    + _person(72, 26, 1.2, "pp typer")
    + '<rect class="kb" x="60" y="37" width="24" height="7" rx="2"/><path class="keys" d="M63,40.5h2M67,40.5h2M71,40.5h2M75,40.5h2M79,40.5h2"/>'
    + '<g class="x"><path d="M98,20 l6,6 M104,20 l-6,6"/></g>'
    + _app(129, 28, 27, "tally", "Tally")
    + '<circle class="clk" cx="40" cy="69" r="8.5"/><path class="clk-h" d="M40,69 V63"/>'
    + '<text x="54" y="72.5" class="wait">2 days waiting</text>'
    + '</g>')

_fl_tiles = [(124, 15, "tally"), (124, 42, "googlesheets"), (124, 69, "whatsapp")]
_fl_paths = [f"M76,42 C98,42 96,{y} 112,{y}" for _, y, _ in _fl_tiles]
JR_SCENE["flow"] = ('<g class="sc-flow2">'
    + '<path class="ln" d="M30,42 H54"/>' + "".join(f'<path class="ln" d="{d}"/>' for d in _fl_paths)
    + _app(16, 42, 27, "gmail")
    + '<circle class="hub-r" cx="65" cy="42" r="14"/><circle class="hub" cx="65" cy="42" r="10.5"/>'
    + '<text x="65" y="45.4" text-anchor="middle" class="hub-t">JP</text>'
    + "".join(_app(x, y, 24, k, "Tally") for x, y, k in _fl_tiles)
    + "".join(_check(x + 11, y - 10, f"ok k{i}") for i, (x, y, _) in enumerate(_fl_tiles))
    + '<circle class="pk p0" r="2.6" style="offset-path:path(\'M30,42 H54\')"/>'
    + "".join(f'<circle class="pk p{i + 1}" r="2.6" style="offset-path:path(\'{d}\')"/>' for i, d in enumerate(_fl_paths))
    + '</g>')

_bars = [(12, 12), (34, 17), (56, 24), (78, 34), (100, 47), (122, 64)]
JR_SCENE["grow"] = ('<g class="sc-grow2"><defs><linearGradient id="jr-bar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E2C389"/><stop offset="1" stop-color="#A6813F"/></linearGradient></defs>'
    + '<path class="base" d="M6,80 H154"/>'
    + "".join(f'<rect class="bar b{i}{" gold" if i >= 3 else ""}" x="{x}" y="{80 - h}" width="16" height="{h}" rx="3"/>' for i, (x, h) in enumerate(_bars))
    + '<text x="130" y="11" text-anchor="middle" class="goal">goal</text>'
    + '<text x="20" y="88" text-anchor="middle" class="ax">before</text><text x="130" y="88" text-anchor="middle" class="ax">after</text>'
    + '</g>')

JR_STAGES = [
    ("eco", "layers", "eco", "Your systems", "The software, data and teams you have", "0 0 140 86"),
    ("friction", "alert", "friction", "Operational friction", "Manual steps, waiting, rework", "0 0 146 84"),
    ("core", "node", "core", "Intelligence layer", "Agents and automation, added on top", "0 0 200 150"),
    ("flow", "bolt", "flow", "Transformation", "Connected, autonomous workflows", "0 0 140 84"),
    ("grow", "bars", "grow", "10× outcomes", "The goal on the work we automate", "0 0 160 92"),
]


JR_LOGO = ('<picture class="jr-logo"><source srcset="/assets/brand/jp-co-wordmark-on-dark.webp" type="image/webp" />'
           '<img src="/assets/brand/jp-co-wordmark-on-dark.png" width="298" height="124" alt="JP &amp; Co." loading="lazy" decoding="async" /></picture>')


JR_SWITCH = ('<button type="button" class="jr-switch" data-switch aria-pressed="false">'
             '<span class="jr-switch-track" aria-hidden="true"><span class="jr-switch-knob"></span></span>'
             '<span class="jr-switch-l"><span class="off">Switch on intelligence</span><span class="on">Intelligence on</span></span></button>')
JR_HUMAN = ('<p class="jr-human" aria-live="polite"><span class="jr-human-dot" aria-hidden="true"></span>'
            '<span>Invoice over ₹25k</span><span class="jr-human-btn">Approve</span></p>')


def journey():
    def ico(k):
        return f'<svg class="jr-ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{JR_SVG[k]}</svg>'
    cards = "".join(
        f'<li class="jr-card jr-{k}" data-i="{i}"><div class="jr-glass">{ico(icon)}<h3 class="jr-title"><span class="jr-n">0{i}</span>{t}</h3><p class="jr-sub">{sub}</p>{JR_LOGO if k == "core" else ""}{JR_SWITCH if k == "core" else ""}{JR_HUMAN if k == "grow" else ""}'
        f'<svg class="jr-scene" viewBox="{vb}" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{JR_SCENE[scene]}</svg></div>'
        f'<span class="jr-base" aria-hidden="true"></span></li>'
        for i, (k, icon, scene, t, sub, vb) in enumerate(JR_STAGES, 1))
    return (f'<div class="jr" id="jr" data-step="5" role="tabpanel" aria-labelledby="vt-run">'
            f'<canvas class="jr-canvas" aria-hidden="true"></canvas>'
            f'<p class="jr-state" aria-live="polite"><span class="b">Before: <em>every step waits on a person.</em></span><span class="a">After: <em>routine work runs on its own.</em> You approve the exceptions.</span></p>'
            f'<ol class="jr-cards" role="list" aria-label="How a business changes, in five stages">{cards}</ol>'
            f'<p class="jr-log" data-log aria-hidden="true"><time>09:41:02</time><span class="k">inbox</span><span class="v">12 new items · 3 tools · 4 people</span></p>'
            f'<p class="jr-cta"><span>That’s the difference on one workflow.</span> <a href="#contact">See it on yours: book a scoping call <span aria-hidden="true">→</span></a></p>'
            f'<button type="button" class="jr-play" data-play aria-label="Pause the animation" hidden>'
            f'<svg class="i-pause" viewBox="0 0 14 14" aria-hidden="true" focusable="false"><path d="M4 2.5v9M10 2.5v9" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>'
            f'<svg class="i-play" viewBox="0 0 14 14" aria-hidden="true" focusable="false"><path d="M4 2.5l7.5 4.5L4 11.5z" fill="currentColor"/></svg></button>'
            f'</div>')


def _nb_scene(k):
    if k == "idea":
        return ('<g class="nb-idea"><rect class="paper" x="20" y="10" width="78" height="64" rx="6"/>'
                '<path class="ln" d="M30,24h44M30,33h56M30,42h38M30,51h48M30,60h30"/>'
                '<g class="bulb"><circle cx="112" cy="30" r="13"/><path d="M106,46h12M108,51h8"/><path class="ray" d="M112,9v-5M127,16l4-3M97,16l-4-3"/></g>'
                '<text x="59" y="86" text-anchor="middle" class="cap">a one-page plan</text></g>')
    if k == "design":
        return ('<g class="nb-design"><rect class="ph" x="16" y="6" width="44" height="74" rx="8"/><rect class="wf" x="22" y="16" width="32" height="12" rx="2"/>'
                '<rect class="wf" x="22" y="32" width="32" height="20" rx="2"/><rect class="wf" x="22" y="56" width="20" height="8" rx="2"/>'
                '<path class="arrow" d="M68,43h14M78,38l5,5-5,5"/>'
                '<rect class="ph ph2" x="90" y="6" width="44" height="74" rx="8"/><rect class="ui1" x="96" y="16" width="32" height="12" rx="3"/>'
                '<rect class="ui2" x="96" y="32" width="32" height="20" rx="3"/><rect class="ui3" x="96" y="56" width="22" height="9" rx="4.5"/></g>')
    if k == "build":
        return ('<g class="nb-build"><rect class="win" x="10" y="8" width="130" height="70" rx="8"/><path class="bar" d="M10,22h130"/>'
                '<circle cx="20" cy="15" r="2.4" class="dt"/><circle cx="28" cy="15" r="2.4" class="dt"/><circle cx="36" cy="15" r="2.4" class="dt"/>'
                '<text x="20" y="37" class="code"><tspan class="kw">const</tspan> app = build(</text>'
                '<text x="28" y="49" class="code">web, mobile, <tspan class="kw">ai</tspan></text>'
                '<text x="20" y="61" class="code">);</text><rect class="caret" x="34" y="54" width="5" height="9" rx="1"/>'
                '<g class="chip"><rect x="98" y="52" width="34" height="16" rx="8"/><text x="115" y="63" text-anchor="middle">tested</text></g></g>')
    return ('<g class="nb-launch"><rect class="ph" x="44" y="4" width="48" height="80" rx="9"/><rect class="scr" x="50" y="14" width="36" height="60" rx="4"/>'
            '<rect class="row" x="55" y="21" width="26" height="6" rx="3"/><rect class="row" x="55" y="31" width="20" height="6" rx="3"/><rect class="row r3" x="55" y="41" width="26" height="14" rx="3"/>'
            '<g class="live"><rect x="96" y="16" width="38" height="16" rx="8"/><circle cx="105" cy="24" r="3"/><text x="117" y="27.5" text-anchor="middle">live</text></g>'
            '<g class="users"><circle cx="16" cy="70" r="4"/><circle cx="26" cy="62" r="4"/><circle cx="16" cy="52" r="4"/><circle cx="120" cy="62" r="4"/><circle cx="130" cy="72" r="4"/></g></g>')


NB_STEPS = [
    ("idea", "Your idea", "We turn it into a clear, one-page plan"),
    ("design", "Design", "Screens people trust and actually use"),
    ("build", "Build", "Web, mobile and AI, with tested code"),
    ("launch", "Launch", "Live in your own accounts, ready to grow"),
]
NB_PROOF = [("comeachieve", "ComeAchieve", "/assets/clients/comeachieve-logo", 560, 108),
            ("careercova", "CareerCova", "/assets/clients/careercova-logo", 560, 142),
            ("livebreak", "LiveBreak", "/assets/clients/livebreak-logo", 560, 154),
            ("meebuddy", "MeeBuddy", "/assets/clients/meebuddy-logo", 560, 187),
            ("mee24news", "Mee24 News", "/assets/clients/mee24news-icon", 256, 256)]


def new_business():
    cards = "".join(
        f'<li class="nb-card"><span class="nb-n">0{i}</span><h3>{t}</h3><p>{sub}</p>'
        f'<svg class="nb-scene" viewBox="0 0 150 90" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{_nb_scene(k)}</svg></li>'
        for i, (k, t, sub) in enumerate(NB_STEPS, 1))
    logos = "".join(
        f'<li><picture><source srcset="{b}.webp" type="image/webp" /><img src="{b}.png" width="{w}" height="{h}" alt="{n}" loading="lazy" decoding="async" /></picture></li>'
        for _, n, b, w, h in NB_PROOF)
    return (f'<div class="jr nb" id="nb" role="tabpanel" aria-labelledby="vt-new" hidden>'
            f'<p class="jr-state nb-state">Starting something new? <em>We build the system it runs on,</em> and it’s yours to own.</p>'
            f'<ol class="nb-cards" role="list" aria-label="How we build a new business system, in four steps">{cards}</ol>'
            f'<div class="nb-proof"><p>Built by us. Live and in use today.</p><ul role="list">{logos}</ul>'
            f'<a class="nb-more" href="/work/">See all nine apps <span aria-hidden="true">→</span></a></div>'
            f'<p class="jr-cta nb-cta"><span>Have an idea you want to build?</span> <a href="#contact">Book a scoping call <span aria-hidden="true">→</span></a></p>'
            f'</div>')


VIS_TABS = ('<div class="vis-tabs" role="tablist" aria-label="Who it is for">'
            '<button type="button" role="tab" id="vt-run" aria-controls="jr" aria-selected="true" tabindex="0"><span>For the business you run</span><small>AI automation</small></button>'
            '<button type="button" role="tab" id="vt-new" aria-controls="nb" aria-selected="false" tabindex="-1"><span>For the business you’re starting</span><small>Systems and apps</small></button>'
            '</div>')


# ---- Vision, both paths in one picture ----
def _tv_scene(k):
    if k == "today":
        tiles = [(18, 30, "gmail"), (52, 22, "googlesheets"), (86, 30, "whatsapp"), (120, 22, "tally")]
        out = '<path class="brk" d="M30,30 L40,26 M64,22 L74,26 M98,30 L108,26"/>'
        out += "".join(_app(x, y, 24, k2, "Tally") for x, y, k2 in tiles)
        out += ('<g class="badge"><circle cx="29" cy="19" r="7.5" fill="#E3A08C" stroke="none"/><text x="29" y="22.2" text-anchor="middle" class="bn">12</text></g>'
                '<circle class="clk" cx="52" cy="64" r="8"/><path class="clk-h" d="M52,64 V58.5"/><text x="65" y="67.5" class="wait">waiting on people</text>')
        return f'<g class="tv-today">{out}</g>'
    if k == "auto":
        tiles = [(108, 14, "tally"), (108, 42, "googlesheets"), (108, 70, "whatsapp")]
        paths = [f"M44,42 C70,42 70,{y} 94,{y}" for _, y, _ in tiles]
        out = "".join(f'<path class="ln" d="{d}"/>' for d in paths)
        out += _app(28, 42, 26, "gmail") + "".join(_app(x, y, 24, k2, "Tally") for x, y, k2 in tiles)
        out += "".join(_check(x + 11, y - 10, f"ok k{i}") for i, (x, y, _) in enumerate(tiles))
        out += "".join(f'<circle class="pk p{i}" r="2.6" style="offset-path:path(\'{d}\')"/>' for i, d in enumerate(paths))
        return f'<g class="tv-auto">{out}</g>'
    if k == "idea":
        return _nb_scene("idea").replace('<text x="59" y="86" text-anchor="middle" class="cap">a one-page plan</text>', "")
    return _nb_scene("launch")


TV_IN = [("today", "Your business today", "Many tools, none of them talking."),
         ("idea", "Your new idea", "A plan, a sketch, a deadline.")]
TV_OUT = [("auto", "Runs on its own", "Routine work moves. You approve the exceptions."),
          ("launch", "Built and live", "Designed and built with you. Yours to own.")]


# Vision cards: one minimal list per card. Left = stuck, right = the same rows done.
TV_ROWS = {
    "today": [("Gmail", "New enquiry", "2 days"), ("WhatsApp", "Payment reminder", "Not sent"), ("Sheets", "Orders", "By hand")],
    "auto": [("Gmail", "Enquiry answered", ""), ("WhatsApp", "Reminder sent", ""), ("Sheets", "Orders updated", "")],
    "idea": [("", "Customers book a slot", ""), ("", "Pay online", ""), ("", "WhatsApp reminders", "")],
    "launch": [("", "Customers book a slot", ""), ("", "Pay online", ""), ("", "WhatsApp reminders", "")],
}


def _tv_list(k):
    mark = {"today": '<i class="m m-wait"></i>', "auto": '<i class="m m-ok"></i>', "idea": '<i class="m m-todo"></i>', "launch": '<i class="m m-ok"></i>'}[k]
    rows = "".join(
        f'<li style="--i:{n}">{mark}<span class="t">{html.escape(task)}</span>'
        + (f'<span class="src">{html.escape(tool)}</span>' if tool else "")
        + (f'<span class="st">{html.escape(st)}</span>' if st else "") + '</li>'
        for n, (tool, task, st) in enumerate(TV_ROWS[k]))
    head = {"idea": '<p class="tv-ui-head">Bookings app <span>idea</span></p>',
            "launch": '<p class="tv-ui-head">Bookings app <span class="live">Live</span></p>'}.get(k, "")
    foot = {"auto": '<p class="tv-ui-foot" style="--i:3"><span>Invoice over ₹25k</span><span class="tv-approve">Approve</span></p>',
            "today": '<p class="tv-ui-foot tv-ui-foot-wait"><span>All waiting on someone</span><span class="st">3 open</span></p>'}.get(k, "")
    return f'<div class="tv-ui tv-ui-{k}" aria-hidden="true">{head}<ul role="list">{rows}</ul>{foot}</div>'


def two_visions():
    def card(k, t, sub, lane):
        label = (f'<p class="tv-lane">{"For the business you run" if lane == 1 else "For the business you’re starting"}</p>' if k in ("today", "idea")
                 else '<p class="tv-lane">With JP &amp; Co.</p>')
        return (f'<div class="tv-card tv-{k}" data-lane="{lane}">{label}'
                f'<h3>{t}</h3><p class="tv-sub">{sub}</p>{_tv_list(k)}</div>')
    wire = lambda lane, side: f'<div class="tv-wire tv-w{lane}{side}" aria-hidden="true"><i></i></div>'
    core = ('<div class="tv-core">'
            '<p class="tv-pill tv-pill-1">Automate</p>'
            '<picture><source srcset="/assets/brand/jp-monogram-gold.webp" type="image/webp" /><img class="tv-mono" src="/assets/brand/jp-monogram-gold.png" width="178" height="168" alt="JP &amp; Co." /></picture>'
            '<p class="tv-pill tv-pill-2">Build</p></div>')
    return (f'<div class="tv">'
            f'<div class="tv-grid">'
            f'{card(*TV_IN[0], 1)}{wire(1, "a")}{core}{wire(1, "b")}{card(*TV_OUT[0], 1)}'
            f'{card(*TV_IN[1], 2)}{wire(2, "a")}{wire(2, "b")}{card(*TV_OUT[1], 2)}'
            f'</div>'
            f'</div>')


def vision_intro():
    return (f'<section class="section vis" id="vision" aria-labelledby="vision-title"><div class="container">'
            f'<div class="vis-head">'
            f'<div data-reveal><p class="sec-index"><span>02</span>Our vision</p><h2 id="vision-title">Run it smarter.<br />Or start it right.</h2></div>'
            f'<div class="vis-copy" data-reveal style="--d:120ms">'
            f'<p class="vis-mission">You shouldn’t have to rebuild your business to use AI.</p>'
            f'<p>We connect AI to the tools you already run, so routine work moves on its own. If you’re starting something new, we design and build it with you, and it belongs to you. Either way, a person stays in charge of every decision.</p>'
            f'</div></div>'
            f'<div class="vis-art" data-reveal style="--d:80ms">{two_visions()}</div>'
            f'</div><script src="/js/vision.js" defer></script></section>')

def proof_strip():
    def item(p):
        s, n = p[0], p[1]
        if s in APP_LOGOS:
            b = f"/assets/clients/{s}-logo"
            h = 22 if 560 / APP_LOGOS[s] > 5 else 30
            w = round(560 * h / APP_LOGOS[s])
            return (f'<li class="proof-logo{" proof-wide" if h == 22 else ""}"><picture><source srcset="{b}.webp" type="image/webp" />'
                    f'<img src="{b}.png" width="{w}" height="{h}" alt="{html.escape(n)}" loading="lazy" decoding="async" /></picture></li>')
        if s in APP_ICONS:
            b = APP_ICONS[s]
            return (f'<li class="proof-logo proof-icon"><picture><source srcset="{b}.webp" type="image/webp" />'
                    f'<img src="{b}.png" width="36" height="36" alt="{html.escape(n)}" loading="lazy" decoding="async" /></picture></li>')
        return f'<li>{html.escape(n)}</li>'
    ordered = [p for p in PRODUCTS if len(p) > 5] + [p for p in PRODUCTS if len(p) <= 5]
    names = "".join(item(p) for p in ordered)
    return (f'<section class="proof-strip" aria-label="Clients and partner"><div class="container proof-inner">'
            f'<div class="proof-clients"><p class="proof-label">Client apps we’ve built</p><div class="proof-viewport"><div class="proof-track"><ul class="proof-names" role="list">{names}</ul>'
            f'<ul class="proof-names proof-dup" role="list" aria-hidden="true">{re.sub(r' alt="[^"]*"', ' alt=""', names)}</ul></div></div></div>'
            f'<div class="proof-partner"><p class="proof-label">Core partner</p><a href="https://azlogicsolutions.com/" target="_blank" rel="noopener noreferrer">'
            f'<picture><source srcset="/assets/partners/azlogic-solutions-logo.webp" type="image/webp" /><img src="/assets/partners/azlogic-solutions-logo.png" width="168" height="37" alt="AZLogic Solutions (opens in a new tab)" loading="lazy" decoding="async" /></picture></a></div>'
            f'</div></section>')


def founder_intro():
    return (f'<section class="section band-dark on-dark" id="founder" aria-labelledby="founder-intro-title"><div class="container split">'
            f'<div>{eyebrow("Who leads the work")}<h2 id="founder-intro-title">Led by the founder, from first call to handover.</h2></div>'
            f'<div><p class="lead">JP &amp; Co. was founded by Lakshmi Narayana (Ram), a product designer with industry experience across B2B, B2C and AI SaaS products, and an engineering background.</p>'
            f'<p style="margin-top:16px">We work with founders, small and mid-sized businesses and SaaS product teams. Ram leads every project himself, and engineering is done with our core partner AZLogic Solutions or named specialists.</p>'
            f'<div style="margin-top:24px">{arrow_link("Read about the founder", "/about/", "")}</div></div></div></section>')


def guides_tools():
    items = ([("Is your workflow worth automating?", "<p>Ten yes-or-no questions to judge one repetitive task before you spend anything on it.</p>", ("Take the checklist", "/checklist/", ""))]
             + [(t, f"<p>{inline(d)}</p>", ("Read the guide", f"/guides/{s}/", f": {t}")) for s, _, t, d in GUIDES])
    items.append(("Is your workflow worth automating?", "<p>Ten yes-or-no questions about one task your team repeats. You get a score, what to fix first and which package fits. No email needed.</p>", ("Take the checklist", "/checklist/", "")))
    return (f'<section class="section" id="guides" aria-labelledby="guides-title"><div class="container">'
            f'{section_head("Guides and tools for buyers", "Guides", "Cost, timelines and what to check before you hire.", ("See all guides", "/guides/"), "guides-title")}'
            f'{card_grid(items, 3)}</div></section>')


def statement_band():
    return ('<section class="statement-band on-dark" aria-label="Our promise"><div class="container">'
            '<p>Built on vision.<br /><em>Driven by innovation.</em></p></div></section>')


ENDPOINT = "https://script.google.com/macros/s/AKfycbxdpTSaHYemcBLRxAvbVGmW_8usjD32BVrr5jE8A-ooOKffn0WNlXpHwS3hkiSFXtQ_1A/exec"


def quick_contact():
    req = '<span class="req" aria-hidden="true">*</span>'
    return (f'<section class="section section-alt" id="contact" aria-labelledby="start-title"><div class="container split">'
            f'<div><p class="sec-index"><span>05</span>Contact</p><h2 id="start-title">Tell us which desk you need.</h2>'
            f'<p class="lead" style="margin-top:20px">Book a free scoping call. Tell us where leads, payments or customer questions slip through today, or what you want to build, and we’ll show you what a desk would handle. Prefer email? Write to <a class="text-link" href="mailto:info@jpandcotech.com">info@jpandcotech.com</a>.</p>'
            f'<ol class="next-steps" role="list"><li><span>1</span>We reply by email to set up a call.</li><li><span>2</span>A 30-minute scoping call about your tools and workflows.</li><li><span>3</span>A written quote for setup and the monthly running.</li></ol>'f'<div style="margin-top:24px">{arrow_link("Use the full enquiry form", "/contact/", "")}</div></div>'
            f'<div class="form-card"><form class="form" data-contact-form data-project-type="Homepage enquiry" data-endpoint="{ENDPOINT}" action="{ENDPOINT}" method="POST" novalidate aria-labelledby="start-title">'
            f'<p class="form-note" data-required-note>All fields are required.</p>'
            f'<div class="form-row"><div class="field"><label for="contact-name">Name{req}</label><input id="contact-name" name="name" type="text" autocomplete="name" required aria-invalid="false" /></div>'
            f'<div class="field"><label for="contact-email">Email{req}</label><input id="contact-email" name="email" type="email" inputmode="email" autocomplete="email" required aria-invalid="false" /></div></div>'
            f'<div class="field"><label for="contact-details">Which desk, or what would you like to build?{req}</label><textarea id="contact-details" name="details" rows="4" required aria-invalid="false"></textarea></div>'
            f'<div class="honeypot" aria-hidden="true"><label for="contact-hpField">Leave this field empty</label><input id="contact-hpField" name="hpField" type="text" tabindex="-1" autocomplete="off" /></div>'
            f'<p class="form-note">Used only to reply to you. See our <a href="/privacy/">Privacy Policy</a>.</p>'
            f'<div><button type="submit" class="btn btn-primary"><span class="label">Book a scoping call</span>{ARROW}</button></div>'
            f'<div class="status" tabindex="-1" aria-live="polite"></div></form></div></div></section>')


def work_page():
    shown = ("comeachieve", "mee24news", "meebuddy", "livebreak", "careercova")
    items = list(enumerate([p for p in PRODUCTS if p[0] in shown], 1))
    grid = (f'<section class="section" aria-labelledby="apps-title"><div class="container"><h2 id="apps-title" class="visually-hidden">Client apps</h2>'
            f'<ul class="grid grid-2 product-grid" role="list">{product_cards(items, with_next=True)}</ul></div></section>')
    close = {"h2": "Want an app like these, or a desk running for you?", "blocks": [("links", [("Book a scoping call", "/contact/"), ("See the desks", "/services/")])]}
    main = (page_hero("Clients", "Selected client work", ["A few of the apps and platforms we have designed and built for clients in education, news, local commerce and careers. Each one belongs to the client."])
            + grid + partner_section() + cta_section(close))
    return doc("work/index.html", "/work/", main)


def products_section():
    cards = []
    for n, (slug_, name, cat, mono, desc, *url) in enumerate(PRODUCTS, 1):
        icon = f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{PRODUCT_ICON[cat]}</svg>'
        cards.append(
            f'<li id="product-{slug_}"><article class="card product-card card-linked">'
            f'<div class="product-media on-dark">{app_media(slug_, name)}</div>'
            f'<div class="product-body"><p class="product-cat">Client project · {html.escape(cat)}</p><h3>{html.escape(name)}</h3><p>{html.escape(desc)}</p>'
            + (f'<a class="arrow-link" href="{url[0]}" target="_blank" rel="noopener noreferrer">Visit {html.escape(name)}<span class="visually-hidden"> (opens in a new tab)</span>{ARROW}</a>' if url
               else arrow_link("Start a similar project", "/contact/?service=saas-software-engineering", f": like {name}"))
            + '</div></article></li>')
    cards.append('<li><article class="card product-card product-next card-linked"><div class="product-media product-media-next" aria-hidden="true">'
                 f'<span class="next-plus">+</span></div>'
                 '<div class="product-body"><p class="product-cat">Your project</p><h3>Your app could be next</h3>'
                 '<p>Tell us what you want to build. We reply with a scope, a timeline and a fixed price.</p>'
                 + arrow_link("Book a scoping call", "/contact/", "") + '</div></article></li>')
    return (f'<section class="section section-alt" id="products" aria-labelledby="products-title"><div class="container">'
            f'{section_head("Apps we’ve built for clients", "Client work", "Products JP & Co. designed and built for our clients. All of them are live and in use today.", hid="products-title")}'
            f'<ul class="grid grid-4 product-grid" role="list">{"".join(cards)}</ul></div></section>')


# ------------------------------------------------------------------ pages
PROMISES = [
    ("A fixed price before work starts", "We agree it in writing after the scoping call. Larger custom builds get it after discovery."),
    ("Nothing moves on without you", "Each step ends with something you approve before the next begins."),
    ("Changes agreed in writing", "If scope, time or budget needs to change, we agree it first."),
]
LOOP_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M4 12a8 8 0 0 1 13.7-5.6L20 8.7"/><path d="M20 4v4.7h-4.7"/><path d="M20 12a8 8 0 0 1-13.7 5.6L4 15.3"/><path d="M4 20v-4.7h4.7"/></svg>'
CHECK_ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M12 3 4.5 6v5.5c0 4.5 3.2 8.4 7.5 9.5 4.3-1.1 7.5-5 7.5-9.5V6L12 3Z"/><path d="m8.5 12 2.4 2.4 4.6-4.8"/></svg>'


def process_compact(process):
    lk = first(process["blocks"], "links")[0]
    steps = [(h, b) for h, b in groups(process["blocks"]) if h]
    lis = []
    for n, (h, b) in enumerate(steps, 1):
        ps = [x[1] for x in b if x[0] == "p"]
        lis.append(f'<li class="step-item"><p class="tl-meta"><span>Step {n:02d}</span><span class="tl-time">{html.escape(ps[0])}</span></p>'
                   f'<h3>{html.escape(h)}</h3><p>{inline(ps[1])}</p></li>')
    promises = "".join(f'<li><span class="tl-p-icon">{CHECK_ICON}</span><div><strong>{html.escape(t)}</strong><p>{html.escape(d)}</p></div></li>' for t, d in PROMISES)
    return (f'<section class="section section-alt" id="process" aria-labelledby="process-title"><div class="container">'
            f'{section_head(process["h2"], "The JP & Co.", paras(process["blocks"])[0], (lk[0], lk[1]), "process-title")}'
            f'<ol class="step-strip" role="list">{"".join(lis)}</ol>'
            f'<ul class="tl-promises" role="list">{promises}</ul></div></section>')


def process_timeline(process):
    lk = first(process["blocks"], "links")[0]
    lis = []
    steps = [(h, b) for h, b in groups(process["blocks"]) if h]
    for n, (h, b) in enumerate(steps, 1):
        ps = [x[1] for x in b if x[0] == "p"]
        time_, purpose = ps[0], ps[1]
        part = ps[2] if len(ps) > 2 else ""
        recv = first(b, "ul") or []
        loop = ""
        if n == len(steps) and "Then we go back to Discover" in part:
            part = part.replace(" Then we go back to Discover for the next release.", "")
            loop = f'<p class="tl-loop">{LOOP_ICON}<span>Then back to Discover for the next release</span></p>'
        lis.append(
            f'<li class="tl-step"><div class="tl-node" aria-hidden="true"><span>{n:02d}</span></div>'
            f'<article class="tl-card" aria-labelledby="step-{n}-title">'
            f'<p class="tl-meta"><span>Step {n:02d}</span><span class="tl-time">{html.escape(time_)}</span></p>'
            f'<h3 id="step-{n}-title">{html.escape(h)}</h3><p class="tl-purpose">{inline(purpose)}</p>'
            f'<p class="tl-sub">You receive</p><ul class="check-list tl-list" role="list">{"".join(f"<li>{inline(x)}</li>" for x in recv)}</ul>'
            f'<p class="tl-sub">Your part</p><p class="tl-part">{inline(part)}</p>{loop}</article></li>')
    promises = "".join(f'<li><span class="tl-p-icon">{CHECK_ICON}</span><div><strong>{html.escape(t)}</strong><p>{html.escape(d)}</p></div></li>' for t, d in PROMISES)
    return (f'<section class="section section-alt" id="process" aria-labelledby="process-title"><div class="container">'
            f'{section_head(process["h2"], "The JP & Co.", paras(process["blocks"])[0], (lk[0], lk[1]), "process-title")}'
            f'<ol class="timeline" role="list">{"".join(lis)}</ol>'
            f'<ul class="tl-promises" role="list">{promises}</ul>'
            f'<div class="tl-cta">{btn("Book a scoping call", "/contact/")}</div></div></section>')


def home():
    p = parse("home")
    hero = f"""<section class="hero on-dark" aria-labelledby="hero-title">
        <picture><source srcset="/assets/hero/jp-co-hero-wave-poster.webp" type="image/webp" /><img class="hero-media" src="/assets/hero/jp-co-hero-wave-poster.jpg" alt="" width="1920" height="1080" fetchpriority="high" decoding="async" /></picture>
        <video id="hero-video" class="hero-media" aria-hidden="true" hidden muted loop playsinline preload="none" disablepictureinpicture tabindex="-1"
               poster="/assets/hero/jp-co-hero-wave-poster.webp" data-src="/assets/hero/jp-co-hero-wave-720p.mp4" width="1920" height="1080"></video>
        <div class="container hero-content">
          <h1 id="hero-title" class="hero-title enter enter-2"><span>AI automation for</span> <span>the business you</span> <span><em>already run.</em></span></h1>
          <p class="hero-lead enter enter-3">We run AI desks for small businesses, inside the tools you already use. You step in only when a decision is yours.</p>
          <div class="actions enter enter-4">{btn("Book a scoping call", "#contact")}{btn("See the desks", "#desks", "secondary", False)}</div>
        </div>
        <button id="motion-toggle" class="motion-toggle" type="button" aria-pressed="false" hidden>{ICON["pause"]}{ICON["play"]}<span class="label">Pause background animation</span></button>
      </section>"""
    return doc("index.html", "/", hero + proof_strip() + vision_intro() + desks() + how_we_work() + faq_list(DESK_FAQ[:4], "Before you book a call.", alt=False) + quick_contact())


CAPS = [
    ("01", "AI agents and workflow automation", "ai-workflow-automation",
     "Agents that read, sort, decide and act inside your email, ERP, CRM and sheets. The routine runs on its own, and people approve the exceptions.",
     "Supplier invoices read from email and entered into Tally, with anything over ₹25,000 sent to a person for approval."),
    ("02", "Integration and software engineering", "saas-software-engineering",
     "Connectors and internal tools that tie your existing systems together, plus MVPs and SaaS when you need something new. Readable, documented code in your own accounts.",
     "Your CRM, billing and support desk working from one customer record instead of three."),
    ("03", "Product design and UX", "product-design-ux",
     "Interfaces for AI-powered products and internal tools that people trust and actually use: audits, flows, prototypes and design systems.",
     "An approval screen your finance team can clear between meetings, on a phone."),
    ("04", "Product and AI strategy", "product-strategy",
     "Where AI will pay off first in your business, what to leave alone, and a roadmap your team can realistically deliver.",
     "A one-page plan that ranks your automation ideas by effort and payoff."),
]


def capabilities():
    rows = "".join(
        f'<li class="cap-row"><span class="cap-num">{n}</span><h3 class="cap-title">{t}</h3>'
        f'<div class="cap-body"><p>{d}</p><p class="cap-eg"><span>e.g.</span>{tags}</p></div>'
        f'<a class="cap-link" href="/services/{sl}/" aria-label="See the {t} service"><span>See the service</span>{ARROW}</a></li>'
        for n, t, sl, d, tags in CAPS)
    return (f'<section class="section caps" id="capabilities" aria-labelledby="caps-title"><div class="container">'
            f'<div class="home-head"><p class="sec-index"><span>03</span>Capabilities</p><h2 id="caps-title">What we build.</h2>'
            f'<p class="lead">Four kinds of work, often combined in one project. All of it fits around the tools you already run.</p></div>'
            f'<ol class="cap-list" role="list">{rows}</ol></div></section>')


DESKS = [
    ("lead", "Lead desk", "More enquiries turned into customers.",
     ["Replies to every enquiry from WhatsApp, Instagram, your website and email, day or night",
      "Asks the right questions, then books a call or a visit",
      "Logs every lead and follows up until they answer"],
     "Hot leads and anything unusual, with the whole conversation so far.",
     ["whatsapp", "instagram", "gmail", "hubspot", "googlecalendar"]),
    ("collections", "Collections desk", "Get paid sooner, without awkward calls.",
     ["Sends invoices and payment links as soon as the work is done",
      "Polite reminders before and after the due date, on WhatsApp and email",
      "Matches payments in Tally or your books and shows who is still due"],
     "Disputes, part payments and anyone overdue past the limit you set.",
     ["tally", "whatsapp", "gmail", "googlesheets"]),
    ("customer", "Customer desk", "Every customer answered. Problems sorted.",
     ["Answers routine questions from your own documents and price lists",
      "Tracks orders, bookings and service requests",
      "Logs every issue and keeps the customer updated"],
     "Complaints, refunds and anything it is not sure about.",
     ["whatsapp", "gmail", "googledrive", "zendesk"]),
]


def _chip(key):
    ic = _TOOL.get(key)
    name = ic["title"] if ic else "Tally"
    inner = (f'<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="#{ic["hex"]}" d="{ic["path"]}"/></svg>' if ic
             else '<b aria-hidden="true">Tally</b>')
    return f'<li title="{name}">{inner}<span class="visually-hidden">{name}</span></li>'


def desks():
    cards = "".join(
        f'<li class="desk" id="desk-{k}"><p class="desk-n">Desk 0{i}</p><h3>{name}</h3><p class="desk-promise">{promise}</p>'
        f'<ul class="desk-does" role="list">{"".join(f"<li>{d}</li>" for d in does)}</ul>'
        f'<p class="desk-you"><span>Reaches you</span>{you}</p>'
        f'<div class="desk-foot"><ul class="desk-tools" role="list" aria-label="Works with">{"".join(_chip(t) for t in tools)}</ul>'
        f'<a class="btn btn-primary desk-btn" href="#contact" data-desk="{name}" aria-label="Ask about the {name.lower()}"><span class="label">Ask about this desk</span>{ARROW}</a></div></li>'
        for i, (k, name, promise, does, you, tools) in enumerate(DESKS, 1))
    build = ('<div class="desk-build"><div><p class="desk-n">For new businesses</p><h3>Starting something new? We build the system it runs on.</h3>'
             '<p>Web and mobile apps, internal tools and AI features, designed and built by us and owned by you. Nine are live today.</p></div>'
             f'<div class="actions">{btn("See the apps we’ve built", "/work/", "secondary", False)}<a class="btn btn-primary" href="#contact" data-desk="a new app or system"><span class="label">Talk about your idea</span>{ARROW}</a></div></div>')
    return (f'<section class="section desks" id="desks" aria-labelledby="desks-title"><div class="container">'
            f'<div class="home-head"><p class="sec-index"><span>03</span>Desks</p><h2 id="desks-title">Pick a desk. We run it for you.</h2>'
            f'<p class="lead">Each desk is AI that works inside the tools you already use, run and checked by our team. No new software for your staff to learn, and you only see what needs your decision.</p></div>'
            f'<ul class="desk-grid" role="list">{cards}</ul>{build}</div></section>')


DESK_FAQ = [
    ("How much does a desk cost?",
     "A one-time setup and a monthly fee for running it. Both depend on how much work the desk handles and how many of your tools it connects to, so we quote in writing after a 30-minute call. No surprises later."),
    ("What if the AI gets something wrong?",
     "It doesn’t act on anything it isn’t sure about. Those cases come to you or our team first, and you set the limits, such as which invoices need your approval. We check the desk’s work every week."),
    ("Can we start small?",
     "Yes. Most businesses start with one desk, usually the one closest to money: leads or collections. Once it pays for itself, we add the next."),
    ("Is my data safe?",
     "The desk works in your own accounts, with only the access it needs. Your data is used to run your desk and nothing else. Our <a href=\"/privacy/\">Privacy Policy</a> has the details."),
    ("We need something built from scratch. Can you help?",
     "Yes. We design and build web and mobile apps, internal tools and AI features for new businesses, and you own the code and accounts. See <a href=\"/work/\">the apps we’ve built</a>."),
]


def faq_list(items, title, eb="Questions", alt=False, hid="faq-title"):
    body = "".join(f'<div class="faq-item"><h3>{q}</h3><p>{a}</p></div>' for q, a in items)
    return (f'<section class="section{" section-alt" if alt else ""}" aria-labelledby="{hid}"><div class="container">'
            f'<div class="split split-wide"><div class="sticky">{eyebrow(eb)}<h2 id="{hid}">{title}</h2></div><div class="faq">{body}</div></div></div></section>')


def how_we_work():
    steps = [
        ("01", "Scoping call", "30 minutes", "We look at your tools and pick the desk that will pay off first."),
        ("02", "Connect", "Setup", "We plug the desk into the tools you already use and agree what reaches you."),
        ("03", "Go live", "Day one", "The desk starts working. You approve the exceptions from your phone."),
        ("04", "Report and tune", "Every month", "A short report on the work handled, and we keep improving it."),
    ]
    items = "".join(f'<li class="how-step"><span class="how-num">{n}</span><h3>{h}</h3><p>{d}</p><span class="how-time">{tm}</span></li>'
                    for n, h, tm, d in steps)
    return (f'<section class="section how" id="process" aria-labelledby="how-title"><div class="container">'
            f'<div class="home-head"><p class="sec-index"><span>04</span>How we work</p><h2 id="how-title">How a desk starts.</h2>'
            f'<p class="lead">A written quote for setup and the monthly running before anything starts. Building something new follows its own fixed-price plan.</p></div>'
            f'<ol class="how-steps" role="list">{items}</ol>'
            f'</div></section>')


def outcomes():
    outs = [("More enquiries won", "Leads get an answer while they are still interested, not the next morning."),
            ("Paid sooner", "Reminders go out on time, every time, so cash stops sitting in unpaid invoices."),
            ("Customers kept", "Questions are answered and problems logged, so fewer people quietly leave."),
            ("Room to grow", "Handle more leads, invoices and requests without adding staff at the same rate.")]
    items = "".join(f'<li data-out><span class="out-mark" aria-hidden="true"></span><h3>{h}</h3><p>{d}</p></li>' for h, d in outs)
    measures = ["Reply time", "Leads converted", "Days to get paid", "Requests handled", "Hours saved"]
    return (f'<section class="section band-dark on-dark outcomes" id="outcomes" aria-labelledby="out-title"><div class="container">'
            f'<div class="home-head"><p class="sec-index"><span>05</span>Outcomes</p><h2 id="out-title">What changes when it works.</h2>'
            f'<p class="lead">We agree what to measure before we build, then check it after launch. These are the changes we aim for.</p></div>'
            f'<ul class="out-grid" role="list">{items}</ul>'
            f'<div class="out-measure"><p class="out-label">Measured with you</p><p class="out-metrics">{" <i>/</i> ".join(measures)}</p>'
            f'<p class="out-note">Results depend on your workflow, your data and how much of it we automate. We set targets with you, never for you.</p></div>'
            f'</div></section>')


def services_hub():
    hero = page_hero("Desks", "AI desks, run for you.",
                     ["Pick the part of your business that leaks the most money: enquiries that go cold, invoices that go unpaid, customers who wait. We set up a desk for it inside the tools you already use, then run and check it every month."])
    rows = []
    for i, (k, name, promise, does, you, tools) in enumerate(DESKS, 1):
        rows.append(
            f'<section class="section{" section-alt" if i % 2 == 0 else ""} desk-row" id="{k}" aria-labelledby="{k}-title"><div class="container split">'
            f'<div><p class="desk-n">Desk 0{i}</p><h2 id="{k}-title">{name}</h2><p class="lead desk-lead">{promise}</p>'
            f'<div class="actions">{btn("Ask about this desk", f"/contact/?desk={k}")}</div></div>'
            f'<div class="desk-detail"><h3 class="list-title">What it does</h3><ul class="desk-does" role="list">{"".join(f"<li>{d}</li>" for d in does)}</ul>'
            f'<p class="desk-you"><span>Reaches you</span>{you}</p>'
            f'<h3 class="list-title">Works with</h3><ul class="desk-tools" role="list" aria-label="Works with">{"".join(_chip(t) for t in tools)}</ul></div>'
            f'</div></section>')
    how = how_we_work().replace('<p class="sec-index"><span>04</span>How we work</p>', '<p class="sec-index"><span>Next</span>How it starts</p>')
    more = [(n, f"<p>{d}</p>", ("See the service", f"/services/{s}/", f"about {n}")) for _, n, s, d, _ in [(c[0], c[1], c[2], c[3], c[4]) for c in CAPS]]
    other = (f'<section class="section section-alt" aria-labelledby="other-title"><div class="container">'
             f'{section_head("Need something a desk doesn’t cover?", "Projects", "The same team also takes on one-off projects: custom automations, integrations, new apps, design and AI strategy.", ("See how we build", "/packages/"), "other-title")}'
             f'{card_grid(more, 2, numbered=True)}</div></section>')
    cta = (f'<section class="cta-section" aria-labelledby="cta-title"><div class="container"><div class="cta-box">'
           f'<h2 id="cta-title">Start with one desk. <span class="sub">The one closest to money.</span></h2>'
           f'<p>A free 30-minute call. We look at your tools, pick the desk that will pay off first, and send a written quote.</p>'
           f'<div class="actions">{btn("Book a scoping call", "/contact/")}{btn("See the apps we’ve built", "/work/", "secondary", False)}</div></div></div></section>')
    main = hero + "".join(rows) + how + faq_list(DESK_FAQ[:4], "Questions about desks.", alt=True) + other + cta
    return doc("services/index.html", "/services/", main)

def service_page(s, num, name):
    p = parse(s)
    overview, signs, scope, runs, questions, related, close = p["sections"]
    ov = (f'<section class="section" aria-labelledby="overview-title"><div class="container split">'
          f'<div class="sticky">{eyebrow("Overview")}<h2 id="overview-title">{inline(overview["h2"])}</h2></div>'
          f'<div class="prose">{"".join(f"<p>{inline(x)}</p>" for x in paras(overview["blocks"]))}</div></div></section>')
    sg_items = first(signs["blocks"], "ul")
    sg = (f'<section class="section section-alt" aria-labelledby="signs-title"><div class="container">'
          f'{section_head(signs["h2"], "A good fit when", hid="signs-title")}'
          f'<ul class="grid grid-3" role="list">{"".join(f"<li><div class=\"card card-rule\"><p>{inline(x)}</p></div></li>" for x in sg_items)}</ul></div></section>')
    scope_p = paras(scope["blocks"])[0]
    scope_link = first(scope["blocks"], "links")[0]
    rest = [b for b in scope["blocks"] if b[0] not in ("links",)][1:]
    sc = (f'<section class="section" aria-labelledby="scope-title"><div class="container service-block">'
          f'<div>{eyebrow("Scope")}<h2 id="scope-title">{inline(scope["h2"])}</h2><p class="intro muted">{inline(scope_p)}</p>'
          f'<div class="actions">{btn(scope_link[0], f"/contact/?service={s}")}</div></div>{lists_block(rest)}</div></section>')
    steps = [(h, "".join(f"<p>{inline(x)}</p>" for x in paras(b)), None) for h, b in groups(runs["blocks"]) if h]
    rl = first(runs["blocks"], "links")[0]
    rn = (f'<section class="section section-alt" aria-labelledby="runs-title"><div class="container">'
          f'{section_head(runs["h2"], "How it runs", link=(rl[0], rl[1]), hid="runs-title")}'
          f'<div class="steps">{card_grid(steps, 4, numbered=True, cls="card-rule")}</div></div></section>')
    if s == "ai-workflow-automation":
        rn += (f'<section class="section" aria-labelledby="desk-nudge"><div class="container"><div class="desk-build">'
               f'<div><p class="desk-n">Prefer it run for you?</p><h2 id="desk-nudge" class="h3-like" style="color:var(--ivory);margin:6px 0 8px">Get the same automation as a monthly desk.</h2>'
               f'<p>We set it up, run it and check it every month. You only see what needs your decision.</p></div>'
               f'<div class="actions">{btn("See the desks", "/services/", "secondary", False)}{btn("Book a scoping call", "/contact/?service=ai-workflow-automation")}</div></div></div></section>')
    rel_links = first(related["blocks"], "ul")
    rel_items = []
    for item in rel_links:
        m = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", item)
        rel_items.append((m.group(1), "", ("See what’s included", local(m.group(2)), f"about {m.group(1)}")))
    rel = (f'<section class="section section-alt" aria-labelledby="related-title"><div class="container">'
           f'{section_head(related["h2"], "Related services", paras(related["blocks"])[0], hid="related-title")}'
           f'{card_grid(rel_items, 3)}</div></section>')
    main = (page_hero(f"Services · {num:02d}", p["h1"], p["lead"], p["crumbs"]) + ov + sg + sc + rn
            + faq(questions) + rel + cta_section(close, s))
    return doc(f"services/{s}/index.html", "/services/", main)


def approach():
    p = parse("approach")
    steps_sec, rules, close = p["sections"]
    gs = groups(steps_sec["blocks"])
    steps, cur = [], None
    for h, b in gs[1:]:
        if h in ("What happens", "Outputs", "What to expect"):
            cur["parts"].append((h, b))
        else:
            cur = {"h": h, "intro": paras(b), "parts": []}
            steps.append(cur)
    arts = []
    for n, st in enumerate(steps, 1):
        cols = []
        for h, b in st["parts"]:
            ul = first(b, "ul")
            if ul:
                cls = "check-list" if h == "What happens" else "dash-list"
                cols.append(f'<div><p class="list-title">{h}</p><ul class="{cls}" role="list">{"".join(f"<li>{inline(x)}</li>" for x in ul)}</ul></div>')
            else:
                note = " ".join(paras(b))
                expect = f'<p class="note"><span><strong>{h}.</strong> {inline(note)}</span></p>'
        arts.append(f'<article class="service-block" aria-labelledby="step-{n}"><div><p class="card-num">Step {n:02d}</p>'
                    f'<h3 id="step-{n}" class="h2-like">{inline(st["h"])}</h3><p class="intro">{inline(st["intro"][0])}</p></div>'
                    f'<div><div class="service-lists">{"".join(cols)}</div>{expect}</div></article>')
    steps_html = (f'<section class="section" aria-labelledby="steps-title"><div class="container">'
                  f'{section_head(steps_sec["h2"], "The process", paras(steps_sec["blocks"])[0], hid="steps-title")}'
                  f'{"".join(arts)}</div></section>')
    ritems = [(h, "".join(f"<p>{inline(x)}</p>" for x in paras(b)), None) for h, b in groups(rules["blocks"]) if h]
    rules_html = (f'<section class="section section-alt" aria-labelledby="rules-title"><div class="container">'
                  f'{section_head(rules["h2"], "Working principles", hid="rules-title")}{card_grid(ritems, 4, cls="card-rule")}</div></section>')
    return doc("approach/index.html", "/approach/", page_hero("Approach", p["h1"], p["lead"]) + steps_html + rules_html + cta_section(close))


# Founder's roles (from his LinkedIn), newest first: (company, role, square icon base)
FOUNDER_ROLES = [
    ("EDTEX", "Product Designer I", "/assets/experience/edtex-icon"),
    ("AZLogic Solutions", "Chief Operating Officer", "/assets/experience/azlogic-icon"),
    ("TensorGo", "Product Designer", "/assets/experience/tensorgo-icon"),
    ("Mee24 News", "Product Designer", "/assets/experience/mee24news-icon"),
    ("MeeBuddy", ("UX Designer", "Chief Operating Officer"), "/assets/experience/meebuddy-icon"),
]
LI_ICON = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="currentColor" d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.14 1.45-2.14 2.94v5.67H9.34V9h3.42v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28ZM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13ZM7.12 20.45H3.56V9h3.56v11.45ZM22.22 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0Z"/></svg>')


def founder_card():
    roles = "".join(
        f'<li><picture><source srcset="{b}.webp" type="image/webp" /><img src="{b}.png" width="40" height="40" alt="" loading="lazy" decoding="async" /></picture>'
        f'<span>{"".join(f'<span class="fr-role">{html.escape(x)}</span>' for x in ((r,) if isinstance(r, str) else r))}<span class="fr-co">{html.escape(c)}</span></span></li>'
        for c, r, b in FOUNDER_ROLES)
    return ('<aside class="person-card on-dark founder-card" aria-label="Founder">'
            '<picture class="fc-mono"><source srcset="/assets/brand/jp-monogram-gold.webp" type="image/webp" /><img src="/assets/brand/jp-monogram-gold.png" width="178" height="168" alt="" loading="lazy" /></picture>'
            '<p class="founder-name"><a class="fc-li" href="https://www.linkedin.com/in/uxram" target="_blank" rel="noopener noreferrer">Lakshmi Narayana (Ram)'
            f'{LI_ICON}<span class="visually-hidden"> on LinkedIn (opens in a new tab)</span></a></p>'
            '<p class="fc-title">Founder &amp; CEO, JP &amp; Co. Technologies</p>'
            '<p class="fc-edu"><strong>BTech CSE</strong> RGUKT Nuzvid</p>'
            '<hr class="fc-rule" />'
            f'<ul class="fc-roles" role="list" aria-label="Experience">{roles}</ul>'
            '<p class="fc-mail"><a href="mailto:info@jpandcotech.com">info@jpandcotech.com</a></p></aside>')


def about():
    card = founder_card()
    note = [
        "Most small businesses I talk to don’t need more software. They need enquiries answered, invoices chased and customers looked after, without someone spending half the day copying things between WhatsApp, email and Tally.",
        "I’m a product designer with an engineering background, and much of my work has been AI software where people and AI agents work side by side. I started JP &amp; Co. to bring that work to businesses that can’t hire a team to build it.",
        "So we run it for you. A desk is set up inside the tools you already use, we check its work, and anything that needs a decision comes to you. If you’re starting something new, we design and build the system it runs on, and it belongs to you.",
        "If that sounds like your week, write to me. I read every message.",
    ]
    note_html = (f'<section class="section" aria-labelledby="note-title"><div class="container split founder-split">'
                 f'<div class="sticky">{card}</div>'
                 f'<div class="founder-note">{eyebrow("A note from the founder")}<h2 id="note-title">Why JP&nbsp;&amp;&nbsp;Co. exists.</h2>'
                 f'<div class="prose">{"".join(f"<p>{x}</p>" for x in note)}</div>'
                 f'<p class="signature"><span class="sig-name">Lakshmi Narayana (Ram)</span><span class="sig-role">Founder &amp; CEO, JP &amp; Co. Technologies</span></p>'
                 f'</div></div></section>')
    promises = [
        ("You talk to me", "<p>From the first call to the monthly review, you deal with the person who designs and runs your desk.</p>"),
        ("A written quote first", "<p>Setup and the monthly running are quoted in writing before anything starts.</p>"),
        ("Your data stays yours", "<p>Desks work in your own accounts, with only the access they need. Code and automations belong to you.</p>"),
        ("You make the calls", "<p>Anything unusual, costly or uncertain comes to you before it happens.</p>"),
    ]
    promises_html = (f'<section class="section band-dark on-dark" aria-labelledby="promise-title"><div class="container">'
                     f'{section_head("How I work with you.", "Commitments", hid="promise-title")}'
                     f'{card_grid([(h, b, None) for h, b in promises], 4, cls="card-rule")}</div></section>')
    logos = []
    lead_first = [x for x in PRODUCTS if x[0] == 'meebuddy'] + [x for x in PRODUCTS if len(x) > 5 and x[0] != 'meebuddy'] + [x for x in PRODUCTS if len(x) <= 5]
    for pr in lead_first:
        sl, nm = pr[0], pr[1]
        if sl in APP_LOGOS:
            b = f"/assets/clients/{sl}-logo"; h = 22 if 560 / APP_LOGOS[sl] > 5 else 30; w = round(560 * h / APP_LOGOS[sl])
            logos.append(f'<li class="proof-logo{" proof-wide" if h == 22 else ""}"><picture><source srcset="{b}.webp" type="image/webp" /><img src="{b}.png" width="{w}" height="{h}" alt="{html.escape(nm)}" loading="lazy" decoding="async" /></picture></li>')
        elif sl in APP_ICONS:
            b = APP_ICONS[sl]
            logos.append(f'<li class="proof-logo proof-icon"><picture><source srcset="{b}.webp" type="image/webp" /><img src="{b}.png" width="36" height="36" alt="{html.escape(nm)}" loading="lazy" decoding="async" /></picture></li>')
    proof_html = (f'<section class="section" aria-labelledby="proof-title"><div class="container split">'
                  f'<div>{eyebrow("Work so far")}<h2 id="proof-title">Apps we’ve designed and built.</h2>'
                  f'<p class="lead" style="margin-top:20px">Education, news, shopping, health, inventory and careers apps, each owned by the client. We build with AZLogic Solutions, our core technology partner in Mesa, Arizona.</p>'
                  f'<div class="actions" style="margin-top:28px">{btn("See the work", "/work/", "secondary")}</div></div>'
                  f'<ul class="about-logos" role="list">{"".join(logos)}</ul></div></section>')
    rows = [("Company", "JP &amp; Co. Technologies"), ("Based in", "Hyderabad, India"),
            ("Founder", "Lakshmi Narayana (Ram)"),
            ("What we do", '<a class="text-link" href="/services/">Lead, collections and customer desks</a> for small businesses, and <a class="text-link" href="/packages/">new apps and systems</a> for new ones'),
            ("Contact", '<a class="text-link" href="mailto:info@jpandcotech.com">info@jpandcotech.com</a>')]
    facts_html = (f'<section class="section section-alt" aria-labelledby="facts-title"><div class="container split">'
                  f'<div>{eyebrow("At a glance")}<h2 id="facts-title">Company facts</h2></div><dl class="facts">{"".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows)}</dl></div></section>')
    close = {"h2": "Talk to Ram about your business. Thirty minutes, no obligation.",
             "blocks": [("p", "Tell us which tools you use and where work gets stuck. You’ll get a written quote before anything starts."),
                        ("links", [("Book a scoping call", "/contact/"), ("See the desks", "/services/")])]}
    main = (page_hero("About", "Small-business AI, run by the person who builds it.",
                      ["JP & Co. Technologies is a Hyderabad company that runs AI desks for small businesses and builds apps for new ones. It is led by its founder, Lakshmi Narayana (Ram)."])
            + note_html + promises_html + proof_html + facts_html + cta_section(close))
    return doc("about/index.html", "/about/", main)


def contact():
    p = parse("contact")
    direct = p["sections"][0]
    intro = paras(direct["blocks"])[0]
    rows = [
        ("Email", f'<a href="mailto:info@jpandcotech.com">{ICON["mail"]}info@jpandcotech.com</a>'),
        ("Website", f'<a href="https://www.jpandcotech.com/">{ICON["globe"]}www.jpandcotech.com</a>'),
        ("LinkedIn", f'<a href="https://www.linkedin.com/company/jp-co-technologies/" target="_blank" rel="noopener noreferrer">{ICON["linkedin"]}JP &amp; Co. Technologies<span class="visually-hidden"> (opens in a new tab)</span></a>'),
        ("Location", f'<span>{ICON["pin"]}Hyderabad, Telangana, India</span>'),
    ]
    dl = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in rows)
    opts = ('<optgroup label="Desks">' + "".join(f'<option value="{n}">{n}</option>' for _, n, *_ in DESKS) + '<option value="A new app or system">A new app or system</option></optgroup>'
            + '<optgroup label="Packages">' + "".join(f'<option value="{html.escape(k["name"])}">{html.escape(k["name"])}</option>' for k in PACKAGES) + '</optgroup>'
            + '<optgroup label="Services">' + "".join(f'<option value="{html.escape(n)}">{html.escape(n)}</option>' for _, n in SERVICES) + '</optgroup>'
            + '<option value="Something else">Something else</option>')
    def sel(name, label, choices):
        o = "".join(f'<option value="{html.escape(x)}">{html.escape(x)}</option>' for x in choices)
        return (f'<div class="field"><label for="contact-{name}">{label}<span class="opt">(optional)</span></label>'
                f'<select id="contact-{name}" name="{name}"><option value="" selected>Select</option>{o}</select></div>')
    qual = ('<div class="form-row">' + sel("region", "Where are you based?", ["United States or Canada", "United Kingdom", "Europe", "Middle East", "India", "Somewhere else"])
            + sel("timeline", "When do you want to start?", ["Within a month", "In 1 to 3 months", "Later", "Not sure yet"]) + '</div>')
    req = '<span class="req" aria-hidden="true">*</span>'
    form = f"""<div class="form-card">
            {eyebrow("Enquiry")}<h2 id="form-title" style="font-size:clamp(1.75rem,2.6vw,2.25rem);margin-bottom:28px">Tell us about your project</h2>
            <form class="form" data-contact-form data-endpoint="https://script.google.com/macros/s/AKfycbxdpTSaHYemcBLRxAvbVGmW_8usjD32BVrr5jE8A-ooOKffn0WNlXpHwS3hkiSFXtQ_1A/exec" action="https://script.google.com/macros/s/AKfycbxdpTSaHYemcBLRxAvbVGmW_8usjD32BVrr5jE8A-ooOKffn0WNlXpHwS3hkiSFXtQ_1A/exec" method="POST" novalidate aria-labelledby="form-title">
              <p class="form-note" data-required-note>Fields marked <span aria-hidden="true">*</span><span class="visually-hidden">with an asterisk</span> are required.</p>
              <div class="form-row">
                <div class="field"><label for="contact-name">Name{req}</label><input id="contact-name" name="name" type="text" autocomplete="name" required aria-invalid="false" /></div>
                <div class="field"><label for="contact-email">Email{req}</label><input id="contact-email" name="email" type="email" inputmode="email" autocomplete="email" required aria-invalid="false" /></div>
              </div>
              <div class="form-row">
                <div class="field"><label for="contact-business">Business<span class="opt">(optional)</span></label><input id="contact-business" name="business" type="text" autocomplete="organization" /></div>
                <div class="field"><label for="contact-projectType">Project type{req}</label><select id="contact-projectType" name="projectType" required aria-invalid="false"><option value="" selected>Select a project type</option>{opts}</select></div>
              </div>
              {qual}
              <div class="field"><label for="contact-details">Project details{req}</label><p id="contact-details-hint" class="hint">Which tools do you use, which task takes too long, and how often does it happen?</p><textarea id="contact-details" name="details" rows="6" required aria-invalid="false" aria-describedby="contact-details-hint"></textarea></div>
              <div class="honeypot" aria-hidden="true"><label for="contact-hpField">Leave this field empty</label><input id="contact-hpField" name="hpField" type="text" tabindex="-1" autocomplete="off" /></div>
              <p class="form-note"><strong>Privacy: </strong>The details you share are used only to respond to your enquiry. Submissions are emailed to us through Google and are not used for marketing. See our <a href="/privacy/">Privacy Policy</a>.</p>
              <div><button type="submit" class="btn btn-primary"><span class="label">Send enquiry</span>{ARROW}</button></div>
              <div class="status" tabindex="-1" aria-live="polite"></div>
            </form>
          </div>"""
    main = (page_hero("Contact", p["h1"], p["lead"])
            + f'<section class="section section-alt" aria-label="Contact details and enquiry form"><div class="container contact-grid">'
            + f'<div>{eyebrow("Direct")}<h2 style="font-size:clamp(1.75rem,2.6vw,2.25rem)">{inline(direct["h2"])}</h2><p class="muted" style="margin-top:14px">{inline(intro)}</p><dl class="contact-list">{dl}</dl></div>'
            + form + "</div></section>")
    return doc("contact/index.html", "/contact/", main)


def legal(name, path, title, eb="Legal", eff="Effective from 30 November 2026", crumbs=None, active="", after=""):
    p = parse(name)
    toc, body = [], []
    for sec in p["sections"]:
        sid = slug(sec["h2"])
        toc.append(f'<li><a href="#{sid}">{inline(sec["h2"])}</a></li>')
        parts, blocks, i = [], sec["blocks"], 0
        while i < len(blocks):
            k, v = blocks[i]
            if k == "p":
                parts.append(f"<p>{inline(v)}</p>")
            elif k == "ul":
                parts.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in v) + "</ul>")
            elif k == "h3":
                parts.append(f"<h3>{inline(v)}</h3>")
            elif k == "dt":
                parts.append(f"<p><strong>{inline(v)}</strong></p>")
            elif k == "links":
                parts.append("<p>" + " · ".join(f'<a href="{h}">{html.escape(t)}</a>' for t, h in v) + "</p>")
            i += 1
        body.append(f'<section class="legal-section" id="{sid}" aria-labelledby="{sid}-t"><h2 id="{sid}-t">{inline(sec["h2"])}</h2>{"".join(parts)}</section>')
    main = (page_hero(eb, p["h1"], p["lead"], crumbs)
            + f'<section class="section"><div class="container legal">'
            + f'<nav class="toc" aria-label="On this page"><div class="sticky">{eyebrow("On this page")}<ol>{"".join(toc)}</ol><p class="muted" style="margin-top:20px;font-size:.875rem">{eff}</p></div></nav>'
            + f'<div>{"".join(body)}</div></div></section>' + after)
    return doc(path, active, main)


def not_found():
    main = ('<section class="not-found"><div class="container"><p class="eyebrow">Error 404</p><h1>This page could not be found.</h1>'
            '<p>The link may be out of date, or the page may have moved.</p>'
            f'<div class="actions">{btn("Go to the homepage", "/")}{btn("Book a scoping call", "/contact/", "secondary", False)}</div></div></section>')
    return doc("404.html", "", main, "")


# ------------------------------------------------------------------ growth pages (packages, guides)
sys.path.insert(0, str(Path(__file__).resolve().parent))
from growth_content import PACKAGES, ZONES, PKG_FAQ

GUIDES = [
    ("ai-automation-cost", "guide-ai-automation-cost", "How much does AI workflow automation cost in 2026?",
     "Build and running costs for small and mid-sized businesses, what moves the price, and questions to ask a vendor."),
    ("outsource-mvp-india", "guide-outsource-mvp-india", "Outsourcing MVP development to India: a buyer's checklist",
     "Rates, contracts, time zones and warning signs for founders building a first version with a team in India."),
]


def pkg_card(k, full=True):
    items = "".join(f"<li>{inline(x)}</li>" for x in k["includes"]) if full else ""
    body = (f'<p class="pkg-meta"><span>{html.escape(k["time"])}</span></p><p>{inline(k["line"])}</p>'
            + (f'<p class="muted"><strong>For:</strong> {inline(k["for"])}</p><p class="list-title" style="margin-top:20px">What you get</p>'
               f'<ul class="check-list" role="list" style="margin-top:12px">{items}</ul><p class="muted"><strong>Typical uses:</strong> {inline(k["examples"])}</p>'
               + (f'<p class="muted"><a href="{k["guide"][1]}">{html.escape(k["guide"][0])}</a></p>' if k.get("guide") else "") if full else ""))
    link = (("Ask about this package", f"/contact/?package={k['slug']}", f": {k['name']}") if full
            else ("See what’s included", f"/packages/#{k['slug']}", f"in {k['name']}"))
    return k["name"], body, link


def packages_teaser():
    picks = [k for k in PACKAGES if k["slug"] in ("ai-workflow-pilot", "ai-knowledge-assistant", "ux-audit")]
    items = [pkg_card(k, False) for k in picks]
    return (f'<section class="section" aria-labelledby="packages-title"><div class="container">'
            f'{section_head("Fixed-scope packages", "Packages", "Set scope, set timeline and a fixed price agreed before work starts. Built for teams in the US, UK, Europe and the Middle East.", ("See all six packages", "/packages/"), "packages-title")}'
            f'{card_grid(items, 3)}</div></section>')


def packages_page():
    cards = []
    for n, k in enumerate(PACKAGES, 1):
        _, body, link = pkg_card(k)
        meta = f'<p class="pkg-meta"><span>{html.escape(k["time"])}</span></p>'
        body = body.replace(meta, "", 1)
        cards.append(f'<li id="{k["slug"]}"><article class="card"><div class="pkg-head"><h3 class="h3-like">{html.escape(k["name"])}</h3>{meta}</div>{body}'
                     f'<div style="margin-top:auto;padding-top:24px">{btn(link[0], link[1])}</div></article></li>')
    improve = {"ai-workflow-pilot", "ai-knowledge-assistant", "ai-feature-sprint", "ux-audit"}
    a = [c for c, k in zip(cards, PACKAGES) if k["slug"] in improve]
    b = [c for c, k in zip(cards, PACKAGES) if k["slug"] not in improve]
    desk_band = (f'<section class="section" aria-labelledby="pkg-desk"><div class="container"><div class="desk-build">'
                 f'<div><p class="desk-n">Already running a business?</p><h2 id="pkg-desk" class="h3-like" style="color:var(--ivory);margin:6px 0 8px">Most businesses start with a desk, not a project.</h2>'
                 f'<p>A lead, collections or customer desk that we set up and run for you every month.</p></div>'
                 f'<div class="actions">{btn("See the desks", "/services/", "secondary", False)}</div></div></div></section>')
    grid = (f'<section class="section section-alt" aria-labelledby="pkg-new"><div class="container">'
            f'{section_head("Build something new", "", "For a new business, product or major feature. Scoped and priced in writing before any code is written, and the code and accounts are yours.", hid="pkg-new")}'
            f'<ul class="grid grid-2 pkg-grid" role="list">{"".join(b)}</ul></div></section>'
            f'<section class="section" aria-labelledby="pkg-improve"><div class="container">'
            f'{section_head("Fix one thing", "", "A single workflow, feature or product review as a fixed-scope project, when you don’t need a desk running every month.", hid="pkg-improve")}'
            f'<ul class="grid grid-2 pkg-grid" role="list">{"".join(a)}</ul></div></section>')
    how = [("Scoping call", "<p>Thirty minutes to understand the problem, your tools and your data. If a package fits, we say which one.</p>", None),
           ("Written outline", "<p>You get the scope, timeline and fixed price in writing. Nothing starts until you agree to it.</p>", None),
           ("Delivery", "<p>Weekly written updates and something you can review at every step.</p>", None),
           ("Handover", "<p>Code, accounts and documentation are yours, followed by the support period the package includes.</p>", None)]
    how_html = (f'<section class="section section-alt" aria-labelledby="how-title"><div class="container">'
                f'{section_head("How a package works", "Process", hid="how-title")}<div class="steps">{card_grid(how, 4, numbered=True, cls="card-rule")}</div></div></section>')
    zones = [(z, f"<p>{inline(t)}</p>", None) for z, t in ZONES]
    zone_html = (f'<section class="section" aria-labelledby="zones-title"><div class="container">'
                 f'{section_head("Working with teams outside India", "Time zones", "We are in Hyderabad (UTC+5:30). Everything runs remotely, in English.", hid="zones-title")}'
                 f'{card_grid(zones, 3, cls="card-rule")}</div></section>')
    fq = {"h2": "Questions about packages", "blocks": []}
    for q, a in PKG_FAQ:
        fq["blocks"] += [("h3", q), ("p", a)]
    close = {"h2": "Not sure which fits? Tell us the problem and we will suggest one.", "blocks": [("links", [("Book a scoping call", "/contact/"), ("See the desks", "/services/")])]}
    main = (page_hero("Build", "Build something new, or fix one thing.", ["Fixed-scope projects for new apps and systems, AI features and product reviews. Each one has a set scope, a timeline and a price agreed with you in writing before work begins."],
                      ["[Home](https://www.jpandcotech.com/)", "Build"])
            + desk_band + grid + how_html + faq(fq, alt=True) + cta_section(close))
    return doc("packages/index.html", "/packages/", main)


def guides_hub():
    items = [(t, f"<p>{inline(d)}</p>", ("Read the guide", f"/guides/{s}/", f": {t}")) for s, _, t, d in GUIDES]
    main = (page_hero("Guides", "Guides", ["Plain answers for businesses adding AI to the tools they already run, starting with whether a task is worth automating at all."],
                      ["[Home](https://www.jpandcotech.com/)", "Guides"])
            + f'<section class="section" aria-labelledby="guide-list"><div class="container"><h2 id="guide-list" class="visually-hidden">All guides</h2>{card_grid(items, 2)}</div></section>'
            + cta_section({"h2": "Have a question these do not answer? Ask us directly.", "blocks": [("links", [("Book a scoping call", "/contact/")])]}))
    return doc("guides/index.html", "", main)


GUIDE_UPDATED = {"outsource-mvp-india": "14 December 2026"}


def guide_page(s, src, title):
    crumbs = ["[Home](https://www.jpandcotech.com/)", "[Guides](https://www.jpandcotech.com/guides/)", title]
    close = cta_section({"h2": "Want a second opinion on your project? Book a scoping call.", "blocks": [("links", [("Book a scoping call", "/contact/"), ("See the desks", "/services/")])]})
    return legal(src, f"guides/{s}/index.html", title, eb="Guide", eff=f"Updated {GUIDE_UPDATED.get(s, '3 December 2026')} · By Lakshmi Narayana (Ram)", crumbs=crumbs, after=close)


PAGES = {
    "index.html": home,
    "work/index.html": work_page,
    "services/index.html": services_hub,
    "approach/index.html": approach,
    "about/index.html": about,
    "contact/index.html": contact,
    "privacy/index.html": lambda: legal("privacy", "privacy/index.html", "Privacy policy"),
    "terms/index.html": lambda: legal("terms", "terms/index.html", "Terms of service"),
    "404.html": not_found,
    "packages/index.html": packages_page,
    "guides/index.html": guides_hub,
    "checklist/index.html": checklist_page,
}
for n, (s, name) in enumerate(SERVICES, 1):
    PAGES[f"services/{s}/index.html"] = (lambda s=s, n=n, name=name: service_page(s, n, name))
for s, src, t, d in GUIDES:
    PAGES[f"guides/{s}/index.html"] = (lambda s=s, src=src, t=t: guide_page(s, src, t))

def keep_brand_together(page):
    """Stop "JP & Co." from breaking across lines inside headings."""
    def fix(m):
        return m.group(0).replace("JP &amp; Co.", "JP&nbsp;&amp;&nbsp;Co.")
    return re.sub(r"<h[1-3][\s>].*?</h[1-3]>", fix, page, flags=re.S)


if __name__ == "__main__":
    built = {path: keep_brand_together(fn()) for path, fn in PAGES.items()}
    for path, out in built.items():
        (SITE / path).write_text(out, encoding="utf-8")
        print("wrote", path, len(out))
