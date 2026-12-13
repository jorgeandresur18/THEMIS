import os
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Literal

from sqlalchemy import URL

Role = Literal["themis_app", "themis_migrator"]
Mode = Literal["dev", "demo"]


@dataclass(frozen=True)
class Settings:
    mode: Mode
    database_url: URL

    @classmethod
    def load(cls, role: Role, environ: Mapping[str, str] = os.environ) -> "Settings":
        match environ.get("THEMIS_MODE"):
            case "dev":
                mode: Mode = "dev"
            case "demo":
                mode = "demo"
            case _:
                raise ValueError("THEMIS_MODE must be dev or demo")

        host = environ.get("DB_HOST")
        password = environ.get("DB_PASSWORD")
        if host not in {"db"} or not password:
            raise ValueError("A local Compose DB_HOST and DB_PASSWORD are required")

        return cls(
            mode,
            URL.create(
                "postgresql+psycopg",
                username=role,
                password=password,
                host=host,
                port=5432,
                database=f"themis_{mode}",
            ),
        )
