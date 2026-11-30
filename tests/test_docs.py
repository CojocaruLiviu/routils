import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_api_docs_are_up_to_date():
    gen = runpy.run_path(str(ROOT / "scripts" / "gen_docs.py"))
    current = (ROOT / "docs" / "API.md").read_text(encoding="utf-8")
    assert current == gen["render"](), "docs/API.md is stale: run python scripts/gen_docs.py"


def test_every_module_is_documented():
    text = (ROOT / "docs" / "API.md").read_text(encoding="utf-8")
    modules = sorted(p.stem for p in (ROOT / "src" / "routils").glob("[!_]*.py"))
    for name in modules:
        assert f"## routils.{name}\n" in text, name
