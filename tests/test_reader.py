import pytest

from data_pilot.sniffer.reader import read_sample


def test_read_sample_reads_no_more_than_requested(tmp_path):
    path = tmp_path / "input.csv"
    path.write_bytes(b"0123456789")

    assert read_sample(path, 4) == b"0123"


def test_read_sample_rejects_nonpositive_limit(tmp_path):
    path = tmp_path / "input.csv"
    path.write_bytes(b"data")

    with pytest.raises(ValueError, match="max_bytes must be greater than zero"):
        read_sample(path, 0)
