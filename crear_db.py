"""Crea analisis.duckdb a partir del CSV de datos.

Esta DB es el playground sobre el que se resuelven los 30 ejercicios.
Contiene 4 tablas y 2 vistas con datos reales del Banco Mundial:

  - indicadores_wide        66 filas, 16 columnas (1 fila por anio)
  - indicadores_long       760 filas (formato tall: anio, indicador, valor)
  - catalogo_indicadores    15 filas (codigo WB, nombre legible, unidad)
  - eventos_macro           13 filas (anio, evento, categoria)
  - v_anio_con_eventos      vista (wide + eventos del anio agregados)
  - v_indicadores_etiquetados vista (long enriquecido con catalogo)

Uso: python crear_db.py
"""
from __future__ import annotations

from pathlib import Path

import duckdb

DIR = Path(__file__).parent
RUTA_CSV = DIR / "data" / "wb_mexico_indicadores.csv"
RUTA_DB = DIR / "analisis.duckdb"

CATALOGO = [
    # (columna, codigo_wb, nombre, unidad)
    ("pib_nominal_usd",         "NY.GDP.MKTP.CD",      "PIB nominal",                 "USD corrientes"),
    ("pib_crecimiento_pct",     "NY.GDP.MKTP.KD.ZG",   "Crecimiento del PIB",         "% anual"),
    ("pib_per_capita_usd",      "NY.GDP.PCAP.CD",      "PIB per cápita",              "USD corrientes"),
    ("inflacion_pct",           "FP.CPI.TOTL.ZG",      "Inflación",                   "% anual"),
    ("tasa_interes_real_pct",   "FR.INR.RINR",         "Tasa de interés real",        "% anual"),
    ("desempleo_pct",           "SL.UEM.TOTL.ZS",      "Tasa de desempleo",           "% de la PEA"),
    ("exportaciones_usd",       "NE.EXP.GNFS.CD",      "Exportaciones",               "USD corrientes"),
    ("importaciones_usd",       "NE.IMP.GNFS.CD",      "Importaciones",               "USD corrientes"),
    ("ied_usd",                 "BX.KLT.DINV.CD.WD",   "Inversión extranjera directa","USD corrientes"),
    ("deuda_externa_usd",       "DT.DOD.DECT.CD",      "Deuda externa",               "USD corrientes"),
    ("poblacion",               "SP.POP.TOTL",         "Población",                   "habitantes"),
    ("gasto_educacion_pct_pib", "SE.XPD.TOTL.GD.ZS",   "Gasto público en educación",  "% del PIB"),
    ("gasto_salud_pct_pib",     "SH.XPD.CHEX.GD.ZS",   "Gasto en salud",              "% del PIB"),
    ("co2_per_capita_ton",      "EN.GHG.CO2.PC.CE.AR5","Emisiones CO₂ per cápita",    "toneladas"),
    ("gini",                    "SI.POV.GINI",         "Índice de Gini",              "0-100"),
]

EVENTOS = [
    (1976, "Devaluación del peso",                    "crisis"),
    (1982, "Crisis de la deuda externa",              "crisis"),
    (1988, "Inicio del periodo de Salinas",           "regimen"),
    (1994, "Entrada en vigor del TLCAN",              "tratado"),
    (1995, "Crisis del Tequila",                      "crisis"),
    (2000, "Alternancia política: Fox / PAN",         "regimen"),
    (2001, "Recesión EUA post-9/11",                  "externo"),
    (2006, "Inicio periodo de Calderón",              "regimen"),
    (2009, "Crisis financiera global",                "crisis"),
    (2012, "Inicio periodo de Peña Nieto",            "regimen"),
    (2018, "Inicio periodo de López Obrador (AMLO)",  "regimen"),
    (2020, "Pandemia COVID-19",                       "crisis"),
    (2024, "Inicio periodo de Sheinbaum",             "regimen"),
]


def main() -> None:
    if not RUTA_CSV.exists():
        raise SystemExit(f"Falta {RUTA_CSV}.")

    if RUTA_DB.exists():
        RUTA_DB.unlink()

    con = duckdb.connect(str(RUTA_DB))

    # 1. WIDE: una fila por anio
    con.execute(f"""
        CREATE TABLE indicadores_wide AS
        SELECT * FROM read_csv('{RUTA_CSV.as_posix()}', header=true, auto_detect=true);
    """)
    n = con.execute("SELECT COUNT(*) FROM indicadores_wide").fetchone()[0]
    print(f"  indicadores_wide:     {n} filas")

    # 2. LONG: una fila por (anio, indicador)
    cols = [c for c, _, _, _ in CATALOGO]
    union = " UNION ALL ".join(
        f"SELECT anio, '{c}' AS indicador, {c} AS valor "
        f"FROM indicadores_wide WHERE {c} IS NOT NULL"
        for c in cols
    )
    con.execute(f"CREATE TABLE indicadores_long AS {union};")
    n = con.execute("SELECT COUNT(*) FROM indicadores_long").fetchone()[0]
    print(f"  indicadores_long:     {n} filas")

    # 3. CATALOGO
    con.execute("""
        CREATE TABLE catalogo_indicadores (
            columna   VARCHAR PRIMARY KEY,
            codigo_wb VARCHAR,
            nombre    VARCHAR,
            unidad    VARCHAR
        );
    """)
    con.executemany("INSERT INTO catalogo_indicadores VALUES (?, ?, ?, ?);", CATALOGO)
    print(f"  catalogo_indicadores: {len(CATALOGO)} filas")

    # 4. EVENTOS
    con.execute("""
        CREATE TABLE eventos_macro (
            anio      INTEGER,
            evento    VARCHAR,
            categoria VARCHAR
        );
    """)
    con.executemany("INSERT INTO eventos_macro VALUES (?, ?, ?);", EVENTOS)
    print(f"  eventos_macro:        {len(EVENTOS)} filas")

    # 5. VISTAS de conveniencia
    con.execute("""
        CREATE VIEW v_indicadores_etiquetados AS
        SELECT l.anio, l.indicador, l.valor,
               c.nombre, c.unidad, c.codigo_wb
        FROM indicadores_long l
        LEFT JOIN catalogo_indicadores c ON c.columna = l.indicador;
    """)
    con.execute("""
        CREATE VIEW v_anio_con_eventos AS
        SELECT w.anio, w.pib_nominal_usd, w.pib_crecimiento_pct,
               w.inflacion_pct, w.desempleo_pct,
               STRING_AGG(e.evento, ' / ') AS eventos
        FROM indicadores_wide w
        LEFT JOIN eventos_macro e ON e.anio = w.anio
        GROUP BY w.anio, w.pib_nominal_usd, w.pib_crecimiento_pct,
                 w.inflacion_pct, w.desempleo_pct
        ORDER BY w.anio;
    """)
    print("  vistas v_indicadores_etiquetados, v_anio_con_eventos")

    con.close()
    print(f"\nBase guardada: {RUTA_DB.name} ({RUTA_DB.stat().st_size/1024:.1f} KB)")


if __name__ == "__main__":
    main()
