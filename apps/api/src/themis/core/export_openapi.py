"""Emit the public contract without opening a database connection."""

import json

from themis.core.config import Settings
from themis.core.main import create_app

if __name__ == "__main__":
    settings = Settings.load(
        "themis_app", {"THEMIS_MODE": "dev", "DB_HOST": "db", "DB_PASSWORD": "not-used"}
    )
    print(json.dumps(create_app(settings).openapi(), ensure_ascii=True, indent=2, sort_keys=True))
