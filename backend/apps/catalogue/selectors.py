from functools import lru_cache
from pathlib import Path

from django.conf import settings

from .loader import Catalogue, Finding, load


@lru_cache(maxsize=1)
def _cached(directory: str) -> Catalogue:
    return load(Path(directory))


def get_catalogue() -> Catalogue:
    return _cached(str(settings.CATALOGUE_DIR))


def clear_cache() -> None:
    _cached.cache_clear()


def findings_for_dataset(dataset_slug: str) -> list[Finding]:
    return [f for f in get_catalogue().findings if dataset_slug in f.applies_to]


def finding_by_id(finding_id: str) -> Finding | None:
    return next((f for f in get_catalogue().findings if f.id == finding_id), None)
