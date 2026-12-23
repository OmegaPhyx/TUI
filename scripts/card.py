"""Draw the picture shown when someone shares a link to the site. Needs Microsoft Edge."""

import os
import subprocess
import sys
import tempfile
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from profile_app.content import NAME, SITE  # noqa: E402

EDGE = Path(os.environ.get("ProgramFiles(x86)", "")) / "Microsoft/Edge/Application/msedge.exe"
LINES = {
    "en": ("Computer science graduate in Heidelberg", "Looking for a team where I can build something meaningful."),
    "de": ("Informatik-Absolvent in Heidelberg", "Ich suche ein Team, in dem ich etwas Sinnvolles aufbauen kann."),
}
PAGE = """<!doctype html><meta charset="utf-8"><style>
* {{ box-sizing:border-box; margin:0; }}
body {{ width:1200px; height:630px; padding:72px 80px; background:#000; color:#f0f0f0; overflow:hidden;
  display:flex; flex-direction:column; font:32px/1.4 "Cascadia Mono",Consolas,monospace; }}
.prompt {{ color:#a0a0a0; }} b {{ color:#5fd7d7; font-weight:400; }}
h1 {{ margin:28px 0 32px; color:#5fd7d7; font-size:116px; line-height:1.1; letter-spacing:-3px; }}
.role {{ font-size:40px; font-weight:700; }}
.goal {{ margin-top:14px; font-size:28px; color:#c8c8c8; }}
.site {{ margin-top:auto; padding-top:28px; border-top:2px solid #333; color:#5fd7d7; }}
</style><p class="prompt"><b>&gt;</b> whoami</p><h1>{name}</h1>
<p class="role">{role}</p><p class="goal">{goal}</p><p class="site">{site}</p>"""

for lang, (role, goal) in LINES.items():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        page = Path(folder) / "card.html"
        site = SITE.removeprefix("https://").rstrip("/")
        page.write_text(PAGE.format(name=e(NAME), role=e(role), goal=e(goal), site=site), encoding="utf-8")
        subprocess.run(
            [str(EDGE), "--headless", "--disable-gpu", "--hide-scrollbars", "--window-size=1200,630",
             "--force-device-scale-factor=1", f"--user-data-dir={folder}/edge",
             f"--screenshot={ROOT / 'scripts' / f'card-{lang}.png'}", page.as_uri()],
            check=True, capture_output=True, timeout=60,
        )
