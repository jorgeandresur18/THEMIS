"""Start the private research panel (053, ADR-0035, Proposed): ``python -m themis.admin``."""

import logging

import uvicorn

from .app import create_app
from .settings import AdminSettings

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    settings = AdminSettings.load()
    # Bound to every interface of its own container only; compose publishes the port on
    # 127.0.0.1 of the server (compose.admin.yaml). No access log (R-H6-3).
    uvicorn.run(
        create_app(settings),
        host="0.0.0.0",  # noqa: S104
        port=settings.port,
        access_log=False,
        proxy_headers=False,
        server_header=False,
    )
