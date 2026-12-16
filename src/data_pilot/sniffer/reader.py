from pathlib import Path


def read_file(path: str | Path) -> bytes:
    """Read the entire file and return its contents as bytes."""
    return _read_bytes(path)


def read_sample(path: str | Path, max_bytes: int) -> bytes:
    """Read at most max_bytes from a file .

    Raises:
        ValueError: If max_bytes is less than or equal to zero.
    """
    if max_bytes <= 0:
        raise ValueError("max_bytes must be greater than zero")

    return _read_bytes(path, max_bytes)


def _read_bytes(path: str | Path, max_bytes: int | None = None) -> bytes:
    path = Path(path)

    # Open directly to avoid a check-then-act race condition.
    try:
        with path.open("rb") as file:
            return file.read() if max_bytes is None else file.read(max_bytes)
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"File not found: {path}") from exc
    except IsADirectoryError as exc:
        raise IsADirectoryError(f"Expected a file but found a directory: {path}") from exc
    except PermissionError as exc:
        raise PermissionError(f"Permission denied when trying to read the file: {path}") from exc
    except OSError as exc:
        raise OSError(f"An OS error occurred while trying to read the file: {path}") from exc