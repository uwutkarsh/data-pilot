import duckdb
import pytest

from data_pilot.sniffer.csv_sniffer import sniff_csv_file


def test_sniff_csv_detects_semicolon_and_header(tmp_path):
    path = tmp_path / "with_header.csv"
    path.write_text("name;age\nAda;37\n", encoding="utf-8")

    result = sniff_csv_file(path, encoding="utf-8")

    assert result.delimiter == ";"
    assert result.has_header is True
    assert result.columns[0].name == "name"


def test_sniff_csv_detects_comma_and_no_header(tmp_path):
    path = tmp_path / "without_header.csv"
    path.write_text("Ada,37\nGrace,42\n", encoding="utf-8")

    result = sniff_csv_file(path, encoding="utf-8")

    assert result.delimiter == ","
    assert result.has_header is False


def test_sniff_csv_uses_non_utf8_encoding(tmp_path):
    path = tmp_path / "latin.csv"
    path.write_bytes("café;age\nAndré;37\n".encode("cp1252"))

    result = sniff_csv_file(path, encoding="cp1252")

    assert result.delimiter == ";"
    assert result.has_header is True
    assert result.columns[0].name == "café"


def test_sniff_csv_rejects_unsupported_encoding(tmp_path):
    path = tmp_path / "input.csv"
    path.write_text("name,age\nAda,37\n", encoding="utf-8")

    with pytest.raises(duckdb.InvalidInputException, match="does not support the encoding"):
        sniff_csv_file(path, encoding="not-an-encoding")
