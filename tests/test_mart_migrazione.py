"""Regressioni della migrazione MART-first (dashboard e nuovi MART).

Markers: contract, regression.
"""

from __future__ import annotations

from pathlib import Path

import duckdb
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]


def _run_sql(rel: str, columns: list[str], values: str) -> list[dict]:
    con = duckdb.connect(":memory:")
    try:
        con.execute(
            f"CREATE TABLE clean_input AS SELECT * FROM (VALUES {values}) "
            f"AS t({', '.join(columns)})"
        )
        rel_cursor = con.execute((REPO_ROOT / rel).read_text(encoding="utf-8"))
        names = [d[0] for d in rel_cursor.description]
        return [dict(zip(names, row, strict=True)) for row in rel_cursor.fetchall()]
    finally:
        con.close()


@pytest.mark.contract
@pytest.mark.regression
def test_mart_massime_esiti_per_articolo_distinct_e_filtro_costituzione() -> None:
    rows = _run_sql(
        "datasets/massime/sql/mart/mart_massime_esiti_per_articolo.sql",
        ["id_massima", "esito", "parametri"],
        "(1,'illegittimo','[{\"articolo\":\"3\",\"descrizione\":\"Costituzione\"},"
        "{\"articolo\":\"3\",\"descrizione\":\"Costituzione\"},"
        "{\"articolo\":\"117\",\"descrizione\":\"Costituzione\"}]'),"
        "(2,'non_fondata','[{\"articolo\":\"3\",\"descrizione\":\"Costituzione\"}]'),"
        "(3,'illegittimo','[{\"articolo\":\"3\",\"descrizione\":\"legge\"}]')",
    )
    by_key = {(row["parametro_articolo"], row["esito"]): row["n_massime"] for row in rows}
    assert by_key == {(3, "illegittimo"): 1, (3, "non_fondata"): 1, (117, "illegittimo"): 1}


@pytest.mark.contract
@pytest.mark.regression
def test_mart_esiti_copre_tutti_gli_esiti() -> None:
    rows = _run_sql(
        "datasets/massime/sql/mart/mart_esiti.sql",
        ["esito"],
        "(NULL),('illegittimo'),('illegittimo'),('misto'),('inammissibile'),"
        "('non_fondata'),('manifestamente_infondata'),('altro')",
    )
    assert {row["esito"]: row["n_massime"] for row in rows} == {
        "illegittimo": 2,
        "misto": 1,
        "inammissibile": 1,
        "non_fondata": 1,
        "manifestamente_infondata": 1,
        "altro": 1,
        None: 1,
    }


@pytest.mark.contract
@pytest.mark.regression
def test_mart_sentenze_complete_sintesi_conta_pronunce_distinte() -> None:
    rows = _run_sql(
        "compose/sentenze-complete/sql/mart/mart_sentenze_complete_sintesi.sql",
        ["anno_pronuncia", "numero_pronuncia", "relatore_pronuncia", "esito"],
        "(2020,1,'A','illegittimo'),(2020,1,'A','illegittimo'),"
        "(2020,1,'A','misto'),(2021,2,'B','non_fondata')",
    )
    assert rows == [
        {
            "n_righe": 4,
            "n_sentenze": 2,
            "n_relatori": 2,
            "n_sentenze_illegittime": 1,
            "n_massime_illegittime": 2,
        }
    ]


@pytest.mark.contract
@pytest.mark.regression
def test_clean_giudici_normalizza_corte_dei_conti() -> None:
    sql = (REPO_ROOT / "datasets/giudici/sql/clean.sql").read_text(encoding="utf-8")
    con = duckdb.connect(":memory:")
    try:
        con.execute(
            "CREATE OR REPLACE MACRO normalize_string(val) AS "
            "NULLIF(TRIM(val::VARCHAR), '')"
        )
        con.execute(
            "CREATE TABLE raw_input (nome_cognome VARCHAR, cognome VARCHAR, nome VARCHAR, "
            "titolo VARCHAR, eletto_da VARCHAR, data_nomina VARCHAR, data_giuramento VARCHAR, "
            "data_cessazione VARCHAR, nota_biografica VARCHAR)"
        )
        con.execute(
            "INSERT INTO raw_input VALUES "
            "('A','A','N','Giudice','Corte dei conti','01/01/2000',NULL,NULL,NULL),"
            "('B','B','N','Giudice','Corte dei Conti','01/01/2001',NULL,NULL,NULL)"
        )
        rows = con.execute(sql).fetchall()
    finally:
        con.close()
    assert {row[4] for row in rows} == {"Corte dei Conti"}
