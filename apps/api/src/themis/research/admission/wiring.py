"""Build the channel A service for the shared API process; the only entry used by core."""

from __future__ import annotations

import hashlib
import hmac
from collections.abc import Callable, Mapping
from dataclasses import replace

from ..domain.catalog import Catalog, catalog_from_dpa
from ..domain.instrument import DPA_CATALOG_FILE, DPA_CATALOG_SHA256, DPA_CATALOG_VERSION
from ..domain.inventory import REAL_CHECK_CATALOG_VERSION
from ..domain.profile import REAL_CHECK
from ..lifecycle.inventory_manifest import load_inventory_manifest
from ..storage.postgres import PostgresSubmissionStorage
from ..storage.submissions import DEFAULT_CATALOGS
from .service import FormService
from .settings import FormSettings


def _catalogs(settings: FormSettings) -> Mapping[str, Catalog]:
    """029 (ADR-0031): with a custody folder, add the external DPA 2026 catalogue, whose bytes
    must reproduce the pinned SHA-256. Without it S1 v0.2 cannot be validated: fail closed.

    ADR-0033: a real profile validates with the same file under the code of its own catalogue
    and never with the synthetic catalogues."""
    if settings.catalog_dir is None:
        return {} if settings.profile.real else DEFAULT_CATALOGS
    payload = (settings.catalog_dir / DPA_CATALOG_FILE).read_bytes()
    if not hmac.compare_digest(hashlib.sha256(payload).hexdigest(), DPA_CATALOG_SHA256):
        raise ValueError("El catálogo DPA no coincide con su huella anclada")
    if settings.profile == REAL_CHECK:
        # The custody file names its own code; the twin registers the same units under its own.
        dpa = catalog_from_dpa(payload, DPA_CATALOG_VERSION)
        return {
            REAL_CHECK_CATALOG_VERSION: replace(dpa, catalog_version=REAL_CHECK_CATALOG_VERSION)
        }
    if settings.profile.real:
        # Production: the code of the frozen catalogue arrives with the frozen versions (B-6).
        return {}
    return {**DEFAULT_CATALOGS, DPA_CATALOG_VERSION: catalog_from_dpa(payload, DPA_CATALOG_VERSION)}


def build_form(environ: Mapping[str, str]) -> tuple[FormService | None, Callable[[], None]]:
    """``(None, no-op)`` when not configured. Raises ``ValueError`` or ``OSError`` otherwise."""
    settings = FormSettings.load(environ)
    if settings is None:
        return None, lambda: None
    pinned, _ = load_inventory_manifest(settings.anchors, profile=settings.profile)
    catalogs = _catalogs(settings)
    storage = PostgresSubmissionStorage.disposable(settings.password, settings.profile)
    service = FormService(
        storage,
        storage.anchored_versions(pinned),
        settings.campaign,
        code_key=settings.code_key,
        instrument=settings.instrument,
        catalogs=catalogs,
        org_key=settings.org_key,
        catalog_dir=settings.catalog_dir,
        profile=settings.profile,
    )
    return service, storage.close
