# Memory Match Game Plan

## 1. Overview
A **Persona 5 Royal** themed memory card-matching game built in Python with **Tkinter**. Players match pairs of Major Arcana tarot cards across three difficulty levels while managing streaks, time decay, and a persistent CSV leaderboard.

The application consists of **5 main screens**:
1. **Home**
2. **About & Rules**
3. **Difficulty Selection (Game Setup)**
4. **Game**
5. **Results**

### Global UI Elements
- **Persistent Mute Button (Top-Right):** Visible on every screen (`Audio: On` / `Audio: Off`) to toggle Background Music (BGM) and Sound Effects (SFX) on/off at any time.
- **Audio:** Looping background music and sound effects for card selection, flipping, matches, mismatches, and game completion. Falls back gracefully to silent mode if no audio device is available.

---

## 2. Screen Contents & Flow

### 2.1 Home Screen
- **Navigation Buttons:**
  - **Start Game** → navigates to *Difficulty Selection*
  - **About & Rules** → navigates to *About & Rules*
  - **Exit Game** → safely closes the application
- **Leaderboard Panel (Top 10):**
  - **Filter Radio Buttons:** `All` | `Easy` | `Medium` | `Hard`
  - **Displayed Columns:** Rank, Player Name, Score, Difficulty, Time, Attempts, Date/Time
  - **Sorting Order:**
    1. **Score** (highest first)
    2. **Difficulty** (secondary tie-breaker: Hard > Medium > Easy)
    3. **Time** (third tie-breaker, fastest first)
    4. **Attempts** (fourth tie-breaker, fewest first)

### 2.2 About & Rules Screen
- Visual *How to Play* card examples (Flip two cards, Match, Mismatch).
- Compact **Tracker** (`??`, dimmed seen, lit matched) and **Boards** (`Easy`, `Medium`, `Hard`) tables.
- Concise **Scoring** rule with an inline streak example and a collapsible **How is the final score calculated?** section containing the formula, variable legend, and worked example.
- Auto-scrolling canvas with native trackpad and mouse-wheel support when expanded.
- Asset credits (Atlus' *Persona 5 Royal*) and clickable link to the GitHub repository.
- **Back Button** → returns to *Home*.

### 2.3 Difficulty Selection (Game Setup) Screen
- **Player Name Input:**
  - **Validation:** Must not be empty (after trimming whitespace); allows **alphanumeric characters and spaces only**. Displays only **New player**, **Existing player** (case-insensitive check against the leaderboard CSV), or an inline validation error.
  - Clears automatically when navigating from *Home*, clicking **Back** from a game, or clicking **Change Difficulty** on Results.
- **Difficulty Options (with visual grid previews):**
  - **Easy:** `3 × 4` grid (6 pairs) — `×1` multiplier
  - **Medium:** `4 × 4` grid (8 pairs) — `×2` multiplier
  - **Hard:** `4 × 6` grid (12 pairs) — `×3` multiplier
- **Check Arcana Cards Button:** Opens a smoothly scrollable canvas modal displaying all 22 Major Arcana cards and their names for reference.
- **Start Game Button:** Validates the player name and launches the *Game* screen with the selected difficulty.
- **Back Button:** Returns to *Home*.

### 2.4 Game Screen
- **Top Arcana Tracker List:**
  - Displays one slot per pair in the current game, starting as `??`.
  - When the player flips a card for the first time, its slot updates to the card's name **greyed out** (indicating seen, not yet matched).
  - When the pair is matched, the name turns **normal color**.
  - *(Note: Board cards themselves always flip back to hidden after a mismatch delay to preserve the memory mechanic.)*
- **HUD / Stats Bar:**
  - **Player Name**
  - **Matched Pairs:** e.g., `2/8`
  - **Remaining Pairs:** e.g., `6`
  - **Attempts:** Increments by 1 only after two valid cards are selected.
  - **Current Score:** Live running play score (floored at `0`).
  - **Current Streak:** Active consecutive match streak.
  - **Elapsed Time:** Starts strictly on the **first valid card flip**.
- **Card Grid:**
  - All cards start face-down.
  - Maximum of 2 unmatched cards revealed at once.
  - Ignores clicks on the same card twice in one attempt.
  - Ignores clicks on already matched cards.
  - Locks additional card clicks during the mismatch hide delay (`850 ms`).
  - Locks all gameplay actions once all pairs are matched.
- **Controls:**
  - **Restart:** Resets the board, reshuffles cards, and resets timer, score, streak, attempts, and tracker using the same player name and difficulty. Cancels any pending timers.
  - **Back:** Returns to *Difficulty Selection* with the name field cleared. Cancels any pending timers.
  - **Main Menu:** Returns to *Home*. Cancels any pending timers.

### 2.5 Results Screen
- **Run Summary:**
  - Player Name
  - Final Score
  - Difficulty
  - Completion Time
  - Total Attempts
  - Place on Leaderboard (within the selected difficulty and overall)
- **Persistence:** Automatically saves **completed games only** to the CSV leaderboard file.
- **Buttons:**
  - **Play Again** (restarts with same difficulty & name)
  - **Change Difficulty** (returns to *Difficulty Selection* with the name field cleared)
  - **Main Menu** (returns to *Home*)

---

## 3. Game Rules (`GR01`–`GR13`)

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

---

## 4. Scoring System

### During Gameplay (Live Play Score)
- **Correct Match:** Adds `1 + current streak` points, then increments the streak by `1`:
  - 1st match in a row: `+1`
  - 2nd match in a row: `+2`
  - *n*-th match in a row: `+n`
- **Incorrect Match (Mismatch):** Deducts `1` point and resets the streak to `0`.
- **Floor:** The score can never drop below `0` (`max(0, score - 1)`).
- *(Note: Attempts are reflected in the score via mismatch deductions and streak resets.)*

**Live Sequence Example:**
`Match (+1)` → `Match (+2)` → `Match (+3)` → `Mismatch (−1)` → `Match (+1)` = **6 points** (streak = 1)

### At Completion (Final Score)
The final score applies the **difficulty multiplier** and a **continuous time-decay factor**, then rounds to the nearest integer:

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

---

## 5. Data Persistence & Error Handling
- **Leaderboard Storage:** Saved in a local **CSV** file (`data/leaderboard.csv`) with columns:
  `name,score,difficulty,time_seconds,attempts,timestamp`
- **Graceful Recovery:**
  - If the CSV file is missing or its header is invalid, automatically recreate it with headers.
  - If the CSV file contains malformed rows, handle `(KeyError, ValueError, TypeError)` gracefully without crashing and skip invalid rows.
- **Pending Timers:** Always cancel any scheduled Tkinter `after(...)` mismatch, timer, or win-transition callback when clicking **Restart**, **Back**, or **Main Menu**, or when closing the window.
- **Only Completed Games Saved:** Incomplete, restarted, or exited games are never written to the leaderboard.

---

## 6. Design Decisions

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

## 7. Manual & Scripted Verification Checklist

- **Input validation:** Blank names, whitespace-only names, and special characters are rejected with inline errors; existing names are detected case-insensitively.
- **Gameplay rules (`GR01`–`GR13`):** Verify timer stays at `00:00` until the first click, clicking the same card twice is ignored, matched cards stay locked, extra clicks are ignored during the mismatch pause, and completing the last pair transitions cleanly to Results.
- **Timer cancellation:** Click **Restart**, **Back**, and **Main Menu** during an active mismatch delay and confirm no stale flip-back or crash occurs.
- **Leaderboard persistence:** Confirm completed runs survive app restarts, incomplete/restarted runs are never written, and deleting or corrupting `data/leaderboard.csv` recovers cleanly without crashing.
- **Shuffle check:** Verify repeated calls to `generate_board()` produce exact pairs, distinct `Card` object instances, and varied layouts.
- **Name field reset:** Confirm navigating from **Home**, clicking **Back** during a game, or clicking **Change Difficulty** on Results clears the player name input, while **Play Again** preserves it.

---

## 8. Project Structure (`src/` Layout)

To keep the core logic executable and testable independently of Tkinter:

```text
matching-game/
├── assets/
│   ├── audio/
│   │   ├── bgm/
│   │   └── sfx/
│   └── images/
│       ├── card_back.webp
│       └── cards/
├── data/
│   └── leaderboard.csv
├── docs/
│   ├── ai_usage_log.md
│   ├── plan.md
│   ├── project_requirements.pdf
│   ├── screenshots/
│   │   ├── home.png
│   │   ├── setup.png
│   │   ├── results.png
│   │   └── about.png
│   ├── uml-diagram.png
│   └── uml_class_diagram_mermaid.md
├── src/
│   ├── config.py
│   └── matching_game/
│       ├── __init__.py
│       ├── main.py
│       ├── audio/
│       │   ├── __init__.py
│       │   └── audio_manager.py
│       ├── cli/
│       │   └── cli.py
│       ├── core/
│       │   ├── board.py
│       │   ├── game.py
│       │   ├── models.py
│       │   └── storage.py
│       └── gui/
│           ├── __init__.py
│           ├── app.py
│           ├── theme.py
│           ├── home_view.py
│           ├── about_view.py
│           ├── setup_view.py
│           ├── arcana_modal.py
│           ├── game_view.py
│           └── results_view.py
├── pyproject.toml
├── uv.lock
└── README.md
```

### Module Responsibilities

- `src/config.py` — Asset paths, name validation regex (`NAME_PATTERN`), leaderboard path, and CSV headers.
- `src/matching_game/core/models.py` — `Difficulty`, `CardState`, `Card`, `LeaderboardEntry`, and `validate_player_name()`.
- `src/matching_game/core/board.py` — `load_cards()` and `generate_board()`.
- `src/matching_game/core/game.py` — `MemoryGame` (flipping, matching, mismatch handling, streak, live & final scoring, timer, `cards_tracker`, `build_entry()`, `reset()`, win detection).
- `src/matching_game/core/storage.py` — `ensure_csv()`, `write_player_run()`, `read_leaderboard()`.
- `src/matching_game/audio/audio_manager.py` — BGM/SFX playback and global mute toggle (`pygame-ce`).
- `src/matching_game/cli/cli.py` — Standalone command-line interface for headless testing of core logic.
- `src/matching_game/gui/` — Tkinter application shell, theme helpers, persistent top-right mute button, `ArcanaModal`, and the 5 screens.
- `src/matching_game/main.py` — Application entry point.
