"""Results screen displaying completed run summary, rank, and persistence."""

from __future__ import annotations

import tkinter as tk
from typing import TYPE_CHECKING

import config
from matching_game.core.models import LeaderboardEntry
from matching_game.core.storage import read_leaderboard, write_player_run
from matching_game.gui.theme import COLORS, VelvetButton, format_time

if TYPE_CHECKING:
    from matching_game.gui.app import App


class ResultsView(tk.Frame):
    """Saves a completed run to CSV and displays its stats and leaderboard rank."""

    def __init__(
        self,
        master: tk.Misc,
        app: App,
        entry: LeaderboardEntry,
        save_run: bool = True,
    ) -> None:
        """Optionally persist `entry`, compute ranks, and build the Results screen."""
        super().__init__(master, bg=COLORS["bg"])
        self.app = app
        self.entry = entry
        self._saved = False
        self._hero_photo = None

        if save_run:
            self._save_once()

        self._diff_rank, self._diff_total = self._find_rank(difficulty_only=True)
        self._overall_rank, self._overall_total = self._find_rank(difficulty_only=False)
        self._build_ui()

    def _save_once(self) -> None:
        """Write this completed run to the leaderboard CSV at most once."""
        if self._saved:
            return
        write_player_run(self.entry)
        self._saved = True

    def _find_rank(self, difficulty_only: bool) -> tuple[int | None, int]:
        """Locate this run's rank and total entries within its difficulty or overall."""
        diff = self.entry.difficulty if difficulty_only else None
        entries = read_leaderboard(difficulty=diff, limit=None)
        total = len(entries)
        for rank, item in enumerate(entries, start=1):
            if (
                abs(item.timestamp - self.entry.timestamp) < 1e-4
                and item.name == self.entry.name
                and item.score == self.entry.score
                and item.difficulty == self.entry.difficulty
                and item.attempts == self.entry.attempts
            ):
                return rank, total
        return None, total

    def _build_ui(self) -> None:
        """Construct the completion summary card, score banner, stat tiles, and buttons."""
        outer = tk.Frame(self, bg=COLORS["bg"])
        outer.place(relx=0.5, rely=0.5, anchor="center")

        card = tk.Frame(
            outer,
            bg=COLORS["surface"],
            highlightthickness=2,
            highlightbackground=COLORS["gold"],
            padx=46,
            pady=32,
        )
        card.pack()

        # Header crest + victory title
        header_row = tk.Frame(card, bg=COLORS["surface"])
        header_row.pack(pady=(0, 14))

        self._hero_photo = self.app.images.get(
            f"{config.CARDS_DIR}/21_World.webp", 72, 96
        )
        if self._hero_photo is not None:
            tk.Label(
                header_row,
                image=self._hero_photo,
                bg=COLORS["surface"],
                bd=0,
            ).pack(side="left", padx=(0, 18))

        title_col = tk.Frame(header_row, bg=COLORS["surface"])
        title_col.pack(side="left")

        tk.Label(
            title_col,
            text="Run Complete",
            bg=COLORS["surface"],
            fg=COLORS["text"],
            font=self.app.fonts.make(28, "bold", "display"),
        ).pack(anchor="w")

        tk.Label(
            title_col,
            text="Saved to leaderboard.",
            bg=COLORS["surface"],
            fg=COLORS["success"],
            font=self.app.fonts.make(10, "bold", "ui"),
        ).pack(anchor="w", pady=(2, 0))

        # Big Final Score banner
        score_box = tk.Frame(
            card,
            bg=COLORS["gold_bg"],
            highlightthickness=1,
            highlightbackground=COLORS["gold"],
            padx=40,
            pady=14,
        )
        score_box.pack(fill="x", pady=(6, 18))

        tk.Label(
            score_box,
            text="FINAL SCORE",
            bg=COLORS["gold_bg"],
            fg=COLORS["text_muted"],
            font=self.app.fonts.make(9, "bold", "ui"),
        ).pack()

        tk.Label(
            score_box,
            text=str(self.entry.score),
            bg=COLORS["gold_bg"],
            fg=COLORS["gold"],
            font=self.app.fonts.make(38, "bold", "mono"),
        ).pack()

        # Stats summary grid
        stats_grid = tk.Frame(card, bg=COLORS["surface"])
        stats_grid.pack(fill="x", pady=(0, 22))
        stats_grid.columnconfigure(0, weight=1, uniform="stat")
        stats_grid.columnconfigure(1, weight=1, uniform="stat")
        stats_grid.columnconfigure(2, weight=1, uniform="stat")

        diff_rank_text = (
            f"#{self._diff_rank} of {self._diff_total}"
            if self._diff_rank is not None
            else "—"
        )
        overall_rank_text = (
            f"#{self._overall_rank} of {self._overall_total}"
            if self._overall_rank is not None
            else "—"
        )

        tiles = [
            ("PLAYER", self.entry.name, COLORS["text"]),
            (
                "DIFFICULTY",
                f"{self.entry.difficulty.label} (×{self.entry.difficulty.multiplier})",
                COLORS["accent"],
            ),
            ("COMPLETION TIME", format_time(self.entry.time_seconds), COLORS["text"]),
            ("TOTAL ATTEMPTS", str(self.entry.attempts), COLORS["text"]),
            (
                f"{self.entry.difficulty.label.upper()} RANK",
                diff_rank_text,
                COLORS["gold"],
            ),
            ("OVERALL RANK", overall_rank_text, COLORS["gold"]),
        ]

        for idx, (label, value, fg) in enumerate(tiles):
            row, col = divmod(idx, 3)
            tile = tk.Frame(
                stats_grid,
                bg=COLORS["surface_alt"],
                highlightthickness=1,
                highlightbackground=COLORS["border"],
                padx=16,
                pady=12,
            )
            tile.grid(row=row, column=col, sticky="nsew", padx=5, pady=5)

            tk.Label(
                tile,
                text=label,
                bg=COLORS["surface_alt"],
                fg=COLORS["text_dim"],
                font=self.app.fonts.make(8, "bold", "ui"),
            ).pack()
            tk.Label(
                tile,
                text=value,
                bg=COLORS["surface_alt"],
                fg=fg,
                font=self.app.fonts.make(13, "bold", "mono"),
            ).pack(pady=(3, 0))

        # Action buttons
        btn_row = tk.Frame(card, bg=COLORS["surface"])
        btn_row.pack(fill="x", pady=(4, 0))

        VelvetButton(
            btn_row,
            text="Play Again",
            command=self._on_play_again,
            variant="primary",
            font=self.app.fonts.make(12, "bold", "ui"),
            padx=22,
            pady=10,
        ).pack(side="left", expand=True, fill="x", padx=(0, 8))

        VelvetButton(
            btn_row,
            text="Change Difficulty",
            command=self._on_change_difficulty,
            variant="secondary",
            font=self.app.fonts.make(12, "bold", "ui"),
            padx=22,
            pady=10,
        ).pack(side="left", expand=True, fill="x", padx=4)

        VelvetButton(
            btn_row,
            text="Main Menu",
            command=self._on_main_menu,
            variant="ghost",
            font=self.app.fonts.make(12, "bold", "ui"),
            padx=22,
            pady=10,
        ).pack(side="left", expand=True, fill="x", padx=(8, 0))

    def _on_play_again(self) -> None:
        """Start a new game keeping the same player name and difficulty."""
        self.app.audio.play_sfx("cards_flipping")
        self.app.start_game(self.entry.name, self.entry.difficulty)

    def _on_change_difficulty(self) -> None:
        """Return to Game Setup with the name field cleared and difficulty selected."""
        self.app.audio.play_sfx("picking_card")
        self.app.show_setup(
            initial_name="",
            initial_difficulty=self.entry.difficulty,
        )

    def _on_main_menu(self) -> None:
        """Return to the Home screen."""
        self.app.audio.play_sfx("picking_card")
        self.app.show_home()
