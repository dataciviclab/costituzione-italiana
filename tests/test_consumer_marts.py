"""Contratti consumer dei mart pronunce/massime (per legal-graph/legal-texts).

I mart separano metadati, payload testo e scheda massima senza costringere i
consumer a leggere/parsare i clean pesanti; i test eseguono le SQL reali su
fixture DuckDB in memoria.
"""

from __future__ import annotations

from pathlib import Path

import duckdb
import pytest
import yaml

pytestmark = pytest.mark.contract

REPO_ROOT = Path(__file__).resolve().parents[1]


def _sql(rel: str) -> str:
    return (REPO_ROOT / rel).read_text(encoding="utf-8")


def _exec(sql: str, columns: list[str], rows: list[tuple]) -> tuple[list[str], list[tuple]]:
    con = duckdb.connect(":memory:")
    try:
        con.execute(
            f"CREATE TABLE clean_input ({', '.join(f'{c} VARCHAR' for c in columns)})"
        )
        if rows:
            con.executemany(
                f"INSERT INTO clean_input VALUES ({', '.join('?' for _ in columns)})",
                rows,
            )
        cursor = con.execute(sql)
        return [d[0] for d in cursor.description], cursor.fetchall()
    finally:
        con.close()


def _pronunce_fixture() -> list[tuple]:
    return [
        ('2025', '2', 'ECLI:IT:COST:2025:2', 'S', 'PRES', 'REL', 'RED',
         '2025-01-02', '2025-01-03', 'epigrafe lunga', 'collegio', 'testo lungo',
         'dispositivo 2'),
        ('2024', '1', 'ECLI:IT:COST:2024:1', 'O', 'PRES', 'REL', 'RED',
         '2024-01-02', '2024-01-03', 'epigrafe lunga', 'collegio', 'testo lungo',
         'dispositivo 1'),
    ]


_PRONUNCE_COLS = [
    'anno_pronuncia', 'numero_pronuncia', 'ecli', 'tipologia_pronuncia',
    'presidente', 'relatore_pronuncia', 'redattore_pronuncia', 'data_decisione',
    'data_deposito', 'epigrafe', 'collegio', 'testo', 'dispositivo',
]


def test_mart_pronunce_metadati_senza_payload_testo() -> None:
    columns, rows = _exec(
        _sql("datasets/pronunce/sql/mart/mart_pronunce.sql"),
        _PRONUNCE_COLS,
        _pronunce_fixture(),
    )

    assert columns == [
        'anno_pronuncia', 'numero_pronuncia', 'ecli', 'tipologia_pronuncia',
        'data_decisione', 'data_deposito', 'presidente', 'relatore_pronuncia',
        'redattore_pronuncia', 'collegio',
    ]
    assert 'testo' not in columns
    assert 'epigrafe' not in columns
    assert 'dispositivo' not in columns
    assert [r[1] for r in rows] == ['1', '2']


def test_mart_pronunce_testi_payload_senza_epigrafe() -> None:
    columns, rows = _exec(
        _sql("datasets/pronunce/sql/mart/mart_pronunce_testi.sql"),
        _PRONUNCE_COLS,
        _pronunce_fixture(),
    )
    assert columns == ['anno_pronuncia', 'numero_pronuncia', 'ecli', 'testo', 'dispositivo']
    assert 'epigrafe' not in columns
    assert [r[1] for r in rows] == ['1', '2']
    assert rows[0][3] == 'testo lungo'


def test_mart_massime_preview_tronca_e_estrae_primo_parametro_norma() -> None:
    lungo = 'x' * 800
    columns, rows = _exec(
        _sql("datasets/massime/sql/mart/mart_massime_preview.sql"),
        [
            'id_massima', 'anno_pronuncia', 'numero_pronuncia',
            'tipologia_pronuncia', 'esito', 'titolo', 'testo', 'parametri', 'norme',
        ],
        [
            (
                '10', '2025', '2', 'S', 'illegittimo', 'Titolo', lungo,
                '[{"codice":"25","descrizione":"Costituzione","articolo":"3","comma":"1"}]',
                ('[{"descrizione":"Legge","numero":"1","data":"2020-01-01",'
                 '"articolo":"5","comma":"2"}]'),
            ),
            ('11', '2024', '1', 'O', 'altro', 'Titolo 2', 'breve', '[]', '[]'),
        ],
    )
    assert columns[0] == 'id_massima'
    assert 'testo' not in columns and 'testo_preview' in columns
    by_id = {r[columns.index('id_massima')]: r for r in rows}
    r10 = by_id['10']
    assert len(r10[columns.index('testo_preview')]) == 600
    assert r10[columns.index('parametro_codice')] == '25'
    assert r10[columns.index('parametro_articolo')] == 3
    assert r10[columns.index('norma_descrizione')] == 'Legge'
    assert r10[columns.index('norma_numero')] == '1'
    r11 = by_id['11']
    assert r11[columns.index('parametro_codice')] is None
    assert r11[columns.index('norma_descrizione')] is None
    assert r11[columns.index('testo_preview')] == 'breve'



def test_mart_relatore_esclude_relatore_nullo() -> None:
    """Un relatore sconosciuto (NULL) resta nel clean/mart_pronunce ma non
    genera una riga nel mart per relatore (chiave non nulla)."""
    con = duckdb.connect(":memory:")
    try:
        con.execute(
            """CREATE TABLE clean_input AS SELECT * FROM (VALUES
                (2026, NULL::VARCHAR, 'S'),
                (2026, NULL::VARCHAR, 'S'),
                (2026, NULL::VARCHAR, 'S'),
                (2026, NULL::VARCHAR, 'S'),
                (2026, NULL::VARCHAR, 'S'),
                (2026, 'ROSSI', 'S'),
                (2026, 'ROSSI', 'S'),
                (2026, 'ROSSI', 'S'),
                (2026, 'ROSSI', 'S'),
                (2026, 'ROSSI', 'O')
            ) t(anno_pronuncia, relatore_pronuncia, tipologia_pronuncia)"""
        )
        rows = con.execute(
            _sql("datasets/pronunce/sql/mart/mart_relatore_per_annuale.sql")
        ).fetchall()
    finally:
        con.close()
    assert len(rows) == 1
    assert rows[0][1] == "ROSSI"
    assert rows[0][2] == 5

def test_config_dichiara_i_nuovi_mart() -> None:
    pron = yaml.safe_load(
        (REPO_ROOT / 'datasets/pronunce/dataset.yml').read_text(encoding='utf-8')
    )
    mass = yaml.safe_load(
        (REPO_ROOT / 'datasets/massime/dataset.yml').read_text(encoding='utf-8')
    )
    assert {'mart_pronunce', 'mart_pronunce_testi'} <= {
        t['name'] for t in pron['mart']['tables']
    }
    assert 'mart_massime_preview' in {t['name'] for t in mass['mart']['tables']}
    assert pron['mart']['validate']['table_rules']['mart_pronunce']['primary_key'] == [
        'anno_pronuncia', 'numero_pronuncia',
    ]
    assert pron['mart']['validate']['table_rules']['mart_pronunce_testi']['primary_key'] == [
        'anno_pronuncia', 'numero_pronuncia',
    ]
    assert mass['mart']['validate']['table_rules']['mart_massime_preview']['primary_key'] == [
        'id_massima',
    ]
