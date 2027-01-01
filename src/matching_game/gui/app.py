"""Main Tkinter application shell and navigation controller."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from matching_game.audio import AudioManager
from matching_game.core.models import Difficulty, LeaderboardEntry
from matching_game.gui.theme import COLORS, ImageCache, ThemeFonts, VelvetButton


class App(tk.Tk):
    """Root window owning the persistent top bar, mute toggle, audio, and views."""

    DEFAULT_WIDTH = 1120
    DEFAULT_HEIGHT = 810
    MIN_WIDTH = 940
    MIN_HEIGHT = 760

    def __init__(self) -> None:
        """Initialize the main window, shared services, styles, audio, and Home view."""
        super().__init__()
        self.title("Velvet Arcana — Memory Match")
        self.configure(bg=COLORS["bg"])
        self.minsize(self.MIN_WIDTH, self.MIN_HEIGHT)
        self._center_window(self.DEFAULT_WIDTH, self.DEFAULT_HEIGHT)

        self.fonts = ThemeFonts()
        self.images = ImageCache()
        self.audio = AudioManager()
        self._configure_ttk_styles()

        self._current_view: tk.Frame | None = None
        self._last_player_name: str = ""
        self._last_difficulty: Difficulty = Difficulty.EASY
        self._audio_poll_id: str | None = None

        self._build_shell()
        self.protocol("WM_DELETE_WINDOW", self.exit_app)

        self.audio.play_bgm(loop=True)
        self._poll_audio()
        self.show_home()

    def _poll_audio(self) -> None:
        """Periodically update the audio manager so BGM loops smoothly."""
        self.audio.update()
        self._audio_poll_id = self.after(250, self._poll_audio)

    def _center_window(self, width: int, height: int) -> None:
        """Center the window on the primary display at the given dimensions."""
        self.update_idletasks()
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        pos_x = max(0, (screen_w - width) // 2)
        pos_y = max(0, (screen_h - height) // 2 - 20)
        self.geometry(f"{width}x{height}+{pos_x}+{pos_y}")

    def _configure_ttk_styles(self) -> None:
        """Configure dark Velvet Room styles for `ttk.Treeview` and scrollbars."""
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Velvet.Treeview",
            background=COLORS["surface_alt"],
            foreground=COLORS["text"],
            fieldbackground=COLORS["surface_alt"],
            borderwidth=0,
            rowheight=32,
            font=self.fonts.make(11, "normal", "ui"),
        )
        style.map(
            "Velvet.Treeview",
            background=[("selected", COLORS["primary_active"])],
            foreground=[("selected", COLORS["text"])],
        )
        style.configure(
            "Velvet.Treeview.Heading",
            background=COLORS["surface"],
            foreground=COLORS["gold"],
            relief="flat",
            borderwidth=1,
            font=self.fonts.make(10, "bold", "ui"),
            padding=(8, 7),
        )
        style.map(
            "Velvet.Treeview.Heading",
            background=[("active", COLORS["surface_hover"])],
        )
        style.configure(
            "Velvet.Vertical.TScrollbar",
            background=COLORS["surface_alt"],
            troughcolor=COLORS["surface"],
            bordercolor=COLORS["border"],
            arrowcolor=COLORS["text_muted"],
        )

    def _build_shell(self) -> None:
        """Create the persistent top header, global mute button, and view container."""
        # Persistent top bar with brand crest (left) and mute button (top-right)
        top_bar = tk.Frame(
            self,
            bg=COLORS["surface"],
            height=52,
            highlightthickness=1,
            highlightbackground=COLORS["border"],
        )
        top_bar.pack(fill="x", side="top")
        top_bar.pack_propagate(False)

        brand_frame = tk.Frame(top_bar, bg=COLORS["surface"])
        brand_frame.pack(side="left", padx=20)

        tk.Label(
            brand_frame,
            text="VELVET ARCANA",
            bg=COLORS["surface"],
            fg=COLORS["text"],
            font=self.fonts.make(13, "bold", "display"),
        ).pack(side="left")

        tk.Label(
            brand_frame,
            text="  /  Memory Match",
            bg=COLORS["surface"],
            fg=COLORS["text_muted"],
            font=self.fonts.make(10, "normal", "ui"),
        ).pack(side="left")

        self._mute_btn = VelvetButton(
            top_bar,
            text=self._mute_label(),
            command=self._on_toggle_mute,
            variant="ghost",
            font=self.fonts.make(10, "bold", "ui"),
            padx=12,
            pady=5,
        )
        self._mute_btn.pack(side="right", padx=18, pady=8)

        # Thin gold/blue accent line below the header
        tk.Frame(self, bg=COLORS["primary"], height=2).pack(fill="x", side="top")

        # Main view container
        self._container = tk.Frame(self, bg=COLORS["bg"])
        self._container.pack(fill="both", expand=True)

    def _mute_label(self) -> str:
        """Return the display label for the global audio mute button."""
        return "Audio: Off" if self.audio.muted else "Audio: On"

    def _on_toggle_mute(self) -> None:
        """Toggle global audio mute state and refresh the mute button appearance."""
        self.audio.toggle_mute()
        self._mute_btn.set_text(self._mute_label())
        if self.audio.muted:
            self._mute_btn.set_variant("danger")
        else:
            self._mute_btn.set_variant("ghost")
            self.audio.play_sfx("picking_card")

    def _swap_view(self, new_view: tk.Frame) -> None:
        """Clean up and destroy the active view before displaying `new_view`."""
        if self._current_view is not None:
            cleanup = getattr(self._current_view, "cleanup", None)
            if callable(cleanup):
                cleanup()
            self._current_view.destroy()
        self._current_view = new_view
        self._current_view.pack(fill="both", expand=True)

    def show_home(self) -> None:
        """Navigate to the Home screen and refresh the leaderboard."""
        from matching_game.gui.home_view import HomeView

        self._swap_view(HomeView(self._container, app=self))

    def show_about(self) -> None:
        """Navigate to the About & Rules screen."""
        from matching_game.gui.about_view import AboutView

        self._swap_view(AboutView(self._container, app=self))

    def show_setup(
        self,
        initial_name: str = "",
        initial_difficulty: Difficulty | None = None,
    ) -> None:
        """Navigate to the Game Setup screen with optional initial name and difficulty."""
        from matching_game.gui.setup_view import SetupView

        diff = (
            self._last_difficulty if initial_difficulty is None else initial_difficulty
        )
        self._swap_view(
            SetupView(
                self._container,
                app=self,
                initial_name=initial_name,
                initial_difficulty=diff,
            )
        )

    def start_game(self, name: str, difficulty: Difficulty) -> None:
        """Launch a new `GameView` session for `name` and `difficulty`."""
        from matching_game.gui.game_view import GameView

        self._last_player_name = name
        self._last_difficulty = difficulty
        self._swap_view(
            GameView(
                self._container,
                app=self,
                player_name=name,
                difficulty=difficulty,
            )
        )

    def show_results(self, entry: LeaderboardEntry, save_run: bool = True) -> None:
        """Show the Results screen for a completed run, optionally persisting it."""
        from matching_game.gui.results_view import ResultsView

        self._last_player_name = entry.name
        self._last_difficulty = entry.difficulty
        self._swap_view(
            ResultsView(
                self._container,
                app=self,
                entry=entry,
                save_run=save_run,
            )
        )

    def exit_app(self) -> None:
        """Clean up active timers/bindings, shut down audio, and close the window."""
        if self._audio_poll_id is not None:
            try:
                self.after_cancel(self._audio_poll_id)
            except tk.TclError:
                pass
            self._audio_poll_id = None
        if self._current_view is not None:
            cleanup = getattr(self._current_view, "cleanup", None)
            if callable(cleanup):
                cleanup()
        self.audio.shutdown()
        self.destroy()
