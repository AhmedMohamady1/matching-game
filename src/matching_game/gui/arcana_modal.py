"""Modal dialog displaying all 22 Major Arcana cards on a smooth scrollable canvas."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import TYPE_CHECKING

import config
from matching_game.core.board import load_cards
from matching_game.gui.theme import (
    COLORS,
    VelvetButton,
    display_arcana_name,
    resolve_asset,
    to_roman,
)

if TYPE_CHECKING:
    from matching_game.gui.app import App


class ArcanaModal(tk.Toplevel):
    """Smoothly scrollable reference modal listing every Major Arcana card and name."""

    COLUMNS = 6
    THUMB_W = 104
    THUMB_H = 138
    TILE_PAD_X = 8
    TILE_PAD_Y = 8
    TILE_GAP_X = 12
    TILE_GAP_Y = 12
    LABEL_H = 26
    MARGIN = 16

    def __init__(self, parent: tk.Misc, app: App) -> None:
        """Open a centered modal window displaying the 22 Major Arcana cards."""
        super().__init__(parent)
        self.app = app
        self._photos: list[object] = []
        self._canvas: tk.Canvas | None = None

        self.title("Major Arcana Reference (22 Cards)")
        self.configure(bg=COLORS["bg"])
        self.resizable(False, True)
        self.transient(parent)
        self.grab_set()

        width, height = 856, 640
        self.update_idletasks()
        px = parent.winfo_rootx() + (parent.winfo_width() - width) // 2
        py = parent.winfo_rooty() + (parent.winfo_height() - height) // 2
        self.geometry(f"{width}x{height}+{max(0, px)}+{max(0, py)}")

        self._build_ui()
        self.bind("<Escape>", lambda _e: self._on_close())
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.focus_set()

    def _build_ui(self) -> None:
        """Build the modal header and draw all 22 cards onto a scrollable canvas."""
        header = tk.Frame(
            self,
            bg=COLORS["surface"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
            padx=20,
            pady=14,
        )
        header.pack(fill="x")

        title_box = tk.Frame(header, bg=COLORS["surface"])
        title_box.pack(side="left")

        tk.Label(
            title_box,
            text="Major Arcana Compendium",
            bg=COLORS["surface"],
            fg=COLORS["gold"],
            font=self.app.fonts.make(16, "bold", "display"),
        ).pack(anchor="w")
        tk.Label(
            title_box,
            text="All 22 tarot cards available in the deck (0 – XXI).",
            bg=COLORS["surface"],
            fg=COLORS["text_muted"],
            font=self.app.fonts.make(10, "normal", "ui"),
        ).pack(anchor="w")

        VelvetButton(
            header,
            text="Close",
            command=self._on_close,
            variant="secondary",
            font=self.app.fonts.make(10, "bold", "ui"),
            padx=14,
            pady=6,
        ).pack(side="right")

        # Pure Canvas body — no nested child frames means buttery-smooth 60fps scrolling
        body = tk.Frame(self, bg=COLORS["bg"])
        body.pack(fill="both", expand=True)

        canvas = tk.Canvas(
            body,
            bg=COLORS["bg"],
            highlightthickness=0,
            bd=0,
            yscrollincrement=1,
        )
        self._canvas = canvas

        scrollbar = ttk.Scrollbar(
            body,
            orient="vertical",
            command=canvas.yview,
            style="Velvet.Vertical.TScrollbar",
        )
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Draw all 22 cards directly onto the canvas
        cards_dir = resolve_asset(config.CARDS_DIR)
        cards = load_cards(str(cards_dir))

        tile_w = self.THUMB_W + self.TILE_PAD_X * 2
        tile_h = self.THUMB_H + self.TILE_PAD_Y * 2 + self.LABEL_H
        label_font = self.app.fonts.make(9, "bold", "ui")
        fallback_font = self.app.fonts.make(14, "bold", "display")

        total_rows = (len(cards) + self.COLUMNS - 1) // self.COLUMNS
        content_w = (
            self.MARGIN * 2
            + self.COLUMNS * tile_w
            + (self.COLUMNS - 1) * self.TILE_GAP_X
        )
        content_h = (
            self.MARGIN * 2
            + total_rows * tile_h
            + (total_rows - 1) * self.TILE_GAP_Y
        )

        for idx, card in enumerate(cards):
            row, col = divmod(idx, self.COLUMNS)
            x0 = self.MARGIN + col * (tile_w + self.TILE_GAP_X)
            y0 = self.MARGIN + row * (tile_h + self.TILE_GAP_Y)
            x1 = x0 + tile_w
            y1 = y0 + tile_h
            cx = (x0 + x1) // 2

            # Tile surface + border
            canvas.create_rectangle(
                x0,
                y0,
                x1,
                y1,
                fill=COLORS["surface"],
                outline=COLORS["border"],
                width=1,
            )

            photo = self.app.images.get(card.image_path, self.THUMB_W, self.THUMB_H)
            if photo is not None:
                self._photos.append(photo)
                canvas.create_image(
                    cx,
                    y0 + self.TILE_PAD_Y,
                    image=photo,
                    anchor="n",
                )
            else:
                canvas.create_rectangle(
                    x0 + self.TILE_PAD_X,
                    y0 + self.TILE_PAD_Y,
                    x1 - self.TILE_PAD_X,
                    y0 + self.TILE_PAD_Y + self.THUMB_H,
                    fill=COLORS["surface_alt"],
                    outline="",
                )
                canvas.create_text(
                    cx,
                    y0 + self.TILE_PAD_Y + self.THUMB_H // 2,
                    text=to_roman(card.number),
                    fill=COLORS["gold"],
                    font=fallback_font,
                )

            canvas.create_text(
                cx,
                y0 + self.TILE_PAD_Y + self.THUMB_H + 14,
                text=f"{to_roman(card.number)} · {display_arcana_name(card.name)}",
                fill=COLORS["text"],
                font=label_font,
            )

        canvas.configure(scrollregion=(0, 0, content_w, content_h))

        # Bind directly on canvas + modal (zero child widgets over the grid)
        for target in (self, canvas):
            target.bind("<TouchpadScroll>", self._on_touchpad_scroll)
            target.bind("<MouseWheel>", self._on_mousewheel)
            target.bind("<Button-4>", lambda _e: self._scroll_pixels(-40))
            target.bind("<Button-5>", lambda _e: self._scroll_pixels(40))

    def _scroll_pixels(self, pixels: int) -> None:
        """Scroll the reference canvas vertically by `pixels`."""
        if self._canvas is not None and pixels != 0:
            self._canvas.yview_scroll(pixels, "units")

    def _on_touchpad_scroll(self, event: tk.Event) -> str:
        """Handle macOS Tk 9 precise two-finger trackpad scroll events."""
        try:
            _dx, dy = self.tk.splitlist(
                self.tk.call("tk::PreciseScrollDeltas", event.delta)
            )
            delta_y = round(float(dy))
        except (tk.TclError, ValueError):
            delta_y = 0
        if delta_y != 0:
            self._scroll_pixels(-delta_y)
        return "break"

    def _on_mousewheel(self, event: tk.Event) -> str:
        """Handle mouse-wheel scrolling across macOS and Windows delta scales."""
        delta = getattr(event, "delta", 0)
        if delta == 0:
            return "break"
        # Windows uses ±120 per notch; macOS uses small smooth deltas
        step = int(-delta / 3) if abs(delta) >= 40 else int(-delta * 4)
        if step == 0:
            step = -1 if delta > 0 else 1
        self._scroll_pixels(step)
        return "break"

    def _on_close(self) -> None:
        """Release modal grab and close the compendium dialog."""
        self.app.audio.play_sfx("picking_card")
        self.grab_release()
        self.destroy()
