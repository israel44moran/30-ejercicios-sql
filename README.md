# 30 ejercicios de SQL — del básico al avanzado

> **Material de práctica gratuito en español** para entrenar SQL antes de entrevistas técnicas de Data Analyst / Data Scientist. 30 ejercicios graduados sobre datos económicos reales de México (1960-2024) usando DuckDB.

## Por qué este set

La mayoría de los recursos de SQL en línea están en inglés, usan tablas ficticias (`employees`, `orders`) o saltan directo al nivel difícil. Este set:

- Es **100 % en español**, con problemas y soluciones explicadas.
- Usa **datos reales** del Banco Mundial sobre México: PIB, inflación, desempleo, exportaciones, IED, deuda externa y más.
- **Gradúa la dificultad** de 01 a 30 sin saltos bruscos.
- Cubre exactamente el temario que aparece en filtros técnicos de entrevistas: `JOIN`, `CTE`, `window functions`, `ROLLUP`, pivots, agregaciones jerárquicas.
- Incluye **soluciones comentadas** que explican _por qué_ esa query funciona, no solo qué hace.

## Niveles

| Nivel | Ejercicios | Habilidades |
|---|---|---|
| 🟢 **Fácil** | 01–10 | `SELECT`, `WHERE`, `ORDER BY`, `LIMIT`, agregaciones, `GROUP BY`, `DISTINCT`, `NULL handling` |
| 🟡 **Intermedio** | 11–20 | `INNER`/`LEFT JOIN`, `COALESCE`, subqueries escalares y correlacionadas, `HAVING`, `CASE WHEN`, CTEs simples, `UNION ALL` |
| 🔴 **Avanzado** | 21–30 | `LAG`/`LEAD`, `ROW_NUMBER PARTITION BY`, ventanas móviles con `ROWS BETWEEN`, `NTILE`, `SUM OVER` acumulativo, CTEs encadenadas, pivots con `FILTER`, `GROUP BY ROLLUP`, producto vía `EXP(SUM(LN()))` |

## Datos sobre los que practicas

| Tabla | Filas | Descripción |
|---|---|---|
| `indicadores_wide` | 66 | Una fila por año, 15 columnas de indicadores económicos |
| `indicadores_long` | 760 | Formato tall: `(anio, indicador, valor)` |
| `catalogo_indicadores` | 15 | Código WB, nombre legible, unidad |
| `eventos_macro` | 13 | Eventos macroeconómicos mexicanos: TLCAN 1994, Tequilazo 1995, COVID 2020, cambios de sexenio, etc. |
| `v_anio_con_eventos` | vista | Wide + eventos del año agregados |
| `v_indicadores_etiquetados` | vista | Long enriquecido con el catálogo |

Los datos provienen del [Banco Mundial Indicators API](https://api.worldbank.org/v2/country/MEX/indicator) y se distribuyen bajo licencia CC BY 4.0.

## Cómo usar

### 1. Instalación

```bash
git clone https://github.com/israel44moran/30-ejercicios-sql.git
cd 30-ejercicios-sql
pip install -r requirements.txt
```

### 2. Crear la base de datos

```bash
python crear_db.py
```

Esto genera `analisis.duckdb` (~1.5 MB) con las 4 tablas y 2 vistas, listas para consultar.

### 3. Empezar a practicar

1. Abre **[`EJERCICIOS.md`](EJERCICIOS.md)** y lee el primer problema.
2. Conéctate a la DB con cualquier cliente SQL:
   ```bash
   duckdb analisis.duckdb           # CLI oficial
   ```
   o con DBeaver / DataGrip / VS Code SQLTools / Jupyter.
3. **Intenta resolver sin mirar la solución.** Si te atoras, abre `soluciones/NN_*.sql`.
4. Avanza al siguiente.

### 4. Validar todas las soluciones

```bash
python verificar.py             # corre los 30 y muestra OK/FAIL
python verificar.py 21          # corre solo el ejercicio 21 y muestra su output
```

## Estructura del repo

```
30-ejercicios-sql/
├── README.md                # Este archivo
├── EJERCICIOS.md            # Los 30 problemas (SIN solución, para practicar)
├── crear_db.py              # Carga el CSV a DuckDB (correr una sola vez)
├── verificar.py             # Ejecuta y valida todas las soluciones
├── soluciones/              # 30 archivos .sql con solución comentada
│   ├── 01_top10_pib.sql
│   ├── 02_inflacion_alta.sql
│   └── ... 28 más
├── data/
│   └── wb_mexico_indicadores.csv   # Datos del Banco Mundial
├── requirements.txt         # Solo: duckdb
└── .gitignore
```

## Compatibilidad SQL

Los ejercicios usan **SQL ANSI 2023 estándar**. DuckDB es el motor recomendado por velocidad y porque corre sin servidor, pero las queries son portables a:

| Motor | Compatibilidad | Notas |
|---|---|---|
| **DuckDB 1.0+** | ✅ 100 % | Motor sugerido |
| **PostgreSQL 13+** | ✅ 95 % | Solo `DISTINCT ON` cambia ligeramente |
| **SQLite 3.25+** | ⚠️ ~80 % | Sin `ROLLUP`, sintaxis distinta para algunos casts |
| **MySQL 8+** | ⚠️ ~85 % | Sin `FILTER`, hay que usar `CASE WHEN` |
| **SQL Server 2019+** | ✅ 95 % | Cambios menores de sintaxis |

## Después de los 30

Si resolviste los 30 ejercicios sin ayuda, tienes el nivel SQL que la mayoría de puestos de Data Analyst piden en su filtro técnico. Recursos para llevarlo más lejos:

- [HackerRank SQL](https://www.hackerrank.com/domains/sql) — volumen alto, formato similar
- [LeetCode Database](https://leetcode.com/problemset/database/) — problemas estilo entrevista FAANG
- [DataLemur](https://datalemur.com/) — preguntas reales de empresas tech
- [SQLZoo](https://sqlzoo.net/) — tutoriales interactivos clásicos

## Licencia

Código MIT. Los datos son del Banco Mundial bajo licencia [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) — citar la fuente original al reusar.

## Créditos

Material creado en español para la comunidad data hispanohablante. El conjunto de datos fue compilado originalmente para el proyecto [Observatorio macroeconómico de México](https://github.com/israel44moran/observatorio-macro-sql).
