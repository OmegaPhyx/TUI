import json
import runpy
from pathlib import Path

BUILD = runpy.run_path(str(Path(__file__).parent.parent / "scripts" / "build.py"))


def test_windows_paths_become_forward_slashes(tmp_path):
    sources = tmp_path / "sources.json"
    entry = {"encoding": "utf-8", "data": "a\\b"}
    sources.write_text(json.dumps({"pkg": {"cli\\__init__.py": entry, "app.py": entry}}))
    assert BUILD["fix_windows_paths"](sources) == 1
    assert json.loads(sources.read_text()) == {"pkg": {"cli/__init__.py": entry, "app.py": entry}}
