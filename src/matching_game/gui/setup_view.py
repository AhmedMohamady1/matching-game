"""Difficulty selection and player setup screen with visual grid previews."""

from __future__ import annotations

import tkinter as tk
from typing import TYPE_CHECKING, ClassVar

from matching_game.core.models import Difficulty, validate_player_name
from matching_game.core.storage import read_leaderboard
from matching_game.gui.arcana_modal import ArcanaModal
from matching_game.gui.theme import COLORS, VelvetButton

if TYPE_CHECKING:
    from matching_game.gui.app import App


class SetupView(tk.Frame):
    """Collects validated player name, difficulty choice, and Arcana reference."""

    # Per-difficulty mini tile dimensions (width, height, gap) sized to fill each card
    _PREVIEW_SPECS: ClassVar[dict[Difficulty, tuple[int, int, int]]] = {
        Difficulty.EASY: (44, 58, 4),
        Difficulty.MEDIUM: (37, 49, 3),
        Difficulty.HARD: (32, 44, 2),
    }

    def __init__(
        self,
        master: tk.Misc,
        app: App,
        initial_name: str = "",
        initial_difficulty: Difficulty = Difficulty.EASY,
    ) -> None:
        """Initialize the setup view with optional pre-filled name and difficulty."""
        super().__init__(master, bg=COLORS["bg"])
        self.app = app
        self._selected_difficulty: Difficulty = initial_difficulty
        self._name_var = tk.StringVar(value=initial_name)
        self._existing_players: set[str] = self._load_existing_players()
        self._diff_cards: dict[Difficulty, dict[str, object]] = {}

        self._build_ui()
        self._validate_name_live()
        self._update_difficulty_cards()
        self._name_entry.focus_set()

    def _load_existing_players(self) -> set[str]:
        """Return lowercase names of all players present in the leaderboard CSV."""
        entries = read_leaderboard(difficulty=None, limit=None)
        return {entry.name.strip().lower() for entry in entries}

    def _build_ui(self) -> None:
        """Build the player name field, difficulty selector cards, and actions."""
        outer = tk.Frame(self, bg=COLORS["bg"])
        outer.pack(fill="both", expand=True, padx=36, pady=18)

        # Header
        header = tk.Frame(outer, bg=COLORS["bg"])
        header.pack(fill="x", pady=(0, 14))

        tk.Label(
            header,
            text="Game Setup",
            bg=COLORS["bg"],
            fg=COLORS["text"],
            font=self.app.fonts.make(24, "bold", "display"),
        ).pack(side="left")

        VelvetButton(
            header,
            text="← Back",
            command=self._on_back,
            variant="secondary",
            font=self.app.fonts.make(11, "bold", "ui"),
            padx=16,
            pady=7,
        ).pack(side="right")

        # Main setup panel
        panel = tk.Frame(
            outer,
            bg=COLORS["surface"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            padx=32,
            pady=24,
        )
        panel.pack(fill="both", expand=True)

        # Player name section
        tk.Label(
            panel,
            text="PLAYER NAME",
            bg=COLORS["surface"],
            fg=COLORS["gold"],
            font=self.app.fonts.make(11, "bold", "ui"),
        ).pack(anchor="w")

        entry_border = tk.Frame(
            panel,
            bg=COLORS["surface_alt"],
            highlightthickness=2,
            highlightbackground=COLORS["border_bright"],
            padx=14,
            pady=9,
        )
        entry_border.pack(fill="x", pady=(8, 6))
        self._entry_border = entry_border

        self._name_entry = tk.Entry(
            entry_border,
            textvariable=self._name_var,
            bg=COLORS["surface_alt"],
            fg=COLORS["text"],
            insertbackground=COLORS["gold"],
            relief="flat",
            bd=0,
            highlightthickness=0,
            font=self.app.fonts.make(15, "normal", "ui"),
        )
        self._name_entry.pack(fill="x")
        self._name_entry.bind("<KeyRelease>", lambda _e: self._validate_name_live())
        self._name_entry.bind("<Return>", lambda _e: self._on_start())

        self._status_label = tk.Label(
            panel,
            text="",
            bg=COLORS["surface"],
            fg=COLORS["text_muted"],
            font=self.app.fonts.make(11, "bold", "ui"),
        )
        self._status_label.pack(anchor="w", pady=(0, 18))

        # Difficulty selection section with mini board previews
        tk.Label(
            panel,
            text="SELECT DIFFICULTY",
            bg=COLORS["surface"],
            fg=COLORS["gold"],
            font=self.app.fonts.make(11, "bold", "ui"),
        ).pack(anchor="w", pady=(0, 10))

        cards_row = tk.Frame(panel, bg=COLORS["surface"])
        cards_row.pack(fill="both", expand=True, pady=(0, 20))
        cards_row.rowconfigure(0, weight=1)
        for idx in range(3):
            cards_row.columnconfigure(idx, weight=1, uniform="diff")

        for idx, diff in enumerate(Difficulty):
            padx = (0, 10) if idx == 0 else ((10, 0) if idx == 2 else (5, 5))
            self._build_difficulty_card(cards_row, diff, idx, padx)

        # Bottom action bar
        actions = tk.Frame(panel, bg=COLORS["surface"])
        actions.pack(fill="x", side="bottom")

        VelvetButton(
            actions,
            text="Check Arcana Cards",
            command=self._on_check_cards,
            variant="gold",
            font=self.app.fonts.make(12, "bold", "ui"),
            padx=20,
            pady=11,
        ).pack(side="left")

        VelvetButton(
            actions,
            text="Start Game  →",
            command=self._on_start,
            variant="primary",
            font=self.app.fonts.make(13, "bold", "ui"),
            padx=30,
            pady=11,
        ).pack(side="right")

    def _build_grid_preview(
        self, parent: tk.Misc, diff: Difficulty, bg: str
    ) -> tuple[tk.Frame, list[tk.Frame]]:
        """Render a miniature card-grid diagram matching the difficulty's rows × cols."""
        preview = tk.Frame(parent, bg=bg)
        tiles: list[tk.Frame] = []
        tile_w, tile_h, gap = self._PREVIEW_SPECS[diff]
        for r in range(diff.rows):
            for c in range(diff.cols):
                tile = tk.Frame(
                    preview,
                    width=tile_w,
                    height=tile_h,
                    bg=COLORS["border"],
                    highlightthickness=1,
                    highlightbackground=COLORS["border_bright"],
                )
                tile.grid(row=r, column=c, padx=gap, pady=gap)
                tile.grid_propagate(False)
                tiles.append(tile)
        return preview, tiles

    def _build_difficulty_card(
        self, parent: tk.Misc, diff: Difficulty, col: int, padx: tuple[int, int]
    ) -> None:
        """Build one clickable difficulty card containing a visual board preview."""
        card = tk.Frame(
            parent,
            bg=COLORS["surface_alt"],
            highlightthickness=2,
            highlightbackground=COLORS["border"],
            padx=18,
            pady=18,
            cursor="pointinghand",
        )
        card.grid(row=0, column=col, sticky="nsew", padx=padx)

        top_line = tk.Frame(card, bg=COLORS["surface_alt"], cursor="pointinghand")
        top_line.pack(fill="x")

        title = tk.Label(
            top_line,
            text=diff.label.upper(),
            bg=COLORS["surface_alt"],
            fg=COLORS["text"],
            font=self.app.fonts.make(19, "bold", "display"),
            cursor="pointinghand",
        )
        title.pack(side="left")

        badge = tk.Label(
            top_line,
            text=f"×{diff.multiplier}",
            bg=COLORS["gold_bg"],
            fg=COLORS["gold"],
            font=self.app.fonts.make(13, "bold", "mono"),
            padx=10,
            pady=3,
            cursor="pointinghand",
        )
        badge.pack(side="right")

        # Visual board layout preview centered inside the card
        preview_wrap = tk.Frame(card, bg=COLORS["surface_alt"], cursor="pointinghand")
        preview_wrap.pack(fill="both", expand=True, pady=(12, 12))
        preview, tiles = self._build_grid_preview(
            preview_wrap, diff, COLORS["surface_alt"]
        )
        preview.place(relx=0.5, rely=0.5, anchor="center")

        grid_lbl = tk.Label(
            card,
            text=f"{diff.rows} × {diff.cols} grid  ·  {diff.pairs} pairs",
            bg=COLORS["surface_alt"],
            fg=COLORS["accent"],
            font=self.app.fonts.make(12, "bold", "mono"),
            cursor="pointinghand",
        )
        grid_lbl.pack(anchor="center")

        self._diff_cards[diff] = {
            "card": card,
            "top": top_line,
            "title": title,
            "preview_wrap": preview_wrap,
            "preview": preview,
            "tiles": tiles,
            "grid": grid_lbl,
        }

        clickable = [
            card,
            top_line,
            title,
            badge,
            preview_wrap,
            preview,
            grid_lbl,
            *tiles,
        ]
        for widget in clickable:
            widget.bind("<Button-1>", lambda _e, d=diff: self._select_difficulty(d))

    def _select_difficulty(self, difficulty: Difficulty) -> None:
        """Select a difficulty option, play click audio, and refresh card highlights."""
        self._selected_difficulty = difficulty
        self.app.audio.play_sfx("picking_card")
        self._update_difficulty_cards()

    def _update_difficulty_cards(self) -> None:
        """Style the selected difficulty card and its preview tiles as active."""
        for diff, widgets in self._diff_cards.items():
            selected = diff == self._selected_difficulty
            bg = "#1D2F5E" if selected else COLORS["surface_alt"]
            border = COLORS["gold"] if selected else COLORS["border"]
            title_fg = COLORS["gold"] if selected else COLORS["text"]
            tile_bg = "#2D4A8A" if selected else COLORS["border"]
            tile_border = COLORS["accent"] if selected else COLORS["border_bright"]

            widgets["card"].configure(bg=bg, highlightbackground=border)
            widgets["top"].configure(bg=bg)
            widgets["title"].configure(bg=bg, fg=title_fg)
            widgets["preview_wrap"].configure(bg=bg)
            widgets["preview"].configure(bg=bg)
            widgets["grid"].configure(bg=bg)
            for tile in widgets["tiles"]:
                tile.configure(bg=tile_bg, highlightbackground=tile_border)

    def _validate_name_live(self) -> tuple[bool, str]:
        """Validate the current name input and show new/existing/error status inline."""
        raw = self._name_var.get()
        if not raw.strip():
            self._status_label.configure(text="", fg=COLORS["text_muted"])
            self._entry_border.configure(highlightbackground=COLORS["border_bright"])
            return False, "Player name cannot be empty."

        valid, result = validate_player_name(raw)
        if not valid:
            self._status_label.configure(text=result, fg=COLORS["danger"])
            self._entry_border.configure(highlightbackground=COLORS["danger"])
            return False, result

        if result.lower() in self._existing_players:
            self._status_label.configure(text="Existing player", fg=COLORS["gold"])
            self._entry_border.configure(highlightbackground=COLORS["gold"])
        else:
            self._status_label.configure(text="New player", fg=COLORS["success"])
            self._entry_border.configure(highlightbackground=COLORS["success"])
        return True, result

    def _on_check_cards(self) -> None:
        """Open the modal reference displaying all 22 Major Arcana cards."""
        self.app.audio.play_sfx("picking_card")
        ArcanaModal(self.winfo_toplevel(), app=self.app)

    def _on_start(self) -> None:
        """Validate the player name and start the game with the chosen difficulty."""
        valid, result = validate_player_name(self._name_var.get())
        if not valid:
            self.app.audio.play_sfx("mismatch")
            self._status_label.configure(text=result, fg=COLORS["danger"])
            self._entry_border.configure(highlightbackground=COLORS["danger"])
            self._name_entry.focus_set()
            return

        self.app.audio.play_sfx("cards_flipping")
        self.app.start_game(result, self._selected_difficulty)

    def _on_back(self) -> None:
        """Return to the Home screen."""
        self.app.audio.play_sfx("picking_card")
        self.app.show_home()
