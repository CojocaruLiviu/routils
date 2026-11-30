"""Generate docs/API.md from the module and function docstrings.

    python scripts/gen_docs.py          # rewrite docs/API.md
    python scripts/gen_docs.py --check  # exit 1 if docs/API.md is out of date
"""

import importlib
import inspect
import pkgutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

import routils  # noqa: E402

OUT = ROOT / "docs" / "API.md"


def render() -> str:
    lines = [
        "# routils API reference",
        "",
        "Generated from the docstrings by `scripts/gen_docs.py`; do not edit by hand.",
        "",
    ]
    names = sorted(m.name for m in pkgutil.iter_modules(routils.__path__) if not m.name.startswith("_"))
    lines += [f"- [`routils.{n}`](#routils{n})" for n in names]
    for name in names:
        module = importlib.import_module(f"routils.{name}")
        lines += ["", f"## routils.{name}", "", inspect.cleandoc(module.__doc__ or "").strip()]
        for fname, func in inspect.getmembers(module, inspect.isfunction):
            if fname.startswith("_") or func.__module__ != module.__name__:
                continue
            sig = str(inspect.signature(func))
            lines += ["", f"### `{fname}{sig}`", "", inspect.cleandoc(func.__doc__ or "").strip()]
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    text = render()
    if "--check" in sys.argv:
        if OUT.read_text(encoding="utf-8") != text:
            print("docs/API.md is out of date: run python scripts/gen_docs.py")
            return 1
        return 0
    OUT.write_text(text, encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
