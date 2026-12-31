"""Velvet Arcana — Persona-themed Memory Match game package."""


def main() -> None:
    """Launch the Velvet Arcana Memory Match GUI application."""
    from matching_game.main import main as run_gui

    run_gui()


__all__ = ["main"]
