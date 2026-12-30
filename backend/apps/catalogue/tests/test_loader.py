from pathlib import Path

import pytest
from django.conf import settings

from apps.catalogue.loader import CatalogueError, load

FINDINGS = """
version: "t"
status: {status}
findings:
  - {{id: a, name: "A", importance: {importance}, applies_to: [demo]}}
  - {{id: b, name: "B", importance: non_important, applies_to: [demo]}}
"""
INDICATIONS = """
version: "t"
status: {status}
indications:
  - {{id: i, name: "I", relevant_findings: [{relevant}]}}
"""


def write(directory: Path, *, status: str = "frozen", importance: str = "important", relevant: str = "a") -> Path:
    (directory / "findings_v1.yaml").write_text(FINDINGS.format(status=status, importance=importance))
    (directory / "indications_v1.yaml").write_text(INDICATIONS.format(status=status, relevant=relevant))
    return directory


def test_valid_frozen_catalogue_loads(tmp_path: Path) -> None:
    catalogue = load(write(tmp_path))
    assert catalogue.frozen
    assert [f.id for f in catalogue.findings] == ["a", "b"]
    assert catalogue.version == "ft-it"


def test_frozen_list_cannot_have_unassigned_importance(tmp_path: Path) -> None:
    with pytest.raises(CatalogueError, match="unassigned"):
        load(write(tmp_path, importance="unassigned"))


def test_draft_list_may_have_unassigned_importance(tmp_path: Path) -> None:
    catalogue = load(write(tmp_path, status="draft", importance="unassigned"))
    assert not catalogue.frozen


def test_indication_must_point_at_known_findings(tmp_path: Path) -> None:
    with pytest.raises(CatalogueError, match="unknown findings"):
        load(write(tmp_path, relevant="zzz"))


def test_duplicate_finding_ids_are_refused(tmp_path: Path) -> None:
    write(tmp_path)
    (tmp_path / "findings_v1.yaml").write_text(
        'version: "t"\nstatus: draft\nfindings:\n'
        '  - {id: a, name: "A", importance: important, applies_to: [demo]}\n'
        '  - {id: a, name: "A again", importance: important, applies_to: [demo]}\n'
    )
    with pytest.raises(CatalogueError, match="duplicate"):
        load(tmp_path)


def test_the_real_catalogue_is_valid_and_still_a_draft() -> None:
    """Reads must stay blocked until the supervisor has tagged and frozen the real list."""
    catalogue = load(settings.REPO_ROOT / "catalogue")
    slugs = ("ct-rate", "bimcv-r", "lidc-idri")
    per_dataset = {slug: sum(slug in f.applies_to for f in catalogue.findings) for slug in slugs}
    assert per_dataset == {"ct-rate": 18, "bimcv-r": 13, "lidc-idri": 3}
    assert not catalogue.frozen
