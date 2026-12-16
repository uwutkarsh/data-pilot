from dataclasses import dataclass

from data_pilot.sniffer.encoding_detector import EncodingResult, detect_encoding
from data_pilot.sniffer.file_picker import pick_file


@dataclass
class InspectionResult:
    bytes_read: int
    encoding: EncodingResult


def inspect_selected_file() -> InspectionResult | None:
    """Read the selected file and detect its encoding.

    Returns:
        InspectionResult | None: The inspection result, or None if no file was selected.
    """
    contents = pick_file()

    if contents is None:
        return None

    return InspectionResult(
        bytes_read=len(contents),
        encoding=detect_encoding(contents),
    )