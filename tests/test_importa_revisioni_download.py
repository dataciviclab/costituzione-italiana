"""Contratto del download di `importa-revisioni`: streaming e status.

Il corpus scarica la clean `normativa` (~177 MB) e i markdown del corpus. Il
download deve scrivere a chunk (`stream=True` + `iter_content`): con
`response.content` finiva tutto in memoria. Il test non tocca la rete.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from types import ModuleType

import pytest

pytestmark = pytest.mark.adapter

SCRIPT = Path(__file__).resolve().parents[1] / "datasets" / "scripts" / "importa-revisioni.py"


def _load_module(path: Path, name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def modulo() -> ModuleType:
    return _load_module(SCRIPT, "importa_revisioni")


def test_download_scrive_a_chunk(modulo, tmp_path):
    destinazione = tmp_path / "x.parquet"
    visti = {}

    class _Resp:
        ok = True

        def iter_content(self, chunk_size):
            visti["chunk_size"] = chunk_size
            yield b"PAR1"
            yield b"resto"

    class _Result:
        is_ok = True
        response = _Resp()

    class _Http:
        def get(self, url, **kwargs):
            visti["url"] = url
            visti.update(kwargs)
            return _Result()

    modulo._download(_Http(), "https://example.test/x.parquet", destinazione)

    assert destinazione.read_bytes() == b"PAR1resto"
    assert visti["stream"] is True
    assert visti["chunk_size"] == modulo._DOWNLOAD_CHUNK


def test_download_status_non_ok_solleva(modulo, tmp_path):
    class _Resp:
        ok = False
        status_code = 404

    class _Result:
        is_ok = True
        response = _Resp()

    class _Http:
        def get(self, url, **kwargs):
            return _Result()

    destinazione = tmp_path / "x.parquet"
    with pytest.raises(OSError, match="404"):
        modulo._download(_Http(), "https://example.test/x.parquet", destinazione)
    assert not destinazione.exists()
