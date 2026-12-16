
from dataclasses import dataclass
from typing import Optional

import codecs
from charset_normalizer import from_bytes


# Maximum number of bytes used for detection.
DEFAULT_SAMPLE_SIZE = 64 * 1024


@dataclass
class EncodingResult:
    encoding: Optional[str]
    confidence: float
    method: str
    note: str = ""


# BOM signatures. UTF-32 must be checked before UTF-16 because
# their little-endian BOM signatures share a prefix.
BOM_SIGNATURES = [
    (codecs.BOM_UTF32_LE, "utf-32-le"),
    (codecs.BOM_UTF32_BE, "utf-32-be"),
    (codecs.BOM_UTF8, "utf-8-sig"),
    (codecs.BOM_UTF16_LE, "utf-16-le"),
    (codecs.BOM_UTF16_BE, "utf-16-be"),
]


def detect_bom(data: bytes) -> Optional[str]:
    """Detect encoding using a Byte Order Mark (BOM).

    Args:
        data (bytes): Raw file contents in bytes.
    Returns:
        str | None: The detected encoding name, or None if no BOM is found.
    """

    for signature, encoding in BOM_SIGNATURES:
        if data.startswith(signature):
            return encoding

    return None


def is_valid_utf8(data: bytes) -> bool:
    """Check whether the given bytes form valid UTF-8.

    Uses strict decoding, so invalid byte sequences are not silently
    replaced or ignored.

    Args:
        data (bytes): Raw file contents in bytes.
    Returns:
        bool: True if the bytes contain valid UTF-8, otherwise False.
    """

    try:
        data.decode("utf-8", errors="strict")
        return True

    except UnicodeDecodeError:
        return False


def estimate_confidence(match) -> float:
    """Estimate confidence using charset-normalizer metrics.

    This is a heuristic score, not a calibrated probability of the
    detected encoding being correct.

    Args:
        match: A charset-normalizer match.
    Returns:
        float: Estimated confidence from 0.0 to 1.0.
    """

    coherence = match.coherence
    chaos = match.chaos

    score = (coherence + (1.0 - chaos)) / 2.0

    return round(max(0.0, min(1.0, score)), 4)


def detect_encoding(
    data: bytes,
    sample_size: int = DEFAULT_SAMPLE_SIZE
) -> EncodingResult:
    """Detect the likely character encoding of byte data.

    Args:
        data (bytes): Raw file contents in bytes.
        sample_size (int): Maximum bytes used for detection.
    Returns:
        EncodingResult: The detected encoding, confidence, method, and note.
    Raises:
        TypeError: If data is not bytes.
        ValueError: If sample_size is less than or equal to zero.
    """

    if not isinstance(data, bytes):
        raise TypeError("data must be of type bytes")

    if sample_size <= 0:
        raise ValueError("sample_size must be greater than zero")

    if not data:
        return EncodingResult(
            encoding=None,
            confidence=0.0,
            method="none",
            note="Empty input."
        )

    # Work only with a limited sample.
    sample = data[:sample_size]

    # 1. BOM detection
    encoding = detect_bom(sample)

    if encoding is not None:
        return EncodingResult(
            encoding=encoding,
            confidence=1.0,
            method="bom",
            note="Encoding identified through BOM signature."
        )

    # 2. UTF-8 validation
    if is_valid_utf8(sample):

        # 3. ASCII detection
        if all(byte < 128 for byte in sample):
            return EncodingResult(
                encoding="ascii",
                confidence=1.0,
                method="ascii",
                note=(
                    "All bytes are ASCII. The original encoding "
                    "cannot be distinguished from other "
                    "ASCII-compatible encodings, including UTF-8."
                )
            )

        return EncodingResult(
            encoding="utf-8",
            confidence=1.0,
            method="utf8-validation",
            note="Sample passes strict UTF-8 validation."
        )

    # 4. Statistical detection using charset-normalizer
    matches = from_bytes(sample)

    best_match = matches.best()

    if best_match is None:
        return EncodingResult(
            encoding=None,
            confidence=0.0,
            method="charset-normalizer",
            note="No suitable encoding candidate found."
        )

    confidence = estimate_confidence(best_match)

    return EncodingResult(
        encoding=best_match.encoding,
        confidence=confidence,
        method="charset-normalizer",
        note=(
            f"Statistical detection. "
            f"Coherence: {best_match.coherence:.4f}, "
            f"Chaos: {best_match.chaos:.4f}. "
            "Confidence is heuristic, not a calibrated probability."
        )
    )
