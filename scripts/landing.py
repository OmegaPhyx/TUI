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
article { margin-bottom:32px; } article:last-child { margin-bottom:0; }
article p { margin:6px 0; } .meta { margin:2px 0 8px; }
ul { margin:8px 0; padding-left:20px; } li { margin:4px 0; } li::marker { color:var(--accent); }
section > h3 { margin:28px 0 4px; }
footer { padding-bottom:56px; }
@media (max-width:560px) { header { padding-top:48px; }
  .skills { grid-template-columns:1fr; gap:0; } .skills dd { margin-bottom:12px; } }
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


def entry(job: Job) -> str:
    return (
        f"<article><h3>{e(job.role)}</h3>"
        f'<p class="meta">{e(job.employer)}<br>{e(job.period)}</p>{bullets(job.points)}</article>'
    )


def render(lang: str) -> str:
    """Return the full page. English is served from the root, German from de/."""
    profile = PROFILES[lang]
    ui = profile.ui
    root, other, other_href = ("", "de", "de/") if lang == "en" else ("../", "en", "../")

    projects = "".join(
        f'<article><h3>{e(p.name)}</h3><p class="meta">{e(p.period)}</p><p>{e(p.summary)}</p>'
        f'{bullets(p.points)}<p class="tags">{e(" · ".join(p.tags))}</p>'
        + (f'<p><a href="{e(p.url)}">{e(ui["open"])}</a></p>' if p.url else "")
        + "</article>"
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
        "contact": f"<p>{e(profile.contact)}</p><dl>{links}</dl>",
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
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(content.NAME)}</title>
<meta name="description" content="{e(profile.pitch)}">
<meta property="og:title" content="{e(content.NAME)}">
<meta property="og:description" content="{e(profile.pitch)}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Crect width='16' height='16' rx='3' fill='%23000'/%3E%3Cpath d='M3 5l3 3-3 3M8 11h5' stroke='%235fd7d7' stroke-width='2' fill='none'/%3E%3C/svg%3E">
<style>{STYLE}</style>
</head>
<body>
<a class="skip" href="#content">{e(ui["skip"])}</a>
<nav>{menu}<a class="lang" href="{other_href}" lang="{other}" hreflang="{other}">{e(ui["language"])}</a></nav>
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
</body>
</html>
"""
