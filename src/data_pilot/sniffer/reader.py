from pathlib import Path

def read_file(path : str | Path)-> bytes:
    """Read a file from given path and return its contents as bytes.
    
    Args:
        path (str | Path): The path to the file to be read.
    Returns:
        bytes: The contents of the file as bytes.
    Raises:
        FileNotFoundError: If the file does not exist.
        IsADirectoryError: If the path is a directory, not a file.
        PermissionError: If the file cannot be read due to permission issues.
        OSError: For other operating system or I/o errors.
    """
    path = Path(path)
    
    # Open directly (EAFP - Easier to Ask for Forgiveness than Permission) to avoid a check-then-act race condition. 
    try:
        with path.open("rb") as file:
            return file.read()
    except FileNotFoundError as exc:
        raise FileNotFoundError(f"File not found: {path}") from exc
    except IsADirectoryError as exc:
        raise IsADirectoryError(f"Expected a file but found a directory: {path}") from exc
    except PermissionError as exc:
        raise PermissionError(f"Permission denied when trying to read the file: {path}") from exc
    except OSError as exc:
        raise OSError(f"An OS error occurred while trying to read the file: {path}") from exc