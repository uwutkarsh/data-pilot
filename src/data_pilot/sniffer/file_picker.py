def pick_file() -> str | None:
    """Open a file picker dialog and return the selected file's path.

    Returns:
        str | None: The selected file's path, or None if cancelled.
    """
    from tkinter import Tk, filedialog

    # Hide the main Tkinter window so only the file dialog appears.
    root = Tk()
    root.withdraw()
    try:
        file_path = filedialog.askopenfilename(title="Select a file")
    finally:
        root.destroy()

    # An empty string means the user closed or cancelled the dialog.
    if not file_path:
        return None

    return file_path