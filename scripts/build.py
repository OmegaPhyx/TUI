"""Build the whole website into dist/. Run with: uv run python scripts/build.py"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from importlib.metadata import files
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]

import landing  # noqa: E402
from profile_app import portrait  # noqa: E402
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


def wanted(name: str) -> bool:
    """Leave out what the profile never imports. Of Pygments' 250 lexers, keep the basics."""
    if name.startswith("pygments/lexers/"):
        return Path(name).stem in ("__init__", "_mapping", "python", "special", "text")
    unused = ("textual/demo/", "textual/tree-sitter/", "textual_wasm/assets/", "textual_wasm/harness/")
    if Path(name).suffix in (".pyd", ".so") or "/sboms/" in name or "__pycache__" in name:
        return False
    return not name.startswith((*unused, ".."))


def bundle_packages(terminal: Path) -> None:
    """Pack every Python file into one archive, already compiled.

    textual-wasm 0.3.0 has each visitor's browser look up, download and compile all packages.
    """
    boot = terminal / "boot.mjs"
    script = boot.read_text(encoding="utf-8")
    begin, end = '  onStatus("booting", `installing', "  // Registered before the entry module"
    if script.count(begin) != 1 or script.count(end) != 1 or "/lib/python3.14/" not in script:
        raise RuntimeError("textual-wasm changed its startup; review bundle_packages")
    before, rest = script.split(begin)
    unpack = """  onStatus("booting", "unpacking the profile…", "packages");
  const bundle = await fetch(new URL("bundle.zip", manifest.sourcesUrl));
  if (!bundle.ok) throw new Error(`bundle.zip: ${bundle.status}`);
  pyodide.unpackArchive(await bundle.arrayBuffer(), "zip", { extractDir: SITE_PACKAGES });

"""
    boot.write_text(before + unpack + end + rest.split(end)[1], encoding="utf-8")

    with tempfile.TemporaryDirectory() as folder:
        stage = Path(folder)
        for requirement in json.loads((terminal / "app.json").read_text("utf-8"))["requirements"]:
            for file in files(requirement.split("==")[0]) or ():
                if wanted(file.as_posix()):
                    target = stage / file
                    target.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(file.locate(), target)
        sources = terminal / "sources.json"
        for package, contents in json.loads(sources.read_text("utf-8")).items():
            for name, item in contents.items():
                if wanted(f"{package}/{name}") and item["encoding"] != "base64":
                    target = stage / package / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_text(item["data"], encoding="utf-8")
        sources.unlink()
        # The browser runs Python 3.14, which only loads files compiled by 3.14.
        subprocess.run(
            ["uv", "run", "--no-project", "--python", "3.14", "python", "-m", "compileall",
             "-b", "-q", "-o", "2", "--invalidation-mode", "unchecked-hash", "-s", folder, folder],
            check=True,
        )
        archive = terminal / "bundle.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as bundle:
            for path in sorted(stage.rglob("*")):
                if path.is_file() and path.suffix != ".py":
                    bundle.write(path, path.relative_to(stage).as_posix())
    print(f"bundled {archive.stat().st_size // 1024} KiB")


def preload_links(terminal: Path) -> str:
    """Let the browser fetch everything at once instead of one step after the other."""
    app = json.loads((terminal / "app.json").read_text("utf-8"))
    runtime = app["pyodideIndexUrl"]
    scripts = [runtime + "pyodide.mjs", runtime + "pyodide.asm.mjs", app["xtermUrl"], app["fitAddonUrl"]]
    data = [runtime + "pyodide.asm.wasm", runtime + "python_stdlib.zip", "bundle.zip"]
    links = [f'<link rel="modulepreload" href="{url}">' for url in scripts]
    links += [f'<link rel="preload" as="fetch" crossorigin href="{url}">' for url in data]
    return "\n".join(links)


def add_touch_controls(page: Path) -> None:
    """Add a loading screen, swiping and on-screen keys, which textual-wasm 0.3.0 lacks."""
    html = page.read_text(encoding="utf-8")
    if html.count("</body>") != 1:
        raise RuntimeError("textual-wasm changed its page; review add_touch_controls")
    controls = (ROOT / "scripts" / "touch.html").read_text(encoding="utf-8")
    controls = controls.replace("{portrait}", landing.portrait_png(portrait.LARGE)).replace("{name}", NAME)
    html = html.replace("initial-scale=1", "initial-scale=1, viewport-fit=cover")
    html = html.replace("<title>", f"{landing.share_tags('en', 'terminal/')}\n{preload_links(page.parent)}\n<title>")
    page.write_text(html.replace("</body>", f"{controls}</body>"), encoding="utf-8")


def build_terminal() -> None:
    command = [
        sys.executable, "-m", "textual_wasm", "build",
        "profile_app.app:ProfileApp", "profile_app",
        "-o", str(DIST / "terminal"), "--title", NAME,
    ]
    subprocess.run(command, cwd=ROOT, check=True, env={**os.environ, "PYTHONUTF8": "1"})
    changed = fix_windows_paths(DIST / "terminal" / "sources.json")
    bundle_packages(DIST / "terminal")
    fix_slow_shrinking(DIST / "terminal" / "index.html")
    add_touch_controls(DIST / "terminal" / "index.html")
    print(f"corrected {changed} Windows path(s)")


def build_landing() -> None:
    for lang, target in (("en", DIST / "index.html"), ("de", DIST / "de" / "index.html")):
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(landing.render(lang), encoding="utf-8")
        print(f"wrote {target.relative_to(ROOT)}")
        shutil.copyfile(ROOT / "scripts" / f"card-{lang}.png", DIST / f"card-{lang}.png")
    for path in ("", "de/", "terminal/"):
        old = DIST / "TUI" / path / "index.html"
        old.parent.mkdir(parents=True, exist_ok=True)
        old.write_text(landing.forward(path), encoding="utf-8")


if __name__ == "__main__":
    build_terminal()
    build_landing()
