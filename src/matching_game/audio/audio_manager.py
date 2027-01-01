"""Audio management for background music and sound effects."""

from __future__ import annotations

import logging
from pathlib import Path

import config

logger = logging.getLogger(__name__)

_PROJECT_ROOT = Path(__file__).resolve().parents[3]


def _resolve_path(path_str: str) -> Path:
    """Resolve an audio asset path from CWD, falling back to the repository root."""
    path = Path(path_str)
    if path.exists():
        return path
    fallback = _PROJECT_ROOT / path_str
    return fallback if fallback.exists() else path


class AudioManager:
    """Manages looping BGM and one-shot SFX with a global mute toggle."""

    BGM_VOLUME = 0.35
    SFX_VOLUME = 0.65
    # Start just after leading silence and fade out before the track's 22s album fade
    BGM_LOOP_START_S = 0.5
    BGM_FADE_OUT_AT_MS = 258_000
    BGM_FADE_OUT_MS = 3_000
    BGM_FADE_IN_MS = 2_500

    def __init__(self, muted: bool = False) -> None:
        """Initialize the audio manager and safely set up the pygame mixer."""
        self.muted = muted
        self._mixer = None
        self._pygame_error: tuple[type[BaseException], ...] = (OSError, RuntimeError)
        self._sounds: dict[str, object] = {}
        self._bgm_loaded = False
        self._bgm_started = False
        self._bgm_loop = True
        self._bgm_fading_out = False
        self._available = False
        self._init_audio()

    @property
    def available(self) -> bool:
        """Return `True` if the audio mixer initialized successfully."""
        return self._available

    def _init_audio(self) -> None:
        """Initialize `pygame.mixer` and load SFX/BGM assets with graceful fallback."""
        try:
            import pygame

            pygame.mixer.init()
            self._pygame_error: tuple[type[BaseException], ...] = (
                pygame.error,
                OSError,
                RuntimeError,
            )
            self._mixer = pygame.mixer
            self._available = True
        except (ImportError, OSError, RuntimeError) as exc:
            logger.warning("Audio disabled (mixer init failed): %s", exc)
            return
        except Exception as exc:  # noqa: BLE001 — pygame.error may raise before import completes
            logger.warning("Audio disabled (mixer init failed): %s", exc)
            return

        self._load_sfx()
        self._load_bgm()

    def _load_sfx(self) -> None:
        """Preload all WAV sound effects from the configured SFX directory."""
        if not self._available or self._mixer is None:
            return
        sfx_dir = _resolve_path(config.SFX_PATH)
        if not sfx_dir.is_dir():
            logger.warning("SFX directory not found: %s", sfx_dir)
            return

        for wav_path in sorted(sfx_dir.glob("*.wav")):
            try:
                sound = self._mixer.Sound(str(wav_path))
                sound.set_volume(self.SFX_VOLUME)
                self._sounds[wav_path.stem] = sound
            except self._pygame_error as exc:
                logger.warning("Failed to load SFX '%s': %s", wav_path.name, exc)

    def _load_bgm(self) -> None:
        """Load the configured background music track and apply initial volume."""
        if not self._available or self._mixer is None:
            return
        bgm_path = _resolve_path(config.BGM_PATH)
        if not bgm_path.is_file():
            logger.warning("BGM file not found: %s", bgm_path)
            return

        try:
            self._mixer.music.load(str(bgm_path))
            self._mixer.music.set_volume(0.0 if self.muted else self.BGM_VOLUME)
            self._bgm_loaded = True
        except self._pygame_error as exc:
            logger.warning("Failed to load BGM '%s': %s", bgm_path.name, exc)

    def play_bgm(self, loop: bool = True, fade_ms: int = 0) -> None:
        """Start playing background music, pausing immediately if currently muted."""
        if not self._available or self._mixer is None or not self._bgm_loaded:
            return
        try:
            self._bgm_loop = loop
            self._bgm_fading_out = False
            self._mixer.music.set_volume(0.0 if self.muted else self.BGM_VOLUME)
            self._mixer.music.play(
                loops=0, start=self.BGM_LOOP_START_S, fade_ms=fade_ms
            )
            self._bgm_started = True
            if self.muted:
                self._mixer.music.pause()
        except self._pygame_error as exc:
            logger.warning("Failed to play BGM: %s", exc)

    def update(self) -> None:
        """Poll BGM playback to fade out early and fade back in on each loop."""
        if (
            self.muted
            or not self._available
            or self._mixer is None
            or not self._bgm_started
            or not self._bgm_loop
        ):
            return
        try:
            if not self._mixer.music.get_busy():
                self.play_bgm(loop=True, fade_ms=self.BGM_FADE_IN_MS)
            elif (
                not self._bgm_fading_out
                and self._mixer.music.get_pos() >= self.BGM_FADE_OUT_AT_MS
            ):
                self._bgm_fading_out = True
                self._mixer.music.fadeout(self.BGM_FADE_OUT_MS)
        except self._pygame_error as exc:
            logger.warning("Failed to update BGM loop: %s", exc)

    def stop_bgm(self) -> None:
        """Stop background music playback and reset the started flag."""
        if not self._available or self._mixer is None:
            return
        try:
            self._mixer.music.stop()
            self._bgm_started = False
            self._bgm_fading_out = False
        except self._pygame_error as exc:
            logger.warning("Failed to stop BGM: %s", exc)

    def play_sfx(self, name: str) -> None:
        """Play a preloaded sound effect by stem name when audio is unmuted."""
        if self.muted or not self._available:
            return
        sound = self._sounds.get(name)
        if sound is None:
            return
        try:
            sound.play()
        except self._pygame_error as exc:
            logger.warning("Failed to play SFX '%s': %s", name, exc)

    def set_muted(self, muted: bool) -> None:
        """Mute or unmute both BGM and SFX playback."""
        self.muted = muted
        if not self._available or self._mixer is None:
            return
        try:
            if muted:
                self._mixer.music.set_volume(0.0)
                self._mixer.music.pause()
                self._mixer.stop()
            else:
                self._mixer.music.set_volume(self.BGM_VOLUME)
                if self._bgm_started and self._mixer.music.get_busy():
                    self._mixer.music.unpause()
                elif self._bgm_loaded:
                    self.play_bgm(loop=True, fade_ms=self.BGM_FADE_IN_MS)
        except self._pygame_error as exc:
            logger.warning("Failed to update mute state: %s", exc)

    def toggle_mute(self) -> bool:
        """Toggle the global mute state and return the new muted boolean."""
        self.set_muted(not self.muted)
        return self.muted

    def shutdown(self) -> None:
        """Stop all audio playback, quit the mixer, and clear loaded resources."""
        if not self._available or self._mixer is None:
            return
        try:
            self._mixer.music.stop()
            self._mixer.quit()
        except self._pygame_error as exc:
            logger.warning("Error shutting down audio mixer: %s", exc)
        finally:
            self._available = False
            self._mixer = None
            self._sounds.clear()
            self._bgm_loaded = False
            self._bgm_started = False
            self._bgm_fading_out = False
