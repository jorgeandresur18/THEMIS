import json
from contextlib import nullcontext
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from themis.core.config import Settings
from themis.core.main import create_app

FIXTURE = Path(__file__).parent / "fixtures" / "atlas-smoke.json"


@pytest.fixture
def settings() -> Settings:
    return Settings.load(
        "themis_app", {"THEMIS_MODE": "dev", "DB_HOST": "db", "DB_PASSWORD": "synthetic"}
    )


@pytest.fixture
def health_only(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("themis.core.lifecycle_gate.verify", MagicMock())
    monkeypatch.setattr("themis.dike.lifecycle.journal.Store.lock", lambda *a, **kw: nullcontext())
    monkeypatch.setattr("themis.dike.lifecycle.journal.Store.read", MagicMock())


def test_health(settings: Settings, health_only: None) -> None:
    scenario = json.loads(FIXTURE.read_text(encoding="utf-8"))
    assert scenario["identity"] == "SYN0000000001"
    assert "SINTÉTICA" in scenario["name"]
    app = create_app(settings)
    with TestClient(app, base_url="http://localhost") as client:
        app.state.engine = MagicMock()
        response = client.get("/v1/health")
        assert response.status_code == 200
        assert response.json() == scenario["health"]
        assert response.headers["cache-control"] == "no-store"
        app.state.engine.connect.assert_called_once()


def test_database_failure_does_not_leak_details(settings: Settings, health_only: None) -> None:
    app = create_app(settings)
    with TestClient(app, base_url="http://localhost") as client:
        engine: Any = MagicMock()
        engine.connect.side_effect = OperationalError(None, None, RuntimeError("secret-marker"))
        app.state.engine = engine
        response = client.get("/v1/health")
        assert response.status_code == 503
        assert response.headers["content-type"] == "application/problem+json"
        assert "secret-marker" not in response.text


def test_untrusted_host_is_rejected(settings: Settings) -> None:
    with TestClient(create_app(settings)) as client:
        assert client.get("/v1/health").status_code == 400


@pytest.mark.parametrize(
    "environ",
    [
        {"THEMIS_MODE": "production", "DB_HOST": "db", "DB_PASSWORD": "synthetic"},
        {"THEMIS_MODE": "dev", "DB_HOST": "external", "DB_PASSWORD": "synthetic"},
        {"THEMIS_MODE": "demo", "DB_HOST": "db"},
    ],
)
def test_invalid_environment_is_rejected(environ: dict[str, str]) -> None:
    with pytest.raises(ValueError):
        Settings.load("themis_app", environ)


def test_demo_database_is_distinct(settings: Settings) -> None:
    demo = Settings.load(
        "themis_migrator", {"THEMIS_MODE": "demo", "DB_HOST": "db", "DB_PASSWORD": "synthetic"}
    )
    assert demo.database_url.database == "themis_demo"
    assert demo.database_url.database != settings.database_url.database
    assert demo.database_url.username == "themis_migrator"
