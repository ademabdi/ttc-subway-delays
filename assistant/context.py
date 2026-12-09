# assistant/context.py
from pathlib import Path
import duckdb
import yaml

ROOT = Path(__file__).resolve().parent.parent      # project root
DB = ROOT / "ttc.duckdb"
TABLES = ["fct_subway_delays", "mart_station_delay_rates"]

LINE_NAMES = {
    "YU":    "Line 1 Yonge-University",
    "BD":    "Line 2 Bloor-Danforth",
    "SRT":   "Line 3 Scarborough RT (closed in 2023; only 6 rows)",
    "SHP":   "Line 4 Sheppard",
    "OTHER": "multi-line records, bus routes or unclear values (original text in line_raw)",
}


def table_schemas() -> str:
    """Column names and types for each table, read live from DuckDB."""
    con = duckdb.connect(str(DB), read_only=True)
    try:
        parts = []
        for t in TABLES:
            # TODO: run `describe {t}` and get the rows
            #       (each row starts with column_name, column_type)
            rows = con.execute(f"describe {t}").fetchall()
            # TODO: turn them into text like:
            #lines = [row[0] for row in rows]
            lines = [f"  - {row[0]} ({row[1]})" for row in rows]
            #   Table fct_subway_delays:
            #     - delay_ts (TIMESTAMP)
            #     - station_name (VARCHAR)
            parts.append(f"Table {t}:\n" + "\n".join(lines))
            ...
        return "\n\n".join(parts)
    finally:
        con.close()


def column_descriptions() -> str:
    results = []
    """Model and column descriptions from the dbt YAML."""
    spec = yaml.safe_load((ROOT / "models/marts/_marts.yml").read_text())
    # TODO: loop over spec["models"]; for each, write its name + description,
    for model in spec.get("models", []):
        results.append(f"{model.get('name')}: {model.get('description', '').strip()}")
        for col in model.get("columns", []):
            name = col.get("name")
            desc = col.get("description")

    #       then each column that has a description

            if desc and str(desc).strip():
                results.append(f"{name}: {desc.strip()}")

    return "\n".join(results)
    

def column_values() -> str:

    con = duckdb.connect(str(DB), read_only=True)

    VALUE_COLUMNS = ["line", "station_line", "bound", "day_of_week",
                 "station_name", "station_mapping_type"]
    parts = []
    # 1. date range: one query, one row
    try:
        first, last = con.execute(
            "select min(delay_date), max(delay_date) from fct_subway_delays"
        ).fetchone()
        parts.append(f"Data covers {first} to {last}.")

        # 2. one query per column
        for col in VALUE_COLUMNS:
            rows = con.execute(f"select distinct {col} from fct_subway_delays where {col} is not null order by 1").fetchall()
            values = [str(row[0]) for row in rows]
            joined = ", ".join(values)
            parts.append(f"{col}: {joined}")
    finally:
        con.close()
       
    lines = "\n".join(f"  - {code} = {name}" for code, name in LINE_NAMES.items())
    parts.append("Line codes (used in `line` and `station_line`):\n" + lines)

       
    
    return "\n".join(parts) 


def decision_log() -> str:
    return (ROOT / "docs/decisions.md").read_text(encoding="utf-8")


def build_context() -> str:
    return "\n\n".join([
        "## Tables\n" + table_schemas(),
        "## Values\n" + column_values(),
        "## Descriptions\n" + column_descriptions(),
        "## Decision log (rules about how the data is cleaned and counted)\n" + decision_log()
    ])


if __name__ == "__main__":
    ctx = build_context()
    print(ctx)
    print(f"\n--- {len(ctx):,} characters, roughly {len(ctx) // 4:,} tokens")