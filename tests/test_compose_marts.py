"""Contratti dei compose citazioni-legislative e revisioni (mart IC)."""

from __future__ import annotations

from datetime import date
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]

_MACRO = "CREATE OR REPLACE MACRO normalize_string(val) AS NULLIF(TRIM(val::VARCHAR), '')"


def _cfg(rel: str) -> dict:
    return yaml.safe_load((REPO_ROOT / rel).read_text(encoding="utf-8"))


def test_citazioni_config_legge_mart_ic():
    cfg = _cfg("compose/citazioni-legislative/dataset.yml")
    assert cfg["dataset"]["name"] == "citazioni_costituzionali"
    assert cfg["raw"] == {"enabled": False}
    support = cfg["support"]
    assert len(support) == 1
    s = support[0]
    assert (s["type"], s["repo"], s["slug"], s["layer"], s["table"], s["years"]) == (
        "external", "italia-corpus", "riferimenti", "mart",
        "mart_citazioni_costituzionali", [2026],
    )
    assert cfg["mart"]["tables"][0]["name"] == "mart_citazioni_per_articolo"


def test_revisioni_config_legge_mart_ic():
    cfg = _cfg("compose/revisioni/dataset.yml")
    assert cfg["dataset"]["name"] == "revisioni_costituzionali_per_articolo"
    assert cfg["dataset"]["time_coverage"] == {"start_year": 1947, "end_year": 2026}
    assert cfg["raw"] == {"enabled": False}
    support = cfg["support"]
    assert len(support) == 1
    s = support[0]
    assert (s["type"], s["repo"], s["slug"], s["layer"], s["table"], s["years"]) == (
        "external", "italia-corpus", "revisioni_costituzionali", "mart",
        "mart_revisioni_costituzionali", [2026],
    )
    assert cfg["mart"]["tables"][0]["name"] == "mart_revisioni_per_articolo"


def test_citazioni_clean_e_mart_da_mart_ic(tmp_path):
    src = tmp_path / "mart_citazioni_costituzionali.parquet"
    table = pa.table(
        {
            "fonte_filename": [
                "Leggi/2020-01-02_20G00001_V0.md",
                "Leggi/2020-01-02_20G00001_V0.md",
                "Decreti/2021-01-02_21G00002_V0.md",
            ],
            "fonte_collezione": ["Leggi", "Leggi", "Decreti"],
            "fonte_anno": [2020, 2020, 2021],
            "fonte_tipo": ["LEGGE", "LEGGE", "DECRETO LEGISLATIVO"],
            "articolo": [117, 3, 117],
            "contesto": ["Visto l'art. 117", "Visto l'art. 3", "Visto l'art. 117"],
            "peso": [2, 1, 1],
        }
    )
    pq.write_table(table, src)

    con = duckdb.connect()
    con.execute(_MACRO)
    clean_sql = (
        REPO_ROOT / "compose/citazioni-legislative/sql/clean.sql"
    ).read_text(encoding="utf-8").replace(
        "{support.citazioni.mart.mart_citazioni_costituzionali}", src.as_posix()
    )
    clean = con.execute(clean_sql).fetchdf()
    assert list(clean.columns) == [
        "fonte_filename", "fonte_collezione", "fonte_anno", "fonte_tipo",
        "articolo", "contesto", "peso",
    ]
    assert len(clean) == 3
    assert set(clean["fonte_collezione"]) == {"Leggi", "Decreti"}

    con.execute("CREATE VIEW clean_input AS SELECT * FROM clean")
    mart_sql = (
        REPO_ROOT / "compose/citazioni-legislative/sql/mart/mart_citazioni_per_articolo.sql"
    ).read_text(encoding="utf-8")
    mart = con.execute(mart_sql).fetchdf()
    by_art = mart.set_index("articolo")
    assert int(by_art.loc[117, "n_citazioni"]) == 3
    assert int(by_art.loc[117, "n_fonti_diverse"]) == 2
    assert int(by_art.loc[3, "n_citazioni"]) == 1


def test_revisioni_clean_e_mart_da_mart_ic(tmp_path):
    src = tmp_path / "mart_revisioni_costituzionali.parquet"
    table = pa.table(
        {
            "urn": [
                "urn:nir:stato:legge.costituzionale:1963-02-09;2",
                "urn:nir:stato:legge.costituzionale:1948-02-26;3",
            ],
            "codice_redazionale": ["063C0002", "048C0003"],
            "data": [date(1963, 2, 9), date(1948, 2, 26)],
            "titolo": [
                "Modificazioni agli articoli 56, 57 e 60.",
                "Statuto speciale per la Sardegna.",
            ],
            "articoli_modificati": pa.array([[56, 57, 60], []], type=pa.list_(pa.int64())),
            "n_articoli": [3, 0],
            "tipo": ["modifica_costituzione", "statuto_speciale"],
        }
    )
    pq.write_table(table, src)

    con = duckdb.connect()
    con.execute(_MACRO)
    clean_sql = (
        REPO_ROOT / "compose/revisioni/sql/clean.sql"
    ).read_text(encoding="utf-8").replace(
        "{support.revisioni.mart.mart_revisioni_costituzionali}", src.as_posix()
    )
    clean = con.execute(clean_sql).fetchdf()
    assert list(clean.columns) == [
        "urn", "codice_redazionale", "data", "titolo",
        "articoli_modificati", "n_articoli", "tipo",
    ]
    assert str(clean.loc[0, "data"])[:10] == "1963-02-09"
    assert list(clean.loc[0, "articoli_modificati"]) == [56, 57, 60]

    con.execute("CREATE VIEW clean_input AS SELECT * FROM clean")
    mart_sql = (
        REPO_ROOT / "compose/revisioni/sql/mart/mart_revisioni_per_articolo.sql"
    ).read_text(encoding="utf-8")
    mart = con.execute(mart_sql).fetchdf()
    assert dict(zip(mart["articolo"], mart["n_modifiche"])) == {56: 1, 57: 1, 60: 1}
