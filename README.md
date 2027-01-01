# Velvet Arcana — Memory Match Game

![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)

A *Persona*-themed memory matching game built with Python and **Tkinter** as the Python Programming final project for the **ITI AI & Machine Learning Track**.

Match pairs of Major Arcana tarot cards across three difficulty levels, build streaks, beat the clock, and climb the leaderboard. The game logic is fully separate from Tkinter, so you can also play it in the terminal.

https://github.com/user-attachments/assets/5a5f3b00-3f62-49e8-8f7e-d75b699eb07c

---

## Features

- **Home & Leaderboard:** Start a game, check rules, or browse the Top-10 leaderboard filtered by `All | Easy | Medium | Hard` (sorted by score, difficulty, time, then attempts).

![Home Screen and Leaderboard](docs/screenshots/home.png)

- **Game Setup:** Live player name validation (letters, numbers, and spaces), returning vs. new player detection, visual board-size previews, and a scrollable **Major Arcana Compendium** showing all 22 cards.

| Difficulty | Grid | Pairs | Multiplier |
|---|---|---:|---:|
| Easy | `3 × 4` | 6 | `×1` |
| Medium | `4 × 4` | 8 | `×2` |
| Hard | `4 × 6` | 12 | `×3` |

![Game Setup and Difficulty Selection](docs/screenshots/setup.png)

- **Gameplay & Audio:** Top Arcana tracker (`??` unseen → dimmed seen → lit matched), live HUD stats, mismatch hide delay, `Restart` / `Back` / `Main Menu` controls, and looping Persona 5 Royal BGM/SFX with a global **Audio: On / Off** toggle on every screen (falls back silently if no audio device is available).
- **Persistent Leaderboard:** Saves completed runs only to `data/leaderboard.csv` and recovers cleanly if the file is missing or contains malformed rows.
- **Standalone CLI:** Headless terminal interface in `src/matching_game/cli/cli.py` powered by the same `core` package.

---

## How to Play & Scoring

All cards start face-down. Match every pair in as few attempts and as little time as possible:

1. **Flip two cards** — The timer starts on your very first flip.
2. **Match** — Matching pairs stay revealed on the board.
3. **Mismatch** — Non-matching cards flip back after a brief pause (clicks are locked while waiting).

The top **Tracker** shows `??` for unseen cards, a *dimmed* name once seen, and a lit green name once matched.

**Scoring:** Consecutive matches add `+1`, `+2`, `+3`, and so on; a mismatch subtracts `1` and resets the streak (the score never drops below `0`).  
*Example:* `Match +1 → Match +2 → Match +3 → Mismatch −1 → Match +1 (score: 6)`

At completion, the final score applies the difficulty multiplier `M` (`1`, `2`, or `3`) and continuous time decay (−10% per minute over elapsed seconds `t`):

$$\text{Final Score} = \text{round}\!\left(\max(0,\ \text{Play Score}) \times M \times 0.9^{\,\frac{t}{60}}\right)$$

*Example (Easy, `M = 1`, `Play Score = 12`, `t = 90s`):* `round(12 × 1 × 0.9^1.5) = 10`

![About and Rules Screen](docs/screenshots/about.png)

![Run Complete Results Screen](docs/screenshots/results.png)

> For the full specification, `GR01`–`GR13` rule implementations, and verification checklist, see [docs/plan.md](docs/plan.md).

---

## Project Structure

```text
matching-game/
├── assets/
│   ├── audio/          # BGM (MP3) and SFX (WAV)
│   └── images/         # Card back and 22 Major Arcana WebP images
├── data/
│   └── leaderboard.csv # Persistent leaderboard
├── docs/
│   ├── plan.md         # Rules, scoring details, and verification checklist
│   ├── screenshots/    # Application screenshots
│   └── uml_class_diagram_mermaid.md
├── src/
│   ├── config.py       # Paths, name regex, CSV headers
│   └── matching_game/
│       ├── main.py     # GUI entry point
│       ├── audio/      # AudioManager (pygame-ce)
│       ├── cli/        # Standalone CLI
│       ├── core/       # GUI-independent models, board, game, storage
│       └── gui/        # Tkinter shell, theme, modal, and 5 views
├── pyproject.toml
├── uv.lock
└── README.md
```

---

## Architecture Diagram

Editable source: [docs/uml_class_diagram_mermaid.md](docs/uml_class_diagram_mermaid.md)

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

---

## Installation & Running

Requires **Python 3.12+** (with Tkinter). Dependencies: `numpy`, `pillow`, `pygame-ce`.

### With `uv` (Recommended)

```bash
git clone https://github.com/AhmedMohamady1/matching-game.git
cd matching-game
uv sync
```

### With `pip`

```bash
git clone https://github.com/AhmedMohamady1/matching-game.git
cd matching-game
python -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install .
```

### Running

```bash
# Run the GUI
uv run matching-game
# or: uv run python -m matching_game.main

# Run the standalone CLI
uv run python -m matching_game.cli.cli
```

---

## Credits & Disclaimer

All tarot card artwork, background music (*Beneath the Mask — instrumental version*), and sound effects are from **Atlus' *Persona 5 Royal***. Built for educational purposes as part of the ITI AI & Machine Learning Track curriculum.
