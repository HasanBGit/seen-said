"""Architecture rules that import-linter cannot express. See docs/decisions/ADR-001-modular-monolith.md."""

import ast
from pathlib import Path

from django.urls import URLPattern, URLResolver, get_resolver

APPS = Path(__file__).resolve().parents[2] / "apps"
SHARED = {"common"}


def python_files() -> list[Path]:
    return [p for p in APPS.rglob("*.py") if "migrations" not in p.parts]


def violations() -> list[str]:
    found = []
    for path in python_files():
        own = path.relative_to(APPS).parts[0]
        for node in ast.walk(ast.parse(path.read_text())):
            names: list[tuple[str, list[str]]] = []
            if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("apps."):
                names.append((node.module, [a.name for a in node.names]))
            elif isinstance(node, ast.Import):
                names += [(a.name, []) for a in node.names if a.name.startswith("apps.")]
            for module, imported in names:
                parts = module.split(".")
                other = parts[1]
                if other == own or other in SHARED:
                    continue
                if len(parts) == 2 and imported and all(n == "public" for n in imported):
                    continue
                if len(parts) >= 3 and parts[2] == "public":
                    continue
                found.append(f"{path.relative_to(APPS.parent)}: imports {module} ({', '.join(imported)})")
    return found


def test_modules_only_import_each_others_public_part() -> None:
    assert violations() == []


def api_views() -> list[type]:
    views = []

    def walk(patterns: list) -> None:
        for p in patterns:
            if isinstance(p, URLResolver):
                walk(p.url_patterns)
            elif isinstance(p, URLPattern):
                cls = getattr(p.callback, "cls", None)
                if cls is not None:
                    views.append(cls)

    walk(get_resolver().url_patterns)
    return views


def test_every_api_view_names_its_permission_classes() -> None:
    views = api_views()
    assert len(views) >= 8
    missing = [v.__qualname__ for v in views if "permission_classes" not in vars(v)]
    assert missing == []


def test_the_reader_side_never_imports_the_report_side() -> None:
    """Also enforced by import-linter. This catches the plain-text case in one readable place."""
    reader_side = {"reads", "studies", "assignments", "catalogue", "accounts"}
    bad = []
    for path in python_files():
        if path.relative_to(APPS).parts[0] not in reader_side:
            continue
        if "apps.reference" in path.read_text():
            bad.append(str(path.relative_to(APPS.parent)))
    assert bad == []
