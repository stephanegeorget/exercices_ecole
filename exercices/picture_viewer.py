"""Temporary, keyboard-controlled pictures for console exercises."""

from __future__ import annotations

import math
from pathlib import Path
import sys


class PictureViewer:
    """Look up pictures by filename stem and show one at a time on the main thread.

    Place e.g. map.png in exercices/pictures, then call
    PictureViewer().show("map", seconds=8, title="Carte").
    A new viewer picks up new files. IDs are case insensitive and must be unique.
    """

    def __init__(self, folder: Path = Path(__file__).with_name("pictures")):
        self._pictures: dict[str, Path] = {}
        if not folder.is_dir():
            return
        for path in folder.iterdir():
            if path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".gif"}:
                continue
            if path.is_symlink() or not path.is_file():
                continue
            key = path.stem.casefold()
            if key in self._pictures:
                raise ValueError(f"Duplicate picture ID: {key}")
            self._pictures[key] = path

    def show(self, picture_id: str, *, seconds: float | None = None,
             title: str = "Illustration") -> bool:
        """Wait for dismissal or timeout. Return False if display is unavailable."""
        if seconds is not None and (not math.isfinite(seconds) or seconds <= 0):
            raise ValueError("Duration must be finite and positive")
        path = self._pictures.get(picture_id.casefold())
        if path is None:
            return False

        # Keep the rest of the menu usable without a GUI or optional dependencies.
        try:
            import tkinter as tk
            from PIL import Image, ImageOps, ImageTk
        except ImportError:
            return False

        root = None
        try:
            with Image.open(path) as source:
                root = tk.Tk()
                root.withdraw()
                root.title(title)
                size = (int(root.winfo_screenwidth() * 0.9),
                        int(root.winfo_screenheight() * 0.8))
                image = ImageOps.exif_transpose(source)
                image.thumbnail(size)
                photo = ImageTk.PhotoImage(image, master=root)
            tk.Label(root, image=photo, borderwidth=0).pack()
            root.resizable(False, False)
            root.bind("<Return>", lambda event: root.quit())
            root.bind("<Escape>", lambda event: root.quit())
            root.protocol("WM_DELETE_WINDOW", root.quit)
            root.deiconify()
            root.update_idletasks()
            if seconds is not None:
                root.after(max(1, round(seconds * 1000)), root.quit)
            if sys.stdin and sys.stdin.isatty():
                root.after(60, self._poll_console, root)
            root.mainloop()
            return True
        except (tk.TclError, ImportError, OSError, Image.DecompressionBombError):
            return False
        finally:
            if root is not None:
                root.destroy()

    def _poll_console(self, root):
        """Check for Enter without starting a reader that might steal the next answer."""
        try:
            if sys.platform == "win32":
                import msvcrt
                pressed = msvcrt.kbhit() and msvcrt.getwch() in ("\r", "\n")
            else:
                import select
                ready, _, _ = select.select([sys.stdin], [], [], 0)
                pressed = bool(ready) and bool(sys.stdin.readline())
        except (OSError, ValueError):
            return  # The window shortcuts and timer are still available.
        if pressed:
            root.quit()
        else:
            root.after(60, self._poll_console, root)
