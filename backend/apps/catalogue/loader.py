"""Reads and checks the findings list and the indication map from catalogue/*.yaml."""

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml

IMPORTANCE = {"important", "non_important", "unassigned"}
STATUS = {"draft", "frozen"}


class CatalogueError(ValueError):
    """The catalogue files are not valid. This is a setup problem, so it raises."""


@dataclass(frozen=True)
class Finding:
    id: str
    name: str
    importance: str
    applies_to: tuple[str, ...]


@dataclass(frozen=True)
class Indication:
    id: str
    name: str
    relevant_findings: tuple[str, ...]


@dataclass(frozen=True)
class Catalogue:
    version: str
    frozen: bool
    findings: tuple[Finding, ...]
    indications: tuple[Indication, ...]


def _read(path: Path) -> dict[str, Any]:
    data = yaml.safe_load(path.read_text())
    if not isinstance(data, dict):
        raise CatalogueError(f"{path.name}: expected a mapping at the top level")
    if data.get("status") not in STATUS:
        raise CatalogueError(f"{path.name}: status must be one of {sorted(STATUS)}")
    return data


def load(directory: Path) -> Catalogue:
    findings_file = _read(directory / "findings_v1.yaml")
    indications_file = _read(directory / "indications_v1.yaml")
    frozen = findings_file["status"] == "frozen" and indications_file["status"] == "frozen"

    findings: list[Finding] = []
    seen: set[str] = set()
    for raw in findings_file.get("findings", []):
        finding = Finding(raw["id"], raw["name"], raw["importance"], tuple(raw["applies_to"]))
        if finding.id in seen:
            raise CatalogueError(f"duplicate finding id: {finding.id}")
        if finding.importance not in IMPORTANCE:
            raise CatalogueError(f"{finding.id}: importance must be one of {sorted(IMPORTANCE)}")
        if not finding.applies_to:
            raise CatalogueError(f"{finding.id}: applies_to is empty")
        if frozen and finding.importance == "unassigned":
            raise CatalogueError(f"{finding.id}: a frozen list cannot have unassigned importance")
        seen.add(finding.id)
        findings.append(finding)

    indications: list[Indication] = []
    for raw in indications_file.get("indications") or []:
        indication = Indication(raw["id"], raw["name"], tuple(raw["relevant_findings"]))
        unknown = [f for f in indication.relevant_findings if f not in seen]
        if unknown:
            raise CatalogueError(f"indication {indication.id}: unknown findings {unknown}")
        indications.append(indication)

    version = f"f{findings_file['version']}-i{indications_file['version']}"
    return Catalogue(version, frozen, tuple(findings), tuple(indications))
