from contextlib import nullcontext
from unittest.mock import Mock
from uuid import uuid4

import pytest
from sqlalchemy import Engine

from themis.dike.evidence import execute
from themis.dike.lifecycle.journal import Journal, Store, Unavailable


@pytest.mark.parametrize("phase", ["backup", "restore"])
def test_evidence_execution_does_not_connect_when_gate_is_closed(phase: str) -> None:
    engine = Mock(spec=Engine)
    store = Mock(spec=Store)
    store.lock.return_value = nullcontext()
    store.read.return_value = Journal.model_validate(
        {"profile": "dev", "identity": uuid4(), "epoch": uuid4(), "phase": phase}
    )

    with pytest.raises(Unavailable):
        execute(engine, store, uuid4())

    store.lock.assert_called_once_with(exclusive=False)
    engine.begin.assert_not_called()
