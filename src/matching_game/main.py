"""Application entry point for the Velvet Arcana Memory Match GUI."""

from __future__ import annotations

from matching_game.gui import App


def main() -> None:
    """Create the root Tkinter application window and start the event loop."""
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
