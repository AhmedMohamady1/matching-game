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

| Rule | Expected Behavior | How It Is Handled |
|---|---|---|
| GR01 | All cards start face-down. | `Card.__init__()` defaults `card_state` to `CardState.HIDDEN`, and `generate_board()` creates two distinct `Card` instances per pair before shuffling with `random.shuffle()` and reshaping with NumPy. |
| GR02 | At most two unmatched cards may be revealed at once. | `MemoryGame.flip_card()` returns `False` immediately when `len(self.revealed_cards) > 1`. |
| GR03 | Do not accept the same card twice in one attempt. | `MemoryGame.flip_card()` ignores cards whose state is already `CardState.REVEALED`, and `check_cards()` includes a `card_1 is card_2` early-return guard. |
| GR04 | Previously matched cards cannot be selected again. | `MemoryGame.flip_card()` ignores cards in `CardState.MATCHED`; `GameView._render_card()` and `_on_card_hover()` also disable hover highlights and reset the cursor to `arrow`. |
| GR05 | Matching cards remain visible. | When `card_1.number == card_2.number`, `check_cards()` sets both cards and their `cards_tracker` entry to `CardState.MATCHED`, and `GameView` keeps their front images displayed with a green border. |
| GR06 | Non-matching cards hide automatically after a short delay. | On a mismatch, `GameView._on_card_click()` schedules `self.after(850, _resolve_mismatch)`, which calls `game.check_cards()` to set both cards back to `CardState.HIDDEN` and re-renders the board. |
| GR07 | Prevent additional selections while a mismatch is waiting to hide. | While `self._mismatch_after_id is not None`, `GameView._on_card_click()` and `_on_card_hover()` return early, locking all card clicks until `_resolve_mismatch()` finishes. |
| GR08 | Count one attempt only after two valid cards are selected. | `self.attempts += 1` executes only inside `MemoryGame.check_cards()`, after two distinct valid cards have been compared. |
| GR09 | The game ends when all pairs are matched. | `MemoryGame.match_cards()` increments `matched_pairs`; when it equals `difficulty.pairs`, it sets `is_won = True` and records `end_time = time.monotonic()`. `GameView` then transitions to `ResultsView`. |
| GR10 | Restart resets the board, timer, score, and attempts. | `GameView._on_restart()` calls `_cancel_timers()` first, then calls `game.reset()` (reshuffles a new board and clears `attempts`, `streak`, `score`, `matched_pairs`, `is_won`, `revealed_cards`, `cards_tracker`, `start_time`, and `end_time`) and rebuilds the grid widgets. |
| GR11 | Only completed games are recorded in the leaderboard. | `MemoryGame.build_entry()` returns `None` unless `self.is_won` is `True`, and `write_player_run()` is called only inside `ResultsView._save_once()` after a win. |
| GR12 | Do not accept further gameplay actions after completion. | `flip_card()`, `check_cards()`, `_on_card_click()`, `_on_card_hover()`, and `_tick_timer()` all exit early once `self.is_won` is `True`. |
| GR13 | The timer starts on the first card click. | `start_time` initializes to `None` (`elapsed_time` returns `0.0`). On the first valid `flip_card()`, `start_time` is set once to `time.monotonic()`, and `GameView._start_timer_loop()` begins ticking the HUD every `200 ms`. |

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

## 7. Project Structure (`src/` Layout)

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
