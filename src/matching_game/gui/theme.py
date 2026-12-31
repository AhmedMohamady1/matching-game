"""Persona Velvet Room theme tokens, asset helpers, and shared UI widgets."""

from __future__ import annotations

import tkinter as tk
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from tkinter import font as tkfont
from typing import ClassVar

from PIL import Image, ImageOps, ImageTk

_PROJECT_ROOT = Path(__file__).resolve().parents[3]

# Persona Velvet Room color palette (harmonized with the blue Major Arcana art)
COLORS = {
    "bg": "#0B1021",
    "surface": "#121A33",
    "surface_alt": "#182342",
    "surface_hover": "#1F2E57",
    "border": "#2B3E73",
    "border_bright": "#5A84D6",
    "primary": "#2D6CDF",
    "primary_hover": "#3D7FF2",
    "primary_active": "#1E54BA",
    "accent": "#64B5F6",
    "gold": "#F2C94C",
    "gold_bg": "#2B2514",
    "gold_hover": "#3D341B",
    "success": "#34D399",
    "success_bg": "#102924",
    "danger": "#E63946",
    "danger_hover": "#F0505C",
    "danger_bg": "#2E151B",
    "text": "#F1F5F9",
    "text_muted": "#94A3B8",
    "text_seen": "#7D8BA8",
    "text_dim": "#475569",
    "disabled_bg": "#161E33",
    "disabled_fg": "#556380",
}

GITHUB_URL = "https://github.com/AhmedMohamady1/matching-game"


def resolve_asset(path_str: str) -> Path:
    """Resolve an asset path from CWD, falling back to the repository root."""
    path = Path(path_str)
    if path.exists():
        return path
    fallback = _PROJECT_ROOT / path_str
    return fallback if fallback.exists() else path


def format_time(seconds: float) -> str:
    """Format elapsed seconds as MM:SS."""
    mins, secs = divmod(max(0, int(seconds)), 60)
    return f"{mins:02d}:{secs:02d}"


def format_timestamp(ts: float) -> str:
    """Format a Unix timestamp as YYYY-MM-DD HH:MM."""
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M")


def display_arcana_name(raw_name: str) -> str:
    """Convert filename-style Arcana names like 'Hanged-Man' into 'Hanged Man'."""
    return raw_name.replace("-", " ").replace("_", " ").strip()


def to_roman(num: int) -> str:
    """Return Roman numeral for Major Arcana numbers (0 stays '0')."""
    if num == 0:
        return "0"
    numerals = [
        (10, "X"),
        (9, "IX"),
        (5, "V"),
        (4, "IV"),
        (1, "I"),
    ]
    result = []
    remaining = num
    for value, symbol in numerals:
        while remaining >= value:
            result.append(symbol)
            remaining -= value
    return "".join(result)


def pick_font_family(candidates: tuple[str, ...], fallback: str) -> str:
    """Pick the first installed font family from candidates."""
    try:
        available = set(tkfont.families())
    except tk.TclError:
        return fallback
    for family in candidates:
        if family in available:
            return family
    return fallback


class ThemeFonts:
    """Resolved cross-platform font tuples."""

    def __init__(self) -> None:
        """Resolve UI, display, and monospace font families available on this OS."""
        self.ui = pick_font_family(
            ("Avenir Next", "Segoe UI", "Helvetica Neue", "Arial"), "Helvetica"
        )
        self.display = pick_font_family(
            ("Georgia", "Optima", "Avenir Next", "Times New Roman"), self.ui
        )
        self.mono = pick_font_family(
            ("Menlo", "Consolas", "DejaVu Sans Mono", "Courier"), "Courier"
        )

    def make(
        self,
        size: int,
        weight: str = "normal",
        kind: str = "ui",
        slant: str = "roman",
    ) -> tuple[str, ...]:
        """Build a Tkinter font tuple for the requested size, weight, kind, and slant."""
        family = {"ui": self.ui, "display": self.display, "mono": self.mono}.get(
            kind, self.ui
        )
        if slant == "italic":
            return (family, size, weight, slant)
        return (family, size, weight)


class ImageCache:
    """Loads, resizes, and caches WebP card images as PhotoImage instances."""

    def __init__(self) -> None:
        """Initialize an empty image cache keyed by `(path, width, height)`."""
        self._cache: dict[tuple[str, int, int], ImageTk.PhotoImage] = {}

    def get(self, path_str: str, width: int, height: int) -> ImageTk.PhotoImage | None:
        """Load, resize, center, and cache a card image as a `PhotoImage`."""
        key = (path_str, width, height)
        if key in self._cache:
            return self._cache[key]

        resolved = resolve_asset(path_str)
        if not resolved.is_file():
            return None

        try:
            with Image.open(resolved) as img:
                converted = img.convert("RGBA")
                fitted = ImageOps.contain(
                    converted, (width, height), method=Image.Resampling.LANCZOS
                )
                # Center on a transparent canvas of exact target size for uniform grids
                canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
                offset_x = (width - fitted.width) // 2
                offset_y = (height - fitted.height) // 2
                canvas.paste(fitted, (offset_x, offset_y), fitted)
                photo = ImageTk.PhotoImage(canvas)
        except (OSError, ValueError, tk.TclError):
            return None

        self._cache[key] = photo
        return photo


class VelvetButton(tk.Frame):
    """Cross-platform styled button that renders consistently on macOS Aqua."""

    _VARIANTS: ClassVar[dict[str, dict[str, str]]] = {
        "primary": {
            "bg": COLORS["primary"],
            "hover": COLORS["primary_hover"],
            "active": COLORS["primary_active"],
            "fg": COLORS["text"],
            "border": COLORS["accent"],
        },
        "secondary": {
            "bg": COLORS["surface_alt"],
            "hover": COLORS["surface_hover"],
            "active": COLORS["border"],
            "fg": COLORS["text"],
            "border": COLORS["border_bright"],
        },
        "gold": {
            "bg": COLORS["gold_bg"],
            "hover": COLORS["gold_hover"],
            "active": "#4A3F20",
            "fg": COLORS["gold"],
            "border": COLORS["gold"],
        },
        "danger": {
            "bg": COLORS["danger_bg"],
            "hover": COLORS["danger"],
            "active": "#B82936",
            "fg": COLORS["text"],
            "border": COLORS["danger"],
        },
        "ghost": {
            "bg": COLORS["surface"],
            "hover": COLORS["surface_hover"],
            "active": COLORS["border"],
            "fg": COLORS["text_muted"],
            "border": COLORS["border"],
        },
    }

    def __init__(
        self,
        master: tk.Misc,
        text: str,
        command: Callable[[], None] | None = None,
        variant: str = "secondary",
        font: tuple[str, ...] | None = None,
        padx: int = 18,
        pady: int = 9,
        width: int | None = None,
        state: str = "normal",
        **kwargs,
    ) -> None:
        """Create a styled cross-platform button with hover, press, and focus states."""
        self._palette = self._VARIANTS.get(variant, self._VARIANTS["secondary"])
        self._command = command
        self._state = state
        self._hovered = False

        super().__init__(
            master,
            bg=self._palette["bg"],
            highlightthickness=1,
            highlightbackground=self._palette["border"],
            highlightcolor=self._palette["border"],
            cursor="pointinghand" if state == "normal" else "arrow",
            takefocus=1 if state == "normal" else 0,
            **kwargs,
        )

        label_kwargs = {
            "text": text,
            "bg": self._palette["bg"],
            "fg": self._palette["fg"],
            "padx": padx,
            "pady": pady,
            "cursor": "pointinghand" if state == "normal" else "arrow",
        }
        if font is not None:
            label_kwargs["font"] = font
        if width is not None:
            label_kwargs["width"] = width

        self._label = tk.Label(self, **label_kwargs)
        self._label.pack(fill="both", expand=True)

        for widget in (self, self._label):
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)
            widget.bind("<ButtonPress-1>", self._on_press)
            widget.bind("<ButtonRelease-1>", self._on_release)

        self.bind("<Return>", self._on_key_activate)
        self.bind("<space>", self._on_key_activate)
        self._apply_colors()

    def _apply_colors(self, pressed: bool = False) -> None:
        """Apply background, foreground, border, and cursor colors for current state."""
        if self._state == "disabled":
            bg = COLORS["disabled_bg"]
            fg = COLORS["disabled_fg"]
            border = COLORS["border"]
            cursor = "arrow"
        else:
            if pressed:
                bg = self._palette["active"]
            elif self._hovered:
                bg = self._palette["hover"]
            else:
                bg = self._palette["bg"]
            fg = self._palette["fg"]
            border = self._palette["border"]
            cursor = "pointinghand"

        super().configure(
            bg=bg,
            highlightbackground=border,
            highlightcolor=border,
            cursor=cursor,
            takefocus=1 if self._state == "normal" else 0,
        )
        self._label.configure(bg=bg, fg=fg, cursor=cursor)

    def _on_enter(self, _event: tk.Event) -> None:
        """Apply hover styling when the pointer enters the button."""
        self._hovered = True
        self._apply_colors()

    def _on_leave(self, _event: tk.Event) -> None:
        """Restore resting styling when the pointer leaves the button."""
        self._hovered = False
        self._apply_colors()

    def _on_press(self, _event: tk.Event) -> None:
        """Show active pressed styling while the mouse button is held down."""
        if self._state == "normal":
            self._apply_colors(pressed=True)

    def _on_release(self, event: tk.Event) -> None:
        """Trigger `command` if the pointer is released inside the button bounds."""
        if self._state != "normal":
            return
        self._apply_colors(pressed=False)
        # Only trigger if released inside the button bounds
        x_inside = 0 <= event.x <= event.widget.winfo_width()
        y_inside = 0 <= event.y <= event.widget.winfo_height()
        if x_inside and y_inside and self._command is not None:
            self._command()

    def _on_key_activate(self, _event: tk.Event) -> None:
        """Invoke `command` on Enter or Space when the button has keyboard focus."""
        if self._state == "normal" and self._command is not None:
            self._command()

    def set_text(self, text: str) -> None:
        """Update the displayed button label text."""
        self._label.configure(text=text)

    def set_state(self, state: str) -> None:
        """Enable (`normal`) or disable (`disabled`) button interaction and styling."""
        self._state = state
        self._apply_colors()

    def set_variant(self, variant: str) -> None:
        """Switch the button color palette to a named style variant."""
        self._palette = self._VARIANTS.get(variant, self._VARIANTS["secondary"])
        self._apply_colors()
