"""About and Rules screen with larger readable text, flat layout, and trackpad scroll."""

from __future__ import annotations

import tkinter as tk
import webbrowser
from tkinter import ttk
from typing import TYPE_CHECKING

import config
from matching_game.core.models import Difficulty
from matching_game.gui.theme import COLORS, GITHUB_URL, VelvetButton

if TYPE_CHECKING:
    from matching_game.gui.app import App

# Higher-contrast secondary grey strictly for this screen (keeps theme.py unchanged)
_TEXT_SECONDARY = "#C2CEE0"


class AboutView(tk.Frame):
    """Readable rules screen matching the other screens' scale with smooth trackpad scroll."""

    CARD_W = 58
    CARD_H = 77
    PAGE_PAD_X = 48

    # Strict 3-size hierarchy below the 24pt page title (matching Home/Setup scale)
    SIZE_HEADING = 15
    SIZE_BODY = 12
    SIZE_SMALL = 10

    def __init__(self, master: tk.Misc, app: App) -> None:
        """Initialize the About & Rules view and register scroll handlers."""
        super().__init__(master, bg=COLORS["bg"])
        self.app = app
        self._photos: list[object] = []
        self._formula_open = False
        self._scrollbar_visible = False
        self._can_scroll = False
        self._wheel_bindings: list[str] = []

        self._build_ui()
        self._bind_scroll_events()

    def _build_ui(self) -> None:
        """Build the header, auto-scrolling canvas host, and all content sections."""
        # Fixed header (matching HomeView / SetupView scale)
        header = tk.Frame(self, bg=COLORS["bg"], padx=self.PAGE_PAD_X, pady=8)
        header.pack(fill="x", side="top")

        tk.Label(
            header,
            text="About & Rules",
            bg=COLORS["bg"],
            fg=COLORS["text"],
            font=self.app.fonts.make(24, "bold", "display"),
        ).pack(side="left")

        VelvetButton(
            header,
            text="← Back",
            command=self._on_back,
            variant="secondary",
            font=self.app.fonts.make(self.SIZE_BODY, "bold", "ui"),
            padx=16,
            pady=6,
        ).pack(side="right")

        # Scrollable body host (scrollbar appears automatically when content overflows)
        body_host = tk.Frame(self, bg=COLORS["bg"])
        body_host.pack(fill="both", expand=True)

        self._canvas = tk.Canvas(
            body_host,
            bg=COLORS["bg"],
            highlightthickness=0,
            bd=0,
            yscrollincrement=1,  # pixel-level scrolling for smooth trackpad gestures
        )
        self._scrollbar = ttk.Scrollbar(
            body_host,
            orient="vertical",
            command=self._canvas.yview,
            style="Velvet.Vertical.TScrollbar",
        )
        self._canvas.configure(yscrollcommand=self._scrollbar.set)
        self._canvas.pack(side="left", fill="both", expand=True)

        self._content = tk.Frame(
            self._canvas,
            bg=COLORS["bg"],
            padx=self.PAGE_PAD_X,
        )
        self._window_id = self._canvas.create_window(
            (0, 0), window=self._content, anchor="nw"
        )

        self._content.bind("<Configure>", self._update_scroll_state)
        self._canvas.bind("<Configure>", self._on_canvas_resize)

        self._build_how_to_play(self._content)
        self._build_reference_tables(self._content)
        self._build_scoring(self._content)
        self._build_credits(self._content)

    def _bind_scroll_events(self) -> None:
        """Bind global trackpad and mouse-wheel scroll events for this screen."""
        # Global bindings so trackpad/wheel works anywhere over the view, cleaned up on exit
        self.bind_all("<TouchpadScroll>", self._on_touchpad_scroll, add="+")
        self.bind_all("<MouseWheel>", self._on_mousewheel, add="+")
        self.bind_all("<Button-4>", self._on_linux_scroll_up, add="+")
        self.bind_all("<Button-5>", self._on_linux_scroll_down, add="+")
        self._wheel_bindings = [
            "<TouchpadScroll>",
            "<MouseWheel>",
            "<Button-4>",
            "<Button-5>",
        ]

    def cleanup(self) -> None:
        """Remove global scroll bindings before this view is destroyed."""
        for seq in self._wheel_bindings:
            try:
                self.unbind_all(seq)
            except tk.TclError:
                pass
        self._wheel_bindings.clear()

    def _section_heading(self, parent: tk.Misc, text: str, top_pad: int = 16) -> None:
        """Pack a styled gold section heading with consistent vertical spacing."""
        tk.Label(
            parent,
            text=text,
            bg=COLORS["bg"],
            fg=COLORS["gold"],
            font=self.app.fonts.make(self.SIZE_HEADING, "bold", "display"),
            anchor="w",
        ).pack(fill="x", pady=(top_pad, 5))

    def _mini_card(
        self,
        parent: tk.Misc,
        image_path: str,
        border_color: str,
        fallback: str,
    ) -> tk.Frame:
        """Render a bordered card thumbnail (or text fallback) for visual rules."""
        frame = tk.Frame(
            parent,
            bg=COLORS["bg"],
            highlightthickness=2,
            highlightbackground=border_color,
            padx=1,
            pady=1,
        )
        photo = self.app.images.get(image_path, self.CARD_W, self.CARD_H)
        if photo is not None:
            self._photos.append(photo)
            tk.Label(frame, image=photo, bg=COLORS["bg"], bd=0).pack()
        else:
            tk.Label(
                frame,
                text=fallback,
                width=7,
                height=5,
                bg=COLORS["surface_alt"],
                fg=COLORS["text"],
                font=self.app.fonts.make(self.SIZE_SMALL, "bold", "ui"),
            ).pack()
        return frame

    def _build_how_to_play(self, parent: tk.Misc) -> None:
        """Build the How to Play intro and three illustrated flip/match/mismatch examples."""
        self._section_heading(parent, "How to Play", top_pad=4)

        tk.Label(
            parent,
            text="All cards start face-down. Match every pair in as few attempts and as little time as possible.",
            bg=COLORS["bg"],
            fg=_TEXT_SECONDARY,
            font=self.app.fonts.make(self.SIZE_BODY, "normal", "ui"),
            anchor="w",
        ).pack(fill="x", pady=(0, 10))

        row = tk.Frame(parent, bg=COLORS["bg"])
        row.pack(fill="x")
        for col in range(3):
            row.columnconfigure(col, weight=1, uniform="step")

        examples = [
            (
                "1. Flip two cards",
                "Timer starts on your first flip.",
                COLORS["text"],
                [
                    (config.CARDS_BACK_PATH, COLORS["border"], "?"),
                    (
                        f"{config.CARDS_DIR}/0_Fool.webp",
                        COLORS["border_bright"],
                        "Fool",
                    ),
                ],
            ),
            (
                "2. Match",
                "Same pair stays revealed on the board.",
                COLORS["success"],
                [
                    (f"{config.CARDS_DIR}/0_Fool.webp", COLORS["success"], "Fool"),
                    (f"{config.CARDS_DIR}/0_Fool.webp", COLORS["success"], "Fool"),
                ],
            ),
            (
                "3. Mismatch",
                "Different cards flip back after a pause.",
                COLORS["danger"],
                [
                    (f"{config.CARDS_DIR}/0_Fool.webp", COLORS["danger"], "Fool"),
                    (f"{config.CARDS_DIR}/13_Death.webp", COLORS["danger"], "Death"),
                ],
            ),
        ]

        for col, (title, line, title_fg, cards) in enumerate(examples):
            cell = tk.Frame(row, bg=COLORS["bg"])
            cell.grid(row=0, column=col, sticky="w", padx=(0, 20))

            pair = tk.Frame(cell, bg=COLORS["bg"])
            pair.pack(anchor="w")
            for img_path, border_c, fallback in cards:
                self._mini_card(pair, img_path, border_c, fallback).pack(
                    side="left", padx=(0, 10)
                )

            tk.Label(
                cell,
                text=title,
                bg=COLORS["bg"],
                fg=title_fg,
                font=self.app.fonts.make(self.SIZE_BODY, "bold", "ui"),
                anchor="w",
            ).pack(anchor="w", pady=(8, 2))

            tk.Label(
                cell,
                text=line,
                bg=COLORS["bg"],
                fg=_TEXT_SECONDARY,
                font=self.app.fonts.make(self.SIZE_SMALL, "normal", "ui"),
                anchor="w",
            ).pack(anchor="w")

    def _build_reference_tables(self, parent: tk.Misc) -> None:
        """Build compact side-by-side Tracker and Boards reference tables."""
        tables = tk.Frame(parent, bg=COLORS["bg"])
        tables.pack(fill="x", pady=(16, 0))
        tables.columnconfigure(0, weight=1, uniform="ref")
        tables.columnconfigure(1, weight=1, uniform="ref")

        # Left column: Tracker compact table
        tracker_col = tk.Frame(tables, bg=COLORS["bg"])
        tracker_col.grid(row=0, column=0, sticky="nw", padx=(0, 28))

        tk.Label(
            tracker_col,
            text="Tracker",
            bg=COLORS["bg"],
            fg=COLORS["gold"],
            font=self.app.fonts.make(self.SIZE_HEADING, "bold", "display"),
            anchor="w",
        ).pack(anchor="w", pady=(0, 8))

        tracker_grid = tk.Frame(tracker_col, bg=COLORS["bg"])
        tracker_grid.pack(anchor="w")

        tracker_rows = [
            ("??", _TEXT_SECONDARY, "roman", "Unseen card"),
            ("Fool", _TEXT_SECONDARY, "italic", "Seen once (still hidden on board)"),
            ("Sun", COLORS["success"], "roman", "Matched pair"),
        ]
        for r, (token, token_fg, slant, meaning) in enumerate(tracker_rows):
            tk.Label(
                tracker_grid,
                text=token,
                width=7,
                anchor="w",
                bg=COLORS["bg"],
                fg=token_fg,
                font=self.app.fonts.make(
                    self.SIZE_BODY,
                    "bold" if token == "Sun" else "normal",
                    "mono",
                    slant=slant,
                ),
            ).grid(row=r, column=0, sticky="w", pady=4)
            tk.Label(
                tracker_grid,
                text=meaning,
                anchor="w",
                bg=COLORS["bg"],
                fg=_TEXT_SECONDARY,
                font=self.app.fonts.make(self.SIZE_BODY, "normal", "ui"),
            ).grid(row=r, column=1, sticky="w", padx=(10, 0), pady=4)

        # Right column: Boards compact table
        boards_col = tk.Frame(tables, bg=COLORS["bg"])
        boards_col.grid(row=0, column=1, sticky="nw")

        tk.Label(
            boards_col,
            text="Boards",
            bg=COLORS["bg"],
            fg=COLORS["gold"],
            font=self.app.fonts.make(self.SIZE_HEADING, "bold", "display"),
            anchor="w",
        ).pack(anchor="w", pady=(0, 8))

        boards_grid = tk.Frame(boards_col, bg=COLORS["bg"])
        boards_grid.pack(anchor="w")

        for c, (heading, w) in enumerate(
            (("Difficulty", 11), ("Grid", 9), ("Pairs", 7), ("Multiplier", 10))
        ):
            tk.Label(
                boards_grid,
                text=heading,
                width=w,
                anchor="w",
                bg=COLORS["bg"],
                fg=_TEXT_SECONDARY,
                font=self.app.fonts.make(self.SIZE_SMALL, "bold", "ui"),
            ).grid(row=0, column=c, sticky="w", pady=(0, 5))

        for r, diff in enumerate(Difficulty, start=1):
            values = (
                diff.label,
                f"{diff.rows} × {diff.cols}",
                str(diff.pairs),
                f"×{diff.multiplier}",
            )
            for c, val in enumerate(values):
                tk.Label(
                    boards_grid,
                    text=val,
                    anchor="w",
                    bg=COLORS["bg"],
                    fg=COLORS["text"],
                    font=self.app.fonts.make(
                        self.SIZE_BODY,
                        "bold" if c == 0 else "normal",
                        "mono" if c > 0 else "ui",
                    ),
                ).grid(row=r, column=c, sticky="w", pady=3)

    def _build_scoring(self, parent: tk.Misc) -> None:
        """Build the streak summary line and collapsible final score formula panel."""
        self._section_heading(parent, "Scoring", top_pad=16)

        tk.Label(
            parent,
            text=(
                "Consecutive matches add +1, +2, +3, and so on; a mismatch "
                "subtracts 1 and resets the streak (the score never drops below 0)."
            ),
            bg=COLORS["bg"],
            fg=COLORS["text"],
            font=self.app.fonts.make(self.SIZE_BODY, "normal", "ui"),
            anchor="w",
            justify="left",
            wraplength=980,
        ).pack(fill="x", pady=(0, 6))

        # Single compact inline sequence replacing the 5-box strip
        seq = tk.Frame(parent, bg=COLORS["bg"])
        seq.pack(anchor="w", pady=(0, 10))

        tk.Label(
            seq,
            text="Example:",
            bg=COLORS["bg"],
            fg=_TEXT_SECONDARY,
            font=self.app.fonts.make(self.SIZE_BODY, "normal", "ui"),
        ).pack(side="left", padx=(0, 10))

        tokens = [
            ("Match +1", COLORS["success"], "bold"),
            ("→", _TEXT_SECONDARY, "normal"),
            ("Match +2", COLORS["success"], "bold"),
            ("→", _TEXT_SECONDARY, "normal"),
            ("Match +3", COLORS["success"], "bold"),
            ("→", _TEXT_SECONDARY, "normal"),
            ("Mismatch −1", COLORS["danger"], "bold"),
            ("→", _TEXT_SECONDARY, "normal"),
            ("Match +1", COLORS["success"], "bold"),
            ("  (score: 6)", COLORS["text"], "normal"),
        ]
        for text, fg, weight in tokens:
            tk.Label(
                seq,
                text=text,
                bg=COLORS["bg"],
                fg=fg,
                font=self.app.fonts.make(self.SIZE_BODY, weight, "mono"),
            ).pack(side="left", padx=(0, 4))

        # Collapsible final score section (closed by default)
        self._toggle_label = tk.Label(
            parent,
            text="▸ How is the final score calculated?",
            bg=COLORS["bg"],
            fg=COLORS["accent"],
            font=self.app.fonts.make(self.SIZE_BODY, "bold", "ui"),
            cursor="pointinghand",
            anchor="w",
        )
        self._toggle_label.pack(anchor="w", pady=(2, 0))
        self._toggle_label.bind("<Button-1>", self._toggle_formula)
        self._toggle_label.bind(
            "<Enter>", lambda _e: self._toggle_label.configure(fg=COLORS["text"])
        )
        self._toggle_label.bind(
            "<Leave>", lambda _e: self._toggle_label.configure(fg=COLORS["accent"])
        )

        self._formula_panel = tk.Frame(parent, bg=COLORS["bg"], padx=20, pady=12)

        tk.Label(
            self._formula_panel,
            text="Final Score = round( max(0, Play Score) × M × 0.9 ^ (t / 60) )",
            bg=COLORS["bg"],
            fg=COLORS["text"],
            font=self.app.fonts.make(self.SIZE_BODY, "bold", "mono"),
            anchor="w",
        ).pack(anchor="w", pady=(0, 10))

        vars_grid = tk.Frame(self._formula_panel, bg=COLORS["bg"])
        vars_grid.pack(anchor="w", pady=(0, 10))

        var_defs = [
            (
                "Play Score",
                "Live score when the final pair is matched (never below 0).",
            ),
            ("M", "Difficulty multiplier (Easy = 1, Medium = 2, Hard = 3)."),
            ("t", "Total elapsed time in seconds since your first card flip."),
            ("0.9^(t/60)", "Continuous time decay (−10% for every 60 seconds)."),
        ]
        for r, (symbol, desc) in enumerate(var_defs):
            tk.Label(
                vars_grid,
                text=symbol,
                width=12,
                anchor="w",
                bg=COLORS["bg"],
                fg=COLORS["text"],
                font=self.app.fonts.make(self.SIZE_SMALL, "bold", "mono"),
            ).grid(row=r, column=0, sticky="w", pady=3)
            tk.Label(
                vars_grid,
                text=desc,
                anchor="w",
                bg=COLORS["bg"],
                fg=_TEXT_SECONDARY,
                font=self.app.fonts.make(self.SIZE_SMALL, "normal", "ui"),
            ).grid(row=r, column=1, sticky="w", padx=(10, 0), pady=3)

        tk.Label(
            self._formula_panel,
            text=(
                "Example: Easy (M = 1), Play Score = 12, t = 90s (1.5 min)  "
                "→  round(12 × 1 × 0.9^1.5) = 10"
            ),
            bg=COLORS["bg"],
            fg=COLORS["text"],
            font=self.app.fonts.make(self.SIZE_SMALL, "normal", "mono"),
            anchor="w",
        ).pack(anchor="w")

    def _build_credits(self, parent: tk.Misc) -> None:
        """Build the attribution, GitHub link, and tech stack footer section."""
        self._section_heading(parent, "Credits", top_pad=16)

        row = tk.Frame(parent, bg=COLORS["bg"])
        row.pack(fill="x", pady=(0, 4))

        tk.Label(
            row,
            text="All tarot cards, background music, and sound effects are from Atlus' Persona 5 Royal.",
            bg=COLORS["bg"],
            fg=COLORS["text"],
            font=self.app.fonts.make(self.SIZE_BODY, "normal", "ui"),
            anchor="w",
        ).pack(side="left")

        link_label = tk.Label(
            row,
            text="GitHub Repository ↗",
            bg=COLORS["bg"],
            fg=COLORS["accent"],
            font=self.app.fonts.make(self.SIZE_BODY, "bold", "ui"),
            cursor="pointinghand",
        )
        link_label.pack(side="right")
        link_label.bind("<Button-1>", lambda _e: webbrowser.open(GITHUB_URL))
        link_label.bind("<Enter>", lambda _e: link_label.configure(fg=COLORS["text"]))
        link_label.bind("<Leave>", lambda _e: link_label.configure(fg=COLORS["accent"]))

        tk.Label(
            parent,
            text="Built with Python, Tkinter, Pillow, pygame-ce, and NumPy.",
            bg=COLORS["bg"],
            fg=_TEXT_SECONDARY,
            font=self.app.fonts.make(self.SIZE_SMALL, "normal", "ui"),
            anchor="w",
        ).pack(fill="x", pady=(2, 12))

    def _toggle_formula(self, _event: tk.Event | None = None) -> None:
        """Expand or collapse the final score formula and update scroll visibility."""
        self.app.audio.play_sfx("picking_card")
        self._formula_open = not self._formula_open
        if self._formula_open:
            self._toggle_label.configure(text="▾ How is the final score calculated?")
            self._formula_panel.pack(fill="x", after=self._toggle_label, anchor="w")
        else:
            self._toggle_label.configure(text="▸ How is the final score calculated?")
            self._formula_panel.pack_forget()
            self._canvas.yview_moveto(0.0)
        self.after_idle(self._update_scroll_state)

    def _on_canvas_resize(self, event: tk.Event) -> None:
        """Keep the inner content frame matched to the canvas viewport width."""
        self._canvas.itemconfigure(self._window_id, width=event.width)
        self._update_scroll_state()

    def _update_scroll_state(self, _event: tk.Event | None = None) -> None:
        """Update canvas scrollregion and show/hide the scrollbar based on overflow."""
        bbox = self._canvas.bbox("all")
        if bbox is None:
            return
        self._canvas.configure(scrollregion=bbox)
        content_h = bbox[3] - bbox[1]
        viewport_h = self._canvas.winfo_height()
        needs_scroll = viewport_h > 1 and content_h > viewport_h
        self._can_scroll = needs_scroll
        if needs_scroll and not self._scrollbar_visible:
            self._scrollbar.pack(side="right", fill="y")
            self._scrollbar_visible = True
        elif not needs_scroll and self._scrollbar_visible:
            self._scrollbar.pack_forget()
            self._canvas.yview_moveto(0.0)
            self._scrollbar_visible = False

    def _scroll_pixels(self, pixels: int) -> None:
        """Scroll the canvas vertically by `pixels` when content overflows."""
        if not self._can_scroll or pixels == 0:
            return
        self._canvas.yview_scroll(pixels, "units")

    def _on_touchpad_scroll(self, event: tk.Event) -> str | None:
        """Handle macOS Tk 9 precise two-finger trackpad scroll events."""
        if not self._can_scroll:
            return None
        try:
            _dx, dy = self.tk.splitlist(
                self.tk.call("tk::PreciseScrollDeltas", event.delta)
            )
            delta_y = int(float(dy))
        except (tk.TclError, ValueError):
            delta_y = 0
        if delta_y != 0:
            self._scroll_pixels(-delta_y)
            return "break"
        return None

    def _on_mousewheel(self, event: tk.Event) -> str | None:
        """Handle mouse-wheel scrolling across macOS and Windows delta scales."""
        if not self._can_scroll:
            return None
        delta = getattr(event, "delta", 0)
        if delta == 0:
            return None
        # Windows uses multiples of 120; macOS sends small smooth deltas
        step = int(-delta / 3) if abs(delta) >= 40 else int(-delta * 6)
        if step == 0:
            step = -1 if delta > 0 else 1
        self._scroll_pixels(step)
        return "break"

    def _on_linux_scroll_up(self, _event: tk.Event) -> str | None:
        """Handle X11 scroll-up (`Button-4`) events on Linux."""
        if not self._can_scroll:
            return None
        self._scroll_pixels(-36)
        return "break"

    def _on_linux_scroll_down(self, _event: tk.Event) -> str | None:
        """Handle X11 scroll-down (`Button-5`) events on Linux."""
        if not self._can_scroll:
            return None
        self._scroll_pixels(36)
        return "break"

    def _on_back(self) -> None:
        """Return to the Home screen."""
        self.app.audio.play_sfx("picking_card")
        self.app.show_home()
