"""Build the whole website into dist/. Run with: uv run python scripts/build.py"""

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

import landing  # noqa: E402
from profile_app.content import NAME  # noqa: E402


def fix_windows_paths(sources_file: Path) -> int:
    """Use forward slashes in the bundled file names.

    textual-wasm 0.3.0 writes native paths, so a Windows build contains names such as
    "diagnostics\\__init__.py" that Python in the browser cannot import.
    """
    packages = json.loads(sources_file.read_text(encoding="utf-8"))
    changed = sum("\\" in name for files in packages.values() for name in files)
    fixed = {
        package: {name.replace("\\", "/"): data for name, data in files.items()}
        for package, files in packages.items()
    }
    sources_file.write_text(json.dumps(fixed), encoding="utf-8")
    return changed


def fix_slow_shrinking(page: Path) -> None:
    """Let the terminal follow a shrinking window at once.

    The page's grid columns refuse to be narrower than the old terminal, so without this
    textual-wasm 0.3.0 needs many seconds to fit after a phone is rotated.
    """
    html = page.read_text(encoding="utf-8")
    style = (
        "<style>.page, .stage, .terminal-frame { grid-template-columns: minmax(0, 1fr); }"
        " .stage, .terminal-frame, .terminal-mount { min-width: 0; }"
        " html, body, .page, .stage, .terminal-frame { background: #000 !important; }</style>"
    )
    if html.count("</head>") != 1:
        raise RuntimeError("textual-wasm changed its page; review fix_slow_shrinking")
    page.write_text(html.replace("</head>", f"{style}\n</head>"), encoding="utf-8")


def build_terminal() -> None:
    command = [
        sys.executable, "-m", "textual_wasm", "build",
        "profile_app.app:ProfileApp", "profile_app",
        "-o", str(DIST / "terminal"), "--title", NAME,
    ]
    subprocess.run(command, cwd=ROOT, check=True, env={**os.environ, "PYTHONUTF8": "1"})
    changed = fix_windows_paths(DIST / "terminal" / "sources.json")
    fix_slow_shrinking(DIST / "terminal" / "index.html")
    print(f"corrected {changed} Windows path(s)")


def build_landing() -> None:
    for lang, target in (("en", DIST / "index.html"), ("de", DIST / "de" / "index.html")):
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(landing.render(lang), encoding="utf-8")
        print(f"wrote {target.relative_to(ROOT)}")


if __name__ == "__main__":
    build_terminal()
    build_landing()
