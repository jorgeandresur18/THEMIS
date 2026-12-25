"""Build the channel A service for the shared API process; the only entry used by core."""

from __future__ import annotations

from collections.abc import Callable, Mapping

from ..lifecycle.inventory_manifest import load_inventory_manifest
from ..storage.postgres import PostgresSubmissionStorage
from .service import FormService
from .settings import FormSettings


def build_form(environ: Mapping[str, str]) -> tuple[FormService | None, Callable[[], None]]:
    """``(None, no-op)`` when not configured. Raises ``ValueError`` or ``OSError`` otherwise."""
    settings = FormSettings.load(environ)
    if settings is None:
        return None, lambda: None
    pinned, _ = load_inventory_manifest(settings.anchors)
    storage = PostgresSubmissionStorage.disposable(settings.password)
    service = FormService(
        storage,
        storage.anchored_versions(pinned),
        settings.campaign,
        code_key=settings.code_key,
        instrument=settings.instrument,
    )
    return service, storage.close
