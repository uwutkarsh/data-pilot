from dataclasses import dataclass

from data_pilot.sniffer.encoding_detector import (
    DEFAULT_SAMPLE_SIZE,
    EncodingResult,
    detect_encoding,
)
from data_pilot.sniffer.file_picker import pick_file
from data_pilot.sniffer.reader import read_sample


@dataclass
class InspectionResult:
    bytes_sampled: int
    encoding: EncodingResult


def inspect_selected_file() -> InspectionResult | None:
    """Sample the selected file and detect its encoding.

    Returns:
        InspectionResult | None: The inspection result, or None if no file was selected.
    """
    file_path = pick_file()

    if file_path is None:
        return None

    sample = read_sample(file_path, DEFAULT_SAMPLE_SIZE)

    return InspectionResult(
        bytes_sampled=len(sample),
        encoding=detect_encoding(sample),
    )