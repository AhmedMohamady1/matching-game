# Velvet Arcana — Memory Match Game

A Persona 5 Royal-themed memory card-matching game built in Python with **Tkinter**, created as the **ITI AI & Machine Learning Track — Python Programming Final Project**.

Players uncover pairs of the 22 Major Arcana tarot cards across three difficulty levels while managing match streaks, continuous time decay, and a persistent CSV leaderboard. The core game engine is completely decoupled from Tkinter and also includes a standalone CLI for headless testing.

---

## Table of Contents

- [Features](#features)
- [Game Rules & Controls](#game-rules--controls)
- [Scoring System](#scoring-system)
- [Project Structure](#project-structure)
- [Design Decisions](#design-decisions)
- [Architecture Diagram](#architecture-diagram)
- [Installation](#installation)
- [Running the Application](#running-the-application)
- [Verification & Testing](#verification--testing)
- [Credits & Disclaimer](#credits--disclaimer)

---

## Features

- **Five-Screen Desktop GUI (Tkinter):**
  - **Home:** Navigation menu (`Start Game`, `About & Rules`, `Exit Game`) and a Top-10 leaderboard with `All | Easy | Medium | Hard` filter toggles.
  - **Game Setup:** Live player name validation (alphanumeric characters and spaces only), returning vs. new player detection against the leaderboard CSV, visual difficulty grid previews, and a scrollable **Major Arcana Compendium** modal displaying all 22 cards.
  - **Game Board:** Top Arcana tracker (`??` unseen → dimmed seen → lit matched), live HUD stats (`Matched`, `Remaining`, `Attempts`, `Score`, `Streak`, `Time`), responsive card grid, mismatch lock delay, and `Restart` / `Back` / `Main Menu` controls.
  - **Results:** Run summary with player name, final score, difficulty, completion time, total attempts, difficulty rank, overall rank, and `Play Again` / `Change Difficulty` / `Main Menu` actions.
  - **About & Rules:** Visual card examples, compact Tracker and Boards tables, scoring explanation with a collapsible formula breakdown, credits, and repository link.

![Home Screen and Leaderboard](docs/screenshots/home.png)

- **Three Difficulty Levels:**
  - **Easy:** `3 × 4` grid (6 pairs) — `×1` score multiplier
  - **Medium:** `4 × 4` grid (8 pairs) — `×2` score multiplier
  - **Hard:** `4 × 6` grid (12 pairs) — `×3` score multiplier

![Game Setup and Difficulty Selection](docs/screenshots/setup.png)
- **Audio & Global Mute:** Looping background music and sound effects for card selection, flipping, matches, mismatches, and victory, controlled by a persistent top-right **Audio: On / Off** button on every screen. Audio initializes gracefully and falls back to silent mode if no audio device is available.
- **Persistent CSV Leaderboard:** Completed runs are stored in `data/leaderboard.csv` and ranked by:
  1. Score (highest first)
  2. Difficulty multiplier (Hard > Medium > Easy)
  3. Elapsed time (fastest first)
  4. Attempts (fewest first)
- **Fault Tolerance:** Missing or malformed leaderboard CSV files are recreated or skipped row-by-row without crashing (`KeyError`, `ValueError`, `TypeError`). Pending Tkinter `after()` timers are always cancelled on restart, navigation, or window close.
- **Standalone CLI:** Full headless terminal interface in `src/matching_game/cli/cli.py` exercising the exact same `core` package.

---

## Game Rules & Controls

| Rule | Implemented Behavior |
|---|---|
| GR01 | All cards start face-down (`CardState.HIDDEN`). |
| GR02 | At most two unmatched cards may be revealed at once. |
| GR03 | Clicking the same revealed card twice in one attempt is ignored. |
| GR04 | Already matched cards cannot be selected again. |
| GR05 | Matching pairs stay visible (`CardState.MATCHED`). |
| GR06 | Non-matching pairs automatically flip back after an `850 ms` delay. |
| GR07 | Additional card clicks are locked while a mismatch hide timer is pending. |
| GR08 | `attempts` increments by `1` only after two valid cards are compared. |
| GR09 | The game ends automatically when all pairs are matched. |
| GR10 | **Restart** cancels pending timers, reshuffles the board, and resets score, streak, attempts, tracker, and timer. |
| GR11 | Only completed games are written to `data/leaderboard.csv`. |
| GR12 | Further gameplay actions are blocked once `is_won` is `True`. |
| GR13 | The elapsed timer starts strictly on the first valid card flip. |

![About and Rules Screen](docs/screenshots/about.png)

---

## Scoring System

### During Play (Live Play Score)

- **Match:** Adds `1 + current streak` points, then increments the streak by `1`:
  - 1st match in a row: `+1`
  - 2nd match in a row: `+2`
  - *n*-th match in a row: `+n`
- **Mismatch:** Subtracts `1` point and resets the streak to `0`.
- **Non-negative floor:** The live score can never drop below `0` (`max(0, score - 1)`).

**Live Sequence Example:**

`Match (+1)` → `Match (+2)` → `Match (+3)` → `Mismatch (−1)` → `Match (+1)` = **6 points** (streak = 1)

Because mismatches both subtract a point and break the streak, fewer attempts naturally produce higher scores without needing a separate arbitrary attempt bonus.

### At Completion (Final Score)

When the last pair is matched, the final score scales the live play score by the difficulty multiplier and a continuous time-decay factor (−10% per minute), then rounds to the nearest integer:

$$\text{Final Score} = \text{round}\!\left(\max(0,\ \text{Play Score}) \times M \times 0.9^{\,\frac{t}{60}}\right)$$

| Variable | Meaning |
|---|---|
| `Play Score` | Live score when the final pair is matched (minimum `0`) |
| `M` | Difficulty multiplier (`Easy = 1`, `Medium = 2`, `Hard = 3`) |
| `t` | Total elapsed time in seconds, measured from the first valid card flip |
| `0.9^(t/60)` | Continuous time-decay factor (−10% for every 60 seconds) |

### Worked Examples

| Difficulty (`M`) | Play Score | Elapsed Time (`t`) | Calculation | Final Score |
|---|---:|---:|---|---:|
| Easy (`1`) | `12` | `90s` (`1.5 min`) | `round(12 × 1 × 0.9^1.5)` = `round(10.25)` | **`10`** |
| Hard (`3`) | `20` | `120s` (`2.0 min`) | `round(20 × 3 × 0.9^2.0)` = `round(48.60)` | **`49`** |
| Any | `0` | Any | `round(0 × M × 0.9^(t/60))` | **`0`** |

![Run Complete Results Screen](docs/screenshots/results.png)

---

## Project Structure

```text
matching-game/
├── assets/
│   ├── audio/
│   │   ├── bgm/
│   │   │   └── Beneath the Mask -instrumental version-.mp3
│   │   └── sfx/
│   │       ├── cards_flipping.wav
│   │       ├── match.wav
│   │       ├── mismatch.wav
│   │       ├── picking_card.wav
│   │       └── win.wav
│   └── images/
│       ├── card_back.webp
│       └── cards/                  # 22 Major Arcana tarot images (0_Fool … 21_World)
├── data/
│   └── leaderboard.csv             # Persistent leaderboard storage
├── docs/
│   ├── plan.md                     # Architecture and screen plan
│   ├── project_requirements.pdf    # Official project specification
│   ├── screenshots/                # Application screenshots
│   │   ├── home.png
│   │   ├── setup.png
│   │   ├── results.png
│   │   └── about.png
│   ├── uml-diagram.png             # Rendered UML class diagram
│   └── uml_class_diagram_mermaid.md
├── src/
│   ├── config.py                   # Paths, regex validation pattern, CSV headers
│   └── matching_game/
│       ├── __init__.py             # Package entry point (`matching-game` script)
│       ├── main.py                 # GUI launcher
│       ├── audio/
│       │   ├── __init__.py
│       │   └── audio_manager.py    # BGM/SFX playback & mute toggle (pygame-ce)
│       ├── cli/
│       │   └── cli.py              # Standalone headless CLI
│       ├── core/                   # GUI-independent game engine & persistence
│       │   ├── board.py            # load_cards(), generate_board()
│       │   ├── game.py             # MemoryGame state, rules, timer, scoring
│       │   ├── models.py           # Difficulty, CardState, Card, LeaderboardEntry, validate_player_name()
│       │   └── storage.py          # ensure_csv(), write_player_run(), read_leaderboard()
│       └── gui/                    # Tkinter interface
│           ├── __init__.py
│           ├── app.py              # Root window, persistent top bar & mute button, navigation
│           ├── theme.py            # Palette, fonts, ImageCache, VelvetButton, formatters
│           ├── home_view.py        # Main menu & filterable Top-10 leaderboard
│           ├── about_view.py       # Rules, visual examples, collapsible scoring formula, credits
│           ├── setup_view.py       # Name validation, difficulty cards with grid previews
│           ├── arcana_modal.py     # Scrollable 22-card reference canvas modal
│           ├── game_view.py        # Active board, Arcana tracker, HUD, timer & mismatch handling
│           └── results_view.py     # Run summary, CSV saving & rank lookup
├── pyproject.toml                  # Project metadata and dependencies
├── uv.lock                         # Locked dependency versions
└── README.md
```

### Separation of Concerns

- **`core/`** owns all rules, card state transitions, timing (`time.monotonic()`), scoring, validation, and CSV persistence with **no Tkinter dependency**.
- **`audio/`** wraps `pygame.mixer` so audio failures never disrupt gameplay.
- **`gui/`** handles layout, rendering, Pillow image caching, sound triggers, and `after()` timers without duplicating game logic.
- **`cli/`** provides an alternative frontend demonstrating that `core/` runs standalone.

---

## Design Decisions

Below are the key architectural trade-offs documented for the project.

### 1. Card State Representation

| Option | Pros | Cons |
|---|---|---|
| **A. `CardState` Enum** (`HIDDEN`, `REVEALED`, `MATCHED`) *(Chosen)* | Makes impossible states unrepresentable; readable conditionals and clear tracker mapping. | Slightly more boilerplate than raw booleans. |
| B. Two booleans (`is_revealed`, `is_matched`) | Minimal setup and familiar to beginners. | Permits invalid combinations (e.g., `is_matched=True, is_revealed=False`) that require defensive checks. |

**Choice:** `CardState(Enum)` guarantees every card is in exactly one valid state at all times and doubles cleanly as the value type for `MemoryGame.cards_tracker`.

### 2. How the GUI Learns of Changes

| Option | Pros | Cons |
|---|---|---|
| **A. View-driven refresh after core calls** *(Chosen)* | Simple, deterministic control flow with zero hidden side effects; easy to trace and keep `core` decoupled from Tkinter. | The view must remember to call `_refresh_*()` after each mutation. |
| B. Observer / event callback pattern | Automatically pushes updates to multiple subscribers. | Adds indirection and callback lifecycle management for a single-view game with one controller. |

**Choice:** View-driven refresh keeps `MemoryGame` pure and straightforward to test in both the CLI and GUI without introducing unnecessary observer boilerplate.

### 3. How to Verify Random Shuffling

| Option | Pros | Cons |
|---|---|---|
| **A. Automated invariant + distribution checks** *(Chosen)* | Proves every generated board contains exact duplicate pairs, no shared `Card` object references, and non-identical orderings across repeated runs. | Requires writing a short script/test rather than eyeballing one board. |
| B. Single-run visual inspection | Fast to check once during manual play. | Cannot distinguish a true shuffle from a fixed order or detect subtle aliasing/bias bugs. |

**Choice:** Repeatedly call `generate_board(difficulty)` in code to verify exact pair counts, unique `Card` instances (`id(card)`), and differing card layouts across runs.

---

## Architecture Diagram

Editable Mermaid source: [docs/uml_class_diagram_mermaid.md](docs/uml_class_diagram_mermaid.md) (rendered PNG also available at [docs/uml-diagram.png](docs/uml-diagram.png)).

```mermaid
classDiagram
    direction TB

    class Difficulty {
        <<enum>>
        EASY / MEDIUM / HARD
        +rows, cols, multiplier
        +pairs() int
    }

    class CardState {
        <<enum>>
        HIDDEN
        REVEALED
        MATCHED
    }

    class Card {
        +int number
        +str name
        +str image_path
        +CardState card_state
    }

    class LeaderboardEntry {
        +str name
        +int score
        +Difficulty difficulty
        +float time_seconds
        +int attempts
        +to_list() list
    }

    class MemoryGame {
        +Difficulty difficulty
        +list~list~Card~~ board
        +int score, streak, attempts
        +bool is_won
        +dict cards_tracker
        +flip_card(x, y) bool
        +check_cards(c1, c2)
        +calculate_final_score() int
        +build_entry(name) LeaderboardEntry
        +reset()
    }

    class Storage {
        <<core/storage.py>>
        +write_player_run(entry)
        +read_leaderboard(difficulty, limit) list
    }

    class AudioManager {
        +bool muted
        +play_bgm()
        +play_sfx(name)
        +toggle_mute() bool
    }

    class CLI {
        <<cli/cli.py>>
        +play_game(name, difficulty)
        +main()
    }

    class App {
        <<tk.Tk>>
        +AudioManager audio
        +show_home()
        +show_about()
        +show_setup()
        +start_game(name, difficulty)
        +show_results(entry)
    }

    class HomeView
    class AboutView
    class SetupView
    class ArcanaModal
    class GameView
    class ResultsView

    Card --> CardState
    LeaderboardEntry --> Difficulty
    MemoryGame --> Difficulty
    MemoryGame *-- Card
    MemoryGame ..> LeaderboardEntry : builds
    Storage ..> LeaderboardEntry : persists

    CLI --> MemoryGame
    CLI ..> Storage

    App *-- AudioManager
    App --> HomeView
    App --> AboutView
    App --> SetupView
    App --> GameView
    App --> ResultsView

    HomeView ..> Storage : reads top 10
    SetupView ..> ArcanaModal : opens
    SetupView ..> Storage : checks player
    GameView --> MemoryGame
    ResultsView ..> Storage : saves run
```

> Shared utility modules (`src/config.py`, `core/board.py`, `core/models.validate_player_name`, `gui/theme.py`, and `main.py`) are omitted from the diagram edges to keep it readable.

---

## Installation

### Requirements

- **Python 3.12+** (with standard-library **Tkinter** available)
- **[uv](https://docs.astral.sh/uv/)** (recommended) or `pip`

### Runtime Dependencies

- `numpy>=2.5.5` — board reshaping in `board.py`
- `pillow>=13.0.0` — loading and resizing WebP tarot artwork for Tkinter
- `pygame-ce>=2.5.9` — cross-platform MP3 BGM and WAV SFX playback

### Setup with `uv` (Recommended)

```bash
git clone https://github.com/AhmedMohamady1/matching-game.git
cd matching-game
uv sync
```

### Setup with `pip`

```bash
git clone https://github.com/AhmedMohamady1/matching-game.git
cd matching-game
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install .
```

---

## Running the Application

### Launch the GUI

```bash
uv run matching-game
```

Or run the entry module directly:

```bash
uv run python -m matching_game.main
```

### Launch the Standalone CLI (Headless Core)

```bash
uv run python -m matching_game.cli.cli
```

> **Note:** Run commands from the repository root so relative asset and leaderboard paths defined in `src/config.py` resolve directly (`assets/` and `data/leaderboard.csv` also fall back to the repository root inside the GUI/audio managers).

---

## Verification & Testing

### Linting

```bash
uv run ruff check src
```

### Automated Tests

`pytest` is included in the `dev` dependency group. Once unit test modules are added under `tests/`, run:

```bash
uv run pytest
```

### Manual & Scripted Verification Checklist

- **Input validation:** Blank names, whitespace-only names, and special characters are rejected with inline errors; existing names are detected case-insensitively.
- **Gameplay rules (`GR01`–`GR13`):** Verify timer stays at `00:00` until the first click, clicking the same card twice is ignored, matched cards stay locked, extra clicks are ignored during the mismatch pause, and completing the last pair transitions cleanly to Results.
- **Timer cancellation:** Click **Restart**, **Back**, and **Main Menu** during an active mismatch delay and confirm no stale flip-back or crash occurs.
- **Leaderboard persistence:** Confirm completed runs survive app restarts, incomplete/restarted runs are never written, and deleting or corrupting `data/leaderboard.csv` recovers cleanly without crashing.
- **Shuffle check:** Verify repeated calls to `generate_board()` produce exact pairs, distinct `Card` object instances, and varied layouts.

---

## Credits & Disclaimer

All tarot card artwork, background music (*Beneath the Mask — instrumental version*), and sound effects are from **Atlus' *Persona 5 Royal***. This project is built strictly for educational purposes as part of the ITI AI & Machine Learning Track curriculum.
