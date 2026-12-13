from contextlib import AsyncExitStack
from time import monotonic
from uuid import uuid4

from anyio import sleep
from sqlalchemy import Engine
from sqlalchemy.exc import SQLAlchemyError
from starlette.concurrency import run_in_threadpool
from starlette.requests import Request
from starlette.types import ASGIApp, Receive, Scope, Send

from themis.core.problems import problem
from themis.dike.lifecycle.database import checkpoint, exact
from themis.dike.lifecycle.journal import Busy, Journal, Store, Unavailable


def verify(engine: Engine, journal: Journal) -> None:
    if journal.phase != "open":
        raise Unavailable
    with engine.connect() as db:
        if checkpoint(db) != exact(journal):
            raise Unavailable


class LifecycleGate:
    """Keep the shared gate until the last ASGI send, including during SSR API reads."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        request = Request(scope)
        store: Store = request.app.state.lifecycle_store
        async with AsyncExitStack() as lock:
            try:
                until = monotonic() + 5
                while True:
                    try:
                        lock.enter_context(
                            store.lock(exclusive=request.method == "DELETE", blocking=False)
                        )
                        break
                    except Busy:
                        if monotonic() >= until:
                            raise
                        await sleep(0.02)
                journal = await run_in_threadpool(store.read)
                await run_in_threadpool(verify, request.app.state.engine, journal)
                request.state.lifecycle_journal = journal
            except (Unavailable, SQLAlchemyError):
                request.state.request_id = uuid4()
                response = problem(request, 503, "lifecycle_unavailable", "Servicio no disponible")
                response.headers["Cache-Control"] = "no-store"
                response.headers["X-Request-ID"] = str(request.state.request_id)
                await response(scope, receive, send)
                return
            await self.app(scope, receive, send)
