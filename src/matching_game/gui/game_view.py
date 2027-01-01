"""Active gameplay screen wired directly to MemoryGame."""

from __future__ import annotations

import tkinter as tk
from typing import TYPE_CHECKING, ClassVar

import config
from matching_game.core.game import MemoryGame
from matching_game.core.models import Card, CardState, Difficulty
from matching_game.gui.theme import (
    COLORS,
    VelvetButton,
    display_arcana_name,
    format_time,
)

if TYPE_CHECKING:
    from matching_game.gui.app import App


class GameView(tk.Frame):
    """Interactive card-matching board with Arcana tracker, HUD, and controls."""

    MISMATCH_DELAY_MS = 850
    WIN_TRANSITION_MS = 950
    TIMER_TICK_MS = 200

    # Card image dimensions chosen so all grids fit cleanly inside 940x760+ windows
    _CARD_SIZES: ClassVar[dict[Difficulty, tuple[int, int]]] = {
        Difficulty.EASY: (102, 136),
        Difficulty.MEDIUM: (78, 104),
        Difficulty.HARD: (78, 104),
    }

    def __init__(
        self,
        master: tk.Misc,
        app: App,
        player_name: str,
        difficulty: Difficulty,
    ) -> None:
        """Create a new `MemoryGame` session and build the gameplay screen."""
        super().__init__(master, bg=COLORS["bg"])
        self.app = app
        self.player_name = player_name
        self.difficulty = difficulty
        self.game = MemoryGame(difficulty)

        self._card_w, self._card_h = self._CARD_SIZES[difficulty]
        self._card_back_photo = self.app.images.get(
            config.CARDS_BACK_PATH, self._card_w, self._card_h
        )
        self._card_photos: dict[str, object] = {}

        self._mismatch_after_id: str | None = None
        self._timer_after_id: str | None = None
        self._win_after_id: str | None = None

        self._tracker_slots: list[tuple[tk.Frame, tk.Label]] = []
        self._stat_labels: dict[str, tk.Label] = {}
        self._card_widgets: list[list[tuple[tk.Frame, tk.Label]]] = []

        self._build_ui()
        self._build_board_widgets()
        self._refresh_all()

    def _build_ui(self) -> None:
        """Construct the Arcana tracker, HUD stats bar, board host, and controls."""
        wrapper = tk.Frame(self, bg=COLORS["bg"])
        wrapper.pack(fill="both", expand=True, padx=24, pady=12)

        # 1. Top Arcana Tracker List
        tracker_panel = tk.Frame(
            wrapper,
            bg=COLORS["surface"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            padx=14,
            pady=8,
        )
        tracker_panel.pack(fill="x", pady=(0, 8))

        tracker_header = tk.Frame(tracker_panel, bg=COLORS["surface"])
        tracker_header.pack(fill="x", pady=(0, 5))

        tk.Label(
            tracker_header,
            text="ARCANA TRACKER",
            bg=COLORS["surface"],
            fg=COLORS["gold"],
            font=self.app.fonts.make(9, "bold", "ui"),
        ).pack(side="left")

        tk.Label(
            tracker_header,
            text="?? Unseen   ·   Dimmed Seen   ·   Lit Matched",
            bg=COLORS["surface"],
            fg=COLORS["text_dim"],
            font=self.app.fonts.make(9, "normal", "ui"),
        ).pack(side="right")

        slots_grid = tk.Frame(tracker_panel, bg=COLORS["surface"])
        slots_grid.pack(fill="x")

        total_pairs = self.difficulty.pairs
        slots_per_row = 6 if total_pairs == 12 else total_pairs
        for c in range(slots_per_row):
            slots_grid.columnconfigure(c, weight=1, uniform="tracker")

        for idx in range(total_pairs):
            row, col = divmod(idx, slots_per_row)
            slot_frame = tk.Frame(
                slots_grid,
                bg=COLORS["surface_alt"],
                highlightthickness=1,
                highlightbackground=COLORS["border"],
                padx=6,
                pady=4,
            )
            slot_frame.grid(row=row, column=col, sticky="ew", padx=3, pady=2)
            slot_label = tk.Label(
                slot_frame,
                text="??",
                bg=COLORS["surface_alt"],
                fg=COLORS["text_dim"],
                font=self.app.fonts.make(9, "bold", "ui"),
            )
            slot_label.pack()
            self._tracker_slots.append((slot_frame, slot_label))

        # 2. HUD / Stats Bar
        hud_panel = tk.Frame(
            wrapper,
            bg=COLORS["surface"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            padx=16,
            pady=8,
        )
        hud_panel.pack(fill="x", pady=(0, 8))

        stats_specs = [
            ("player", "PLAYER", COLORS["text"]),
            ("matched", "MATCHED", COLORS["success"]),
            ("remaining", "REMAINING", COLORS["text"]),
            ("attempts", "ATTEMPTS", COLORS["text"]),
            ("score", "SCORE", COLORS["accent"]),
            ("streak", "STREAK", COLORS["gold"]),
            ("time", "TIME", COLORS["text"]),
        ]
        for idx, (key, caption, fg_color) in enumerate(stats_specs):
            cell = tk.Frame(hud_panel, bg=COLORS["surface"])
            cell.pack(side="left", expand=True, fill="x")
            tk.Label(
                cell,
                text=caption,
                bg=COLORS["surface"],
                fg=COLORS["text_dim"],
                font=self.app.fonts.make(8, "bold", "ui"),
            ).pack()
            val_label = tk.Label(
                cell,
                text="—",
                bg=COLORS["surface"],
                fg=fg_color,
                font=self.app.fonts.make(12, "bold", "mono"),
            )
            val_label.pack()
            self._stat_labels[key] = val_label

            if idx < len(stats_specs) - 1:
                tk.Frame(hud_panel, bg=COLORS["border"], width=1).pack(
                    side="left", fill="y", pady=2
                )

        # 3. Card Grid Area (centered)
        board_outer = tk.Frame(wrapper, bg=COLORS["bg"])
        board_outer.pack(fill="both", expand=True)

        self._board_frame = tk.Frame(board_outer, bg=COLORS["bg"])
        self._board_frame.place(relx=0.5, rely=0.5, anchor="center")

        # 4. Status strip + Bottom controls
        bottom_bar = tk.Frame(wrapper, bg=COLORS["bg"])
        bottom_bar.pack(fill="x", side="bottom", pady=(8, 0))

        self._status_label = tk.Label(
            bottom_bar,
            text="",
            bg=COLORS["bg"],
            fg=COLORS["text_muted"],
            font=self.app.fonts.make(10, "bold", "ui"),
        )
        self._status_label.pack(side="left", padx=(4, 12))

        controls = tk.Frame(bottom_bar, bg=COLORS["bg"])
        controls.pack(side="right")

        VelvetButton(
            controls,
            text="Restart",
            command=self._on_restart,
            variant="gold",
            font=self.app.fonts.make(10, "bold", "ui"),
            padx=16,
            pady=7,
        ).pack(side="left", padx=(0, 8))

        VelvetButton(
            controls,
            text="← Back",
            command=self._on_back,
            variant="secondary",
            font=self.app.fonts.make(10, "bold", "ui"),
            padx=16,
            pady=7,
        ).pack(side="left", padx=(0, 8))

        VelvetButton(
            controls,
            text="Main Menu",
            command=self._on_main_menu,
            variant="ghost",
            font=self.app.fonts.make(10, "bold", "ui"),
            padx=16,
            pady=7,
        ).pack(side="left")

    def _build_board_widgets(self) -> None:
        """Create card tile widgets and preload card face images for the active board."""
        for child in self._board_frame.winfo_children():
            child.destroy()
        self._card_widgets = []
        self._card_photos.clear()

        pad = 5 if self.difficulty == Difficulty.EASY else 4
        for r, row in enumerate(self.game.board):
            row_widgets: list[tuple[tk.Frame, tk.Label]] = []
            for c, card in enumerate(row):
                # Preload front image for instant zero-lag flips
                front_photo = self.app.images.get(
                    card.image_path, self._card_w, self._card_h
                )
                if front_photo is not None:
                    self._card_photos[card.image_path] = front_photo

                frame = tk.Frame(
                    self._board_frame,
                    bg=COLORS["surface_alt"],
                    highlightthickness=2,
                    highlightbackground=COLORS["border"],
                    padx=2,
                    pady=2,
                    cursor="pointinghand",
                )
                frame.grid(row=r, column=c, padx=pad, pady=pad)

                label = tk.Label(
                    frame,
                    bg=COLORS["surface_alt"],
                    bd=0,
                    cursor="pointinghand",
                )
                label.pack()

                for w in (frame, label):
                    w.bind(
                        "<Button-1>", lambda _e, rr=r, cc=c: self._on_card_click(rr, cc)
                    )
                    w.bind(
                        "<Enter>",
                        lambda _e, rr=r, cc=c: self._on_card_hover(rr, cc, True),
                    )
                    w.bind(
                        "<Leave>",
                        lambda _e, rr=r, cc=c: self._on_card_hover(rr, cc, False),
                    )

                row_widgets.append((frame, label))
            self._card_widgets.append(row_widgets)

    def _on_card_hover(self, r: int, c: int, entering: bool) -> None:
        """Highlight hidden cards on hover when gameplay input is unlocked."""
        if self.game.is_won or self._mismatch_after_id is not None:
            return
        card = self.game.board[r][c]
        if card.card_state != CardState.HIDDEN:
            return
        frame, _label = self._card_widgets[r][c]
        frame.configure(
            highlightbackground=COLORS["accent"] if entering else COLORS["border"]
        )

    def _render_card(self, r: int, c: int) -> None:
        """Sync one card widget's image, border, and cursor with its `CardState`."""
        card = self.game.board[r][c]
        frame, label = self._card_widgets[r][c]

        if card.card_state == CardState.HIDDEN:
            if self._card_back_photo is not None:
                label.configure(image=self._card_back_photo, text="", width=0, height=0)
            else:
                label.configure(
                    text="?",
                    fg=COLORS["gold"],
                    font=self.app.fonts.make(18, "bold", "display"),
                    width=8,
                    height=5,
                )
            frame.configure(
                bg=COLORS["surface_alt"],
                highlightbackground=COLORS["border"],
                cursor="pointinghand",
            )
            label.configure(bg=COLORS["surface_alt"], cursor="pointinghand")
        else:
            front_photo = self._card_photos.get(card.image_path)
            if front_photo is not None:
                label.configure(image=front_photo, text="", width=0, height=0)
            else:
                label.configure(
                    text=display_arcana_name(card.name),
                    fg=COLORS["text"],
                    font=self.app.fonts.make(9, "bold", "ui"),
                    width=10,
                    height=5,
                )
            if card.card_state == CardState.MATCHED:
                frame.configure(
                    bg=COLORS["success_bg"],
                    highlightbackground=COLORS["success"],
                    cursor="arrow",
                )
                label.configure(bg=COLORS["success_bg"], cursor="arrow")
            else:
                frame.configure(
                    bg="#1D2F5E",
                    highlightbackground=COLORS["gold"],
                    cursor="arrow",
                )
                label.configure(bg="#1D2F5E", cursor="arrow")

    def _refresh_board(self) -> None:
        """Re-render every card tile on the board."""
        for r in range(self.difficulty.rows):
            for c in range(self.difficulty.cols):
                self._render_card(r, c)

    def _refresh_tracker(self) -> None:
        """Update the top Arcana tracker slots for unseen, seen, and matched cards."""
        items = list(self.game.cards_tracker.items())
        for idx, (slot_frame, slot_label) in enumerate(self._tracker_slots):
            if idx < len(items):
                name, state = items[idx]
                pretty = display_arcana_name(name)
                if state == CardState.MATCHED:
                    slot_frame.configure(
                        bg=COLORS["success_bg"],
                        highlightbackground=COLORS["success"],
                    )
                    slot_label.configure(
                        text=pretty,
                        bg=COLORS["success_bg"],
                        fg=COLORS["text"],
                        font=self.app.fonts.make(9, "bold", "ui"),
                    )
                else:
                    # Seen, not yet matched -> greyed out
                    slot_frame.configure(
                        bg=COLORS["surface_alt"],
                        highlightbackground=COLORS["border"],
                    )
                    slot_label.configure(
                        text=pretty,
                        bg=COLORS["surface_alt"],
                        fg=COLORS["text_seen"],
                        font=self.app.fonts.make(9, "normal", "ui", slant="italic"),
                    )
            else:
                slot_frame.configure(
                    bg=COLORS["surface_alt"],
                    highlightbackground=COLORS["border"],
                )
                slot_label.configure(
                    text="??",
                    bg=COLORS["surface_alt"],
                    fg=COLORS["text_dim"],
                    font=self.app.fonts.make(9, "bold", "ui"),
                )

    def _refresh_stats(self) -> None:
        """Refresh HUD counters for player, matched, remaining, attempts, score, streak, and time."""
        display_name = (
            self.player_name
            if len(self.player_name) <= 12
            else self.player_name[:11] + "…"
        )
        self._stat_labels["player"].configure(text=display_name)
        self._stat_labels["matched"].configure(
            text=f"{self.game.matched_pairs}/{self.difficulty.pairs}"
        )
        self._stat_labels["remaining"].configure(text=str(self.game.remaining_pairs))
        self._stat_labels["attempts"].configure(text=str(self.game.attempts))
        self._stat_labels["score"].configure(text=str(self.game.score))
        self._stat_labels["streak"].configure(
            text=f"×{self.game.streak}" if self.game.streak > 0 else "0",
            fg=COLORS["gold"] if self.game.streak > 0 else COLORS["text_muted"],
        )
        self._stat_labels["time"].configure(text=format_time(self.game.elapsed_time))

    def _set_status(self, text: str, color: str | None = None) -> None:
        """Update the gameplay status message strip with optional text color."""
        self._status_label.configure(text=text, fg=color or COLORS["text_muted"])

    def _refresh_all(self) -> None:
        """Refresh board, tracker, stats, and initial prompt message together."""
        self._refresh_board()
        self._refresh_tracker()
        self._refresh_stats()
        if self.game.start_time is None:
            self._set_status(
                f"{self.difficulty.label} ({self.difficulty.rows}×{self.difficulty.cols}, ×{self.difficulty.multiplier}) — Click any card to start the timer.",
                COLORS["text_muted"],
            )

    def _start_timer_loop(self) -> None:
        """Begin periodic HUD elapsed-time updates once the first card is flipped."""
        if self._timer_after_id is not None or self.game.is_won:
            return
        self._tick_timer()

    def _tick_timer(self) -> None:
        """Update the displayed timer and schedule the next tick while playing."""
        if self.game.is_won:
            self._timer_after_id = None
            return
        self._stat_labels["time"].configure(text=format_time(self.game.elapsed_time))
        self._timer_after_id = self.after(self.TIMER_TICK_MS, self._tick_timer)

    def _on_card_click(self, r: int, c: int) -> None:
        """Handle card clicks, match evaluation, mismatch lock delay, and win transition."""
        if (
            self.game.is_won
            or self._mismatch_after_id is not None
            or self._win_after_id is not None
        ):
            return

        if not self.game.flip_card(r, c):
            return

        # Timer strictly begins on the first valid card flip (handled by MemoryGame)
        if self._timer_after_id is None:
            self._start_timer_loop()

        self._render_card(r, c)
        self._refresh_tracker()

        if len(self.game.revealed_cards) == 1:
            self.app.audio.play_sfx("picking_card")
            card_name = display_arcana_name(self.game.revealed_cards[0].name)
            self._set_status(
                f"Revealed {card_name}. Pick a second card.", COLORS["accent"]
            )
            return

        card_1, card_2 = self.game.revealed_cards
        if card_1.number == card_2.number:
            gain = 1 + self.game.streak
            self.game.check_cards(card_1, card_2)
            self._refresh_board()
            self._refresh_tracker()
            self._refresh_stats()

            if self.game.is_won:
                self._stop_timer()
                self.app.audio.play_sfx("win")
                self._set_status(
                    f"All {self.difficulty.pairs} Arcana matched! Calculating final score…",
                    COLORS["gold"],
                )
                entry = self.game.build_entry(self.player_name)
                if entry is not None:
                    self._win_after_id = self.after(
                        self.WIN_TRANSITION_MS,
                        lambda e=entry: self._go_to_results(e),
                    )
            else:
                self.app.audio.play_sfx("match")
                self._set_status(
                    f"Match! {display_arcana_name(card_1.name)}  (+{gain} pts, streak {self.game.streak})",
                    COLORS["success"],
                )
        else:
            self.app.audio.play_sfx("mismatch")
            self._set_status(
                f"No match: {display_arcana_name(card_1.name)} ≠ {display_arcana_name(card_2.name)}",
                COLORS["danger"],
            )
            self._mismatch_after_id = self.after(
                self.MISMATCH_DELAY_MS,
                lambda c1=card_1, c2=card_2: self._resolve_mismatch(c1, c2),
            )

    def _resolve_mismatch(self, card_1: Card, card_2: Card) -> None:
        """Hide a mismatched pair after the delay, update score/stats, and unlock input."""
        self._mismatch_after_id = None
        if self.game.is_won:
            return
        self.game.check_cards(card_1, card_2)
        self._refresh_board()
        self._refresh_stats()
        self._set_status(
            "Mismatch penalty: −1 pt, streak reset. Try again!", COLORS["text_muted"]
        )

    def _go_to_results(self, entry) -> None:
        """Transition to the Results screen with the completed run entry."""
        self._win_after_id = None
        self.app.show_results(entry, save_run=True)

    def _stop_timer(self) -> None:
        """Cancel the periodic elapsed-time display callback if scheduled."""
        if self._timer_after_id is not None:
            try:
                self.after_cancel(self._timer_after_id)
            except tk.TclError:
                pass
            self._timer_after_id = None

    def _cancel_timers(self) -> None:
        """Cancel all pending timer, mismatch-hide, and win-transition callbacks."""
        self._stop_timer()
        for attr in ("_mismatch_after_id", "_win_after_id"):
            after_id = getattr(self, attr)
            if after_id is not None:
                try:
                    self.after_cancel(after_id)
                except tk.TclError:
                    pass
                setattr(self, attr, None)

    def _on_restart(self) -> None:
        """Cancel pending timers, reset game state, reshuffle cards, and refresh UI."""
        self._cancel_timers()
        self.app.audio.play_sfx("cards_flipping")
        self.game.reset()
        self._build_board_widgets()
        self._refresh_all()

    def _on_back(self) -> None:
        """Cancel pending timers and return to Game Setup with a cleared name field."""
        self._cancel_timers()
        self.app.audio.play_sfx("picking_card")
        self.app.show_setup(
            initial_name="",
            initial_difficulty=self.difficulty,
        )

    def _on_main_menu(self) -> None:
        """Cancel pending timers and return to the Home screen."""
        self._cancel_timers()
        self.app.audio.play_sfx("picking_card")
        self.app.show_home()

    def cleanup(self) -> None:
        """Cancel all pending Tkinter after() callbacks before view destruction."""
        self._cancel_timers()
