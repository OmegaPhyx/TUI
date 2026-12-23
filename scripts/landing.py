"""Turn profile_app/content.py into plain HTML pages that work on any device."""

import struct
import zlib
from base64 import b64encode
from html import escape as e

from profile_app import content, portrait
from profile_app.content import PROFILES, Job

STYLE = """
:root { --bg:#000; --text:#f0f0f0; --muted:#a0a0a0; --accent:#5fd7d7; --line:#333; color-scheme:dark; }
* { box-sizing:border-box; }
html { scroll-behavior:smooth; }
@media (prefers-reduced-motion: reduce) { html { scroll-behavior:auto; } }
body { margin:0; background:var(--bg); color:var(--text); overflow-wrap:break-word;
  font:16px/1.65 ui-monospace,"Cascadia Mono",Consolas,Menlo,"DejaVu Sans Mono",monospace; }
a { color:var(--accent); text-underline-offset:3px; }
a:focus-visible { outline:2px solid var(--accent); outline-offset:3px; }
.skip { position:absolute; left:-999px; } .skip:focus { left:16px; top:12px; }
nav, header, main, footer { max-width:1040px; margin:0 auto; padding:0 20px; }
nav { display:flex; flex-wrap:wrap; gap:6px 20px; padding-top:20px; font-size:.9rem; }
nav a { text-decoration:none; padding:4px 0; } nav a:hover { text-decoration:underline; }
.menu { display:flex; flex-wrap:wrap; gap:6px 20px; }
nav .lang { margin-left:auto; }
header { display:flex; flex-wrap:wrap; align-items:center; gap:32px 40px; padding-top:40px; padding-bottom:56px; }
.portrait { width:560px; max-width:100%; height:auto; opacity:.88; }
.intro { flex:1 1 380px; min-width:0; }
.bio { margin:0 0 16px; font-weight:700; } .bio.dim { color:var(--muted); font-weight:400; }
h1 { margin:0 0 16px; color:var(--accent); font-size:clamp(2rem,8vw,3.5rem); line-height:1.1; }
dl { display:grid; grid-template-columns:max-content 1fr; gap:4px 20px; margin:0; }
dt { color:var(--muted); } dd { margin:0; min-width:0; }
.launch { display:inline-block; margin-top:32px; padding:12px 22px; border-radius:6px;
  background:var(--accent); color:#000; font-weight:700; text-decoration:none; }
.launch:hover { filter:brightness(1.1); }
.note, .meta, .tags { color:var(--muted); font-size:.9rem; }
.note { margin:10px 0 0; }
section { padding:36px 0; border-top:1px solid var(--line); }
h2 { margin:0 0 24px; color:var(--accent); font-size:1.3rem; }
h3 { margin:0; font-size:1.05rem; }
summary { display:block; pointer-events:none; } summary::-webkit-details-marker { display:none; }
article { margin-bottom:32px; } article:last-child { margin-bottom:0; }
article p { margin:6px 0; } .meta { margin:2px 0 8px; }
ul { margin:8px 0; padding-left:20px; } li { margin:4px 0; } li::marker { color:var(--accent); }
section > h3 { margin:28px 0 4px; }
footer { padding-bottom:56px; }

/* Phones: a menu under the thumb, a smaller portrait and entries that fold. */
@media (max-width:700px) {
  html { scroll-padding-top:12px; }
  body { padding-bottom:calc(56px + env(safe-area-inset-bottom)); }
  nav { padding-top:12px; }
  nav .lang { padding:10px 0; }
  .menu { position:fixed; z-index:1; left:0; right:0; bottom:0; flex-wrap:nowrap; gap:0;
    justify-content:space-between; padding:0 6px env(safe-area-inset-bottom);
    background:#0b0b0b; border-top:1px solid var(--line); }
  .menu a { flex:1 1 auto; padding:18px 2px; line-height:20px; text-align:center;
    font-size:clamp(.66rem,3.1vw,.85rem); color:var(--muted); box-shadow:inset 0 2px transparent; }
  .menu a[aria-current] { color:var(--accent); box-shadow:inset 0 2px var(--accent); }
  header { display:block; padding-top:4px; padding-bottom:36px; }
  h1 { font-size:clamp(2rem,10vw,3rem); }
  .portrait { display:block; width:100%; height:min(78vw,42vh); object-fit:cover; object-position:50% 22%;
    margin-bottom:24px; }
  .launch { display:block; margin-top:24px; text-align:center; }
  section { padding:28px 0; }
  h2 { margin-bottom:12px; }
  article { margin:0; border-top:1px solid var(--line); }
  h2 + article { border-top:0; }
  summary { position:relative; padding:14px 36px 14px 0; pointer-events:auto; cursor:pointer; }
  summary::after { content:"+"; position:absolute; right:4px; top:10px; color:var(--accent); font-size:1.4rem; }
  [open] > summary::after { content:"−"; }
  summary .meta, summary p { margin-bottom:0; }
  .more { padding-bottom:16px; }
  .plain { padding:14px 0; }
  .skills, .links { grid-template-columns:1fr; gap:0; } .skills dd { margin-bottom:12px; }
  .links dt { font-size:.9rem; }
  .links a { display:block; padding:8px 0 16px; }
}
"""


# Entries are open in the HTML, so nothing is hidden without JavaScript or on paper.
SCRIPT = """
const phone = matchMedia("(max-width:700px)");
const entries = [...document.querySelectorAll("details")];
const fold = () => entries.forEach((entry) => {
  entry.open = !phone.matches || !entry.closest("article").previousElementSibling.matches("article");
  entry.firstElementChild.tabIndex = phone.matches ? 0 : -1;
});
fold();
phone.addEventListener("change", fold);
addEventListener("beforeprint", () => entries.forEach((entry) => { entry.open = true; }));
addEventListener("afterprint", fold);

const sections = [...document.querySelectorAll("section")];
const mark = () => {
  const atEnd = innerHeight + scrollY >= document.documentElement.scrollHeight - 4;
  const here = atEnd ? sections.at(-1)
    : sections.findLast((section) => section.getBoundingClientRect().top < innerHeight / 3);
  for (const link of document.querySelectorAll(".menu a")) {
    if (here && link.hash === "#" + here.id) link.setAttribute("aria-current", "true");
    else link.removeAttribute("aria-current");
  }
};
addEventListener("scroll", mark, { passive: true });
addEventListener("resize", mark);
mark();

// Start downloading the terminal as soon as someone reaches for its button.
const launch = document.querySelector(".launch");
let warmUp = async () => {
  if (navigator.connection?.saveData) return;
  const app = await (await fetch(new URL("app.json", launch.href))).json();
  for (const url of ["pyodide.asm.wasm", "python_stdlib.zip", "pyodide.asm.mjs", "pyodide.mjs"]
    .map((name) => app.pyodideIndexUrl + name).concat(new URL("bundle.zip", launch.href).href)) {
    const link = document.createElement("link");
    Object.assign(link, { rel: "prefetch", href: url, crossOrigin: "anonymous" });
    document.head.append(link);
  }
};
for (const type of ["pointerenter", "touchstart", "focus"]) {
  launch.addEventListener(type, () => { warmUp().catch(() => {}); warmUp = async () => {}; }, { once: true, passive: true });
}
"""


# Bit of each dot in a braille character, by row, left dot first.
BRAILLE_ROWS = ((1, 8), (2, 16), (4, 32), (64, 128))


def portrait_png(art: str, scale: int = 4) -> str:
    """Draw the dots as an image: browser fonts give braille characters uneven widths."""
    rows = b""
    for line in art.splitlines():
        for left, right in BRAILLE_ROWS:
            dots = [bool(ord(char) - 0x2800 & bit) for char in line for bit in (left, right)]
            pixels = "".join(("1" * (scale - 1) if dot else "0" * (scale - 1)) + "0" for dot in dots)
            pixels += "0" * (-len(pixels) % 8)
            data = int(pixels, 2).to_bytes(len(pixels) // 8, "big")
            rows += (b"\0" + data) * (scale - 1) + b"\0" * (len(data) + 1)
    width = len(art.splitlines()[0]) * 2 * scale
    height = len(art.splitlines()) * 4 * scale

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 1, 0, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b"")
    return (
        f'<img class="portrait" width="{width}" height="{height}" alt="{e(content.NAME)}" '
        f'src="data:image/png;base64,{b64encode(png).decode()}">'
    )


def bullets(items: tuple[str, ...]) -> str:
    return f"<ul>{''.join(f'<li>{e(item)}</li>' for item in items)}</ul>" if items else ""


def pairs(rows: tuple[tuple[str, str], ...], css: str = "") -> str:
    body = "".join(f"<dt>{e(label)}</dt><dd>{e(value)}</dd>" for label, value in rows)
    return f'<dl class="{css}">{body}</dl>'


def folding(head: str, more: str) -> str:
    """An entry whose details fold away on phones."""
    if not more:
        return f'<article><div class="plain">{head}</div></article>'
    return (
        f"<article><details open><summary>{head}</summary>"
        f'<div class="more">{more}</div></details></article>'
    )


def entry(job: Job) -> str:
    return folding(
        f'<h3>{e(job.role)}</h3><p class="meta">{e(job.employer)}<br>{e(job.period)}</p>',
        bullets(job.points),
    )


def share_tags(lang: str, path: str) -> str:
    """Describe a page to LinkedIn, WhatsApp and others, which need full addresses."""
    pitch, image = e(PROFILES[lang].pitch), f"{content.SITE}card-{lang}.png"
    return f"""<link rel="canonical" href="{content.SITE}{path}">
<meta name="description" content="{pitch}">
<meta property="og:type" content="website">
<meta property="og:url" content="{content.SITE}{path}">
<meta property="og:title" content="{e(content.NAME)}">
<meta property="og:description" content="{pitch}">
<meta property="og:image" content="{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(content.NAME)}. {pitch}">
<meta name="twitter:card" content="summary_large_image">"""


def forward(path: str) -> str:
    """The site used to live under /TUI/. Send old links to the same page here."""
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>{e(content.NAME)}</title>
<link rel="canonical" href="{content.SITE}{path}">
<meta http-equiv="refresh" content="0; url=/{path}">
<script>location.replace("/{path}" + location.hash);</script>
<a href="/{path}">{e(content.NAME)}</a>
</html>
"""


def render(lang: str) -> str:
    """Return the full page. English is served from the root, German from de/."""
    profile = PROFILES[lang]
    ui = profile.ui
    root, other, other_href = ("", "de", "de/") if lang == "en" else ("../", "en", "../")

    projects = "".join(
        folding(
            f'<h3>{e(p.name)}</h3><p class="meta">{e(p.period)}</p><p>{e(p.summary)}</p>',
            f'{bullets(p.points)}<p class="tags">{e(" · ".join(p.tags))}</p>'
            + (f'<p><a href="{e(p.url)}">{e(ui["open"])}</a></p>' if p.url else ""),
        )
        for p in profile.projects
    )
    links = "".join(
        f'<dt>{e(label)}</dt><dd><a href="{e(url)}">{e(shown)}</a></dd>'
        for _key, label, url, shown in content.LINKS
    )
    sections = {
        "experience": "".join(entry(job) for job in profile.jobs),
        "projects": projects,
        "skills": pairs(profile.skills, "skills"),
        "education": "".join(entry(item) for item in profile.education)
        + f"<h3>{e(ui['certifications'])}</h3>{bullets(profile.certifications)}"
        + f"<h3>{e(ui['languages'])}</h3>{bullets(profile.languages)}",
        "contact": f"<p>{e(profile.contact)}</p><dl class=\"links\">{links}</dl>",
    }
    menu = "".join(f'<a href="#{key}">{e(ui[key])}</a>' for key in sections)
    body = "".join(
        f'<section id="{key}"><h2>{e(ui[key])}</h2>{html}</section>'
        for key, html in sections.items()
    )
    bio = "".join(
        f'<p class="bio{"" if index < 2 else " dim"}">{e(text)}</p>'
        for index, text in enumerate(profile.bio)
    )
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{e(content.NAME)}</title>
{share_tags(lang, "" if lang == "en" else "de/")}
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Crect width='16' height='16' rx='3' fill='%23000'/%3E%3Cpath d='M3 5l3 3-3 3M8 11h5' stroke='%235fd7d7' stroke-width='2' fill='none'/%3E%3C/svg%3E">
<style>{STYLE}</style>
</head>
<body>
<a class="skip" href="#content">{e(ui["skip"])}</a>
<nav><div class="menu">{menu}</div><a class="lang" href="{other_href}" lang="{other}" hreflang="{other}">{e(ui["language"])}</a></nav>
<header>
{portrait_png(portrait.FULL)}
<div class="intro">
<h1>{e(content.NAME)}</h1>
{bio}
<a class="launch" href="{root}terminal/">{e(ui["launch"])}</a>
<p class="note">{e(ui["launch_note"])}</p>
</div>
</header>
<main id="content">{body}</main>
<footer></footer>
<script>{SCRIPT}</script>
</body>
</html>
"""
