"""Home screen with navigation menu and filterable Top-10 leaderboard."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING

import config
from matching_game.core.models import Difficulty
from matching_game.core.storage import read_leaderboard
from matching_game.gui.theme import (
    COLORS,
    VelvetButton,
    format_time,
    format_timestamp,
)

if TYPE_CHECKING:
    from matching_game.gui.app import App


class HomeView(tk.Frame):
    """Main landing screen containing navigation actions and leaderboard panel."""

    _FILTERS: tuple[tuple[str, str], ...] = (
        ("All", "ALL"),
        ("Easy", "EASY"),
        ("Medium", "MEDIUM"),
        ("Hard", "HARD"),
    )

    def __init__(self, master: tk.Misc, app: App) -> None:
        """Build the Home view and populate the initial top-10 leaderboard."""
        super().__init__(master, bg=COLORS["bg"])
        self.app = app
        self._filter_var = tk.StringVar(value="ALL")
        self._filter_pills: dict[str, tk.Frame] = {}
        self._card_photos: list[object] = []

        self._build_ui()
        self.refresh_leaderboard()

    def _build_ui(self) -> None:
        """Construct the navigation menu column and filterable leaderboard panel."""
        content = tk.Frame(self, bg=COLORS["bg"])
        content.pack(fill="both", expand=True, padx=28, pady=24)

        content.columnconfigure(0, weight=0, minsize=310)
        content.columnconfigure(1, weight=1)
        content.rowconfigure(0, weight=1)

        # Left column: Hero card artwork + Title + Menu buttons
        left_panel = tk.Frame(
            content,
            bg=COLORS["surface"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            padx=26,
            pady=24,
        )
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 20))

        # Spacer pushes card images + title down to sit cleanly above buttons
        tk.Frame(left_panel, bg=COLORS["surface"]).pack(fill="both", expand=True)

        # Tarot emblem preview (3 fanned-style card thumbnails)
        emblem_row = tk.Frame(left_panel, bg=COLORS["surface"])
        emblem_row.pack(pady=(0, 18))

        back_photo = self.app.images.get(config.CARDS_BACK_PATH, 108, 150)
        fool_photo = self.app.images.get(f"{config.CARDS_DIR}/0_Fool.webp", 88, 120)
        world_photo = self.app.images.get(f"{config.CARDS_DIR}/21_World.webp", 88, 120)

        for photo, pad_top in (
            (fool_photo, 18),
            (back_photo, 0),
            (world_photo, 18),
        ):
            if photo is not None:
                self._card_photos.append(photo)
                tk.Label(
                    emblem_row,
                    image=photo,
                    bg=COLORS["surface"],
                    bd=0,
                ).pack(side="left", padx=3, pady=(pad_top, 0))

        tk.Label(
            left_panel,
            text="Velvet Arcana",
            bg=COLORS["surface"],
            fg=COLORS["text"],
            font=self.app.fonts.make(24, "bold", "display"),
        ).pack(pady=(2, 2))

        tk.Label(
            left_panel,
            text="MEMORY MATCH",
            bg=COLORS["surface"],
            fg=COLORS["gold"],
            font=self.app.fonts.make(10, "bold", "ui"),
        ).pack(pady=(0, 28))

        btn_stack = tk.Frame(left_panel, bg=COLORS["surface"])
        btn_stack.pack(fill="x", pady=(0, 8))

        VelvetButton(
            btn_stack,
            text="Start Game",
            command=self._on_start,
            variant="primary",
            font=self.app.fonts.make(13, "bold", "ui"),
            pady=12,
        ).pack(fill="x", pady=(0, 10))

        VelvetButton(
            btn_stack,
            text="About & Rules",
            command=self._on_about,
            variant="secondary",
            font=self.app.fonts.make(12, "bold", "ui"),
            pady=10,
        ).pack(fill="x", pady=(0, 10))

        VelvetButton(
            btn_stack,
            text="Exit Game",
            command=self._on_exit,
            variant="danger",
            font=self.app.fonts.make(12, "bold", "ui"),
            pady=10,
        ).pack(fill="x")

        tk.Frame(left_panel, bg=COLORS["surface"]).pack(fill="both", expand=True)

        # Right column: Leaderboard panel (Top 10)
        board_panel = tk.Frame(
            content,
            bg=COLORS["surface"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            padx=22,
            pady=22,
        )
        board_panel.grid(row=0, column=1, sticky="nsew")

        header_row = tk.Frame(board_panel, bg=COLORS["surface"])
        header_row.pack(fill="x", pady=(0, 14))

        title_box = tk.Frame(header_row, bg=COLORS["surface"])
        title_box.pack(side="left")

        tk.Label(
            title_box,
            text="Leaderboard",
            bg=COLORS["surface"],
            fg=COLORS["text"],
            font=self.app.fonts.make(18, "bold", "display"),
        ).pack(anchor="w")

        tk.Label(
            title_box,
            text="Top 10",
            bg=COLORS["surface"],
            fg=COLORS["text_muted"],
            font=self.app.fonts.make(10, "normal", "ui"),
        ).pack(anchor="w")

        # Filter Radio Buttons (All | Easy | Medium | Hard)
        filter_bar = tk.Frame(header_row, bg=COLORS["surface"])
        filter_bar.pack(side="right", anchor="s")

        for label, value in self._FILTERS:
            pill = tk.Frame(
                filter_bar,
                bg=COLORS["surface_alt"],
                highlightthickness=1,
                highlightbackground=COLORS["border"],
            )
            pill.pack(side="left", padx=(6, 0))
            rb = tk.Radiobutton(
                pill,
                text=label,
                variable=self._filter_var,
                value=value,
                command=self._on_filter_change,
                indicatoron=False,
                bd=0,
                padx=12,
                pady=5,
                bg=COLORS["surface_alt"],
                fg=COLORS["text_muted"],
                activebackground=COLORS["surface_hover"],
                activeforeground=COLORS["text"],
                selectcolor=COLORS["primary"],
                font=self.app.fonts.make(10, "bold", "ui"),
                cursor="pointinghand",
                highlightthickness=0,
            )
            rb.pack()
            self._filter_pills[value] = pill

        # Table container
        table_frame = tk.Frame(
            board_panel,
            bg=COLORS["surface_alt"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
        )
        table_frame.pack(fill="both", expand=True)

        columns = ("rank", "name", "score", "difficulty", "time", "attempts", "date")
        self._tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            style="Velvet.Treeview",
            selectmode="browse",
        )

        column_specs = [
            ("rank", "Rank", 52, "center", False),
            ("name", "Player Name", 150, "w", True),
            ("score", "Score", 74, "center", False),
            ("difficulty", "Difficulty", 88, "center", False),
            ("time", "Time", 72, "center", False),
            ("attempts", "Attempts", 78, "center", False),
            ("date", "Date / Time", 140, "center", False),
        ]
        for col_id, heading, width, anchor, stretch in column_specs:
            self._tree.heading(col_id, text=heading)
            self._tree.column(
                col_id, width=width, minwidth=48, anchor=anchor, stretch=stretch
            )

        self._tree.tag_configure("odd", background=COLORS["surface_alt"])
        self._tree.tag_configure("even", background="#151E3B")
        self._tree.tag_configure("gold", foreground=COLORS["gold"])

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self._tree.yview,
            style="Velvet.Vertical.TScrollbar",
        )
        self._tree.configure(yscrollcommand=scrollbar.set)

        self._tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self._empty_label = tk.Label(
            board_panel,
            text="",
            bg=COLORS["surface"],
            fg=COLORS["text_muted"],
            font=self.app.fonts.make(11, "normal", "ui", slant="italic"),
        )
        self._empty_label.pack(pady=(12, 0), anchor="w")

        self._update_filter_styles()

    def _update_filter_styles(self) -> None:
        """Highlight the currently selected leaderboard difficulty filter pill."""
        selected = self._filter_var.get()
        for value, pill in self._filter_pills.items():
            rb = pill.winfo_children()[0]
            if value == selected:
                pill.configure(highlightbackground=COLORS["accent"])
                rb.configure(
                    bg=COLORS["primary"],
                    fg=COLORS["text"],
                    selectcolor=COLORS["primary"],
                )
            else:
                pill.configure(highlightbackground=COLORS["border"])
                rb.configure(
                    bg=COLORS["surface_alt"],
                    fg=COLORS["text_muted"],
                    selectcolor=COLORS["surface_alt"],
                )

    def _selected_difficulty(self) -> Difficulty | None:
        """Return the selected `Difficulty` filter, or `None` for all runs."""
        val = self._filter_var.get()
        if val == "ALL":
            return None
        return Difficulty[val]

    def _on_filter_change(self) -> None:
        """Update filter styling and reload leaderboard rows when filter changes."""
        self.app.audio.play_sfx("picking_card")
        self._update_filter_styles()
        self.refresh_leaderboard()

    def refresh_leaderboard(self) -> None:
        """Load the top 10 matching runs from CSV and refresh the Treeview rows."""
        for item in self._tree.get_children():
            self._tree.delete(item)

        difficulty = self._selected_difficulty()
        entries = read_leaderboard(difficulty=difficulty, limit=10)

        for rank, entry in enumerate(entries, start=1):
            tags = ["even" if rank % 2 == 0 else "odd"]
            if rank == 1:
                tags.append("gold")
            self._tree.insert(
                "",
                "end",
                values=(
                    f"#{rank}",
                    entry.name,
                    entry.score,
                    entry.difficulty.label,
                    format_time(entry.time_seconds),
                    entry.attempts,
                    format_timestamp(entry.timestamp),
                ),
                tags=tuple(tags),
            )

        if not entries:
            scope = "any difficulty" if difficulty is None else difficulty.label
            self._empty_label.configure(text=f"No scores for {scope} yet.")
        else:
            self._empty_label.configure(text="")

    def _on_start(self) -> None:
        """Navigate to the Game Setup screen."""
        self.app.audio.play_sfx("picking_card")
        self.app.show_setup()

    def _on_about(self) -> None:
        """Navigate to the About & Rules screen."""
        self.app.audio.play_sfx("picking_card")
        self.app.show_about()

    def _on_exit(self) -> None:
        """Exit the application cleanly."""
        self.app.audio.play_sfx("picking_card")
        self.app.exit_app()
