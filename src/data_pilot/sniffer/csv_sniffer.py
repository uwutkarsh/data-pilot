from dataclasses import dataclass
from pathlib import Path

import duckdb


@dataclass(frozen=True)
class CsvColumn:
    """A column name and inferred DuckDB data type."""

    name: str
    data_type: str


@dataclass(frozen=True)
class CsvSniffResult:
    """CSV parsing settings and inferred columns returned by DuckDB."""

    delimiter: str
    has_header: bool
    quote: str | None
    escape: str | None
    newline_delimiter: str
    comment: str | None
    skip_rows: int
    columns: tuple[CsvColumn, ...]


def sniff_csv_file(path: str | Path, encoding: str) -> CsvSniffResult:
    """Detect CSV parsing settings and inferred columns using DuckDB.

    Args:
        path: Path to the CSV file to inspect.
        encoding: Encoding name to pass to DuckDB's CSV reader.
    Returns:
        CsvSniffResult: The detected settings and column metadata.
    Raises:
        RuntimeError: If DuckDB returns no result or an incomplete result.
        TypeError: If DuckDB returns malformed setting or column metadata.
        ValueError: If encoding is empty.
        duckdb.Error: If DuckDB cannot read the file or does not support encoding.
    """

    if not encoding.strip():
        raise ValueError("encoding must be a non-empty string")

    # Bind the path as a parameter so paths are handled safely by DuckDB.
    with duckdb.connect() as connection:
        cursor = connection.execute(
            "SELECT * FROM sniff_csv(?, encoding = ?)",
            [str(path), encoding],
        )
        row = cursor.fetchone()
        description = cursor.description

        if row is None or description is None:
            raise RuntimeError(f"DuckDB returned no CSV detection result for: {path}")

        # Map by result column name rather than relying on DuckDB's column order.
        values = {
            column[0]: value
            for column, value in zip(description, row)
        }

    required = (
        "Delimiter",
        "HasHeader",
        "Quote",
        "Escape",
        "NewLineDelimiter",
        "Comment",
        "SkipRows",
        "Columns",
    )
    # Fail explicitly if DuckDB's result schema differs from what this module expects.
    missing = [key for key in required if key not in values]
    if missing:
        raise RuntimeError(
            "DuckDB CSV detection result is missing expected fields: "
            + ", ".join(missing)
        )

    delimiter = values["Delimiter"]
    has_header = values["HasHeader"]
    newline_delimiter = values["NewLineDelimiter"]
    skip_rows = values["SkipRows"]
    if not isinstance(delimiter, str):
        raise TypeError("DuckDB returned an invalid CSV delimiter")
    if not isinstance(has_header, bool):
        raise TypeError("DuckDB returned an invalid CSV header flag")
    if not isinstance(newline_delimiter, str):
        raise TypeError("DuckDB returned an invalid CSV newline delimiter")
    if not isinstance(skip_rows, int):
        raise TypeError("DuckDB returned an invalid CSV skip-row count")

    raw_columns = values["Columns"]
    if not isinstance(raw_columns, list):
        raise TypeError("DuckDB returned an unexpected CSV columns value")

    columns = tuple(
        CsvColumn(name=column["name"], data_type=column["type"])
        for column in raw_columns
        if isinstance(column, dict)
        and isinstance(column.get("name"), str)
        and isinstance(column.get("type"), str)
    )
    if len(columns) != len(raw_columns):
        raise TypeError("DuckDB returned malformed CSV column metadata")

    return CsvSniffResult(
        delimiter=delimiter,
        has_header=has_header,
        quote=_optional_setting(values["Quote"]),
        escape=_optional_setting(values["Escape"]),
        newline_delimiter=newline_delimiter,
        comment=_optional_setting(values["Comment"]),
        skip_rows=skip_rows,
        columns=columns,
    )


def _optional_setting(value: object) -> str | None:
    """Convert DuckDB's representation of an unset CSV option to None."""
    # DuckDB returns "(empty)" for unset quote, escape, and comment settings.
    if value is None or value == "" or value == "(empty)":
        return None
    if not isinstance(value, str):
        raise TypeError("DuckDB returned an invalid optional CSV setting")
    return value