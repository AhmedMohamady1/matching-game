# Memory Match Game Plan

## 1. Overview
A **Persona** themed memory card-matching game built in Python with **Tkinter**. Players match pairs of Major Arcana tarot cards across three difficulty levels while managing streaks, time decay, and a persistent CSV leaderboard.

The application consists of **5 main screens**:
1. **Home**
2. **About**
3. **Difficulty Selection (Game Setup)**
4. **Game**
5. **Results**

### Global UI Elements
- **Persistent Mute Button (Top-Right):** Visible on every screen to toggle Background Music (BGM) and Sound Effects (SFX) on/off at any time.
- **Audio:** Background music and sound effects for card flips, matches, mismatches, button clicks, and game completion.

---

## 2. Screen Contents & Flow

### 2.1 Home Screen
- **Navigation Buttons:**
  - **Start Game** $\rightarrow$ navigates to *Difficulty Selection*
  - **About** $\rightarrow$ navigates to *About*
  - **Exit Game** $\rightarrow$ safely closes the application
- **Leaderboard Panel (Top 10):**
  - **Filter Radio Buttons:** `All` | `Easy` | `Medium` | `Hard`
  - **Displayed Columns:** Rank, Player Name, Score, Difficulty, Time, Attempts, Date/Time
  - **Sorting Order:**
    1. **Score** (highest first)
    2. **Difficulty** (secondary tie-breaker, e.g., Hard $>$ Medium $>$ Easy)
    3. **Time** (third tie-breaker, fastest first)
    4. **Attempts** (fourth tie-breaker, fewest first)

### 2.2 About Screen
- Brief project overview and objective.
- Short *How to Play* summary.
- Asset credits/resources (Arcana artwork, audio/SFX).
- Link to the GitHub repository.
- **Back Button** $\rightarrow$ returns to *Home*.

### 2.3 Difficulty Selection (Game Setup) Screen
- **Player Name Input:**
  - **Validation:** Must not be empty (after trimming whitespace); allows **alphanumeric characters and spaces only**. Displays whether it is a **new player** or an **existing player** (by checking the leaderboard CSV), and shows an inline error message if invalid.
- **Difficulty Options:**
  - **Easy:** $3 \times 4$ grid (6 pairs) — $\times 1$ multiplier
  - **Medium:** $4 \times 4$ grid (8 pairs) — $\times 2$ multiplier
  - **Hard:** $4 \times 6$ grid (12 pairs) — $\times 3$ multiplier
- **Check Cards Button:** Opens a pop-up/modal displaying all 22 Major Arcana cards and their names for reference.
- **Start Button:** Validates the player name and launches the *Game* screen with the selected difficulty.
- **Back Button:** Returns to *Home*.

### 2.4 Game Screen
- **Top Arcana Tracker List:**
  - Displays one slot per pair in the current game, starting as `??`.
  - When the player flips a card for the first time, its slot updates to the card's name **greyed out** (indicating seen, not yet matched).
  - When the pair is matched, the name turns **normal color**.
  - *(Note: Board cards themselves always flip back to hidden after a mismatch delay to preserve the memory mechanic.)*
- **HUD / Stats Bar:**
  - **Matched Pairs:** e.g., `Matched: 2/8`
  - **Remaining Pairs:** e.g., `Remaining: 6`
  - **Attempts:** Increments by 1 only after two valid cards are selected.
  - **Current Score:** Live running play score (floored at `0`).
  - **Current Streak:** Active consecutive match streak.
  - **Elapsed Time:** Starts strictly on the **first card click**.
- **Card Grid:**
  - All cards start face-down.
  - Maximum of 2 unmatched cards revealed at once.
  - Ignores clicks on the same card twice in one attempt.
  - Ignores clicks on already matched cards.
  - Locks additional card clicks during the mismatch hide delay.
  - Locks all gameplay actions once all pairs are matched.
- **Controls:**
  - **Restart:** Resets the board, reshuffles cards, and resets timer, score, streak, attempts, and tracker using the same player name and difficulty. Cancels any pending mismatch timer.
  - **Back:** Returns to *Difficulty Selection*. Cancels any pending mismatch timer.
  - **Main Menu:** Returns to *Home*. Cancels any pending mismatch timer.

### 2.5 Results Screen
- **Run Summary:**
  - Player Name
  - Final Score
  - Difficulty
  - Completion Time
  - Total Attempts
  - Place on Leaderboard (within the selected difficulty / overall)
- **Persistence:** Automatically saves **completed games only** to the CSV leaderboard file.
- **Buttons:**
  - **Play Again** (restarts with same difficulty & name)
  - **Change Difficulty** (returns to *Difficulty Selection*)
  - **Main Menu** (returns to *Home*)

---

## 3. Scoring System

### During Gameplay (Live Play Score)
- **Correct Match:** Adds points equal to the current consecutive **streak**:
  - 1st match in a row: `+1`
  - 2nd match in a row: `+2`
  - $n$-th match in a row: $+n$
- **Incorrect Match (Mismatch):** Deducts `1` point and resets the streak to `0`.
- **Floor:** The score can never drop below `0`.
- *(Note: Attempts are reflected in the score via mismatch deductions and streak resets.)*

### At Completion (Final Score)
The final score applies the **difficulty multiplier** and a **continuous time-decay factor**, then rounds to the nearest integer:

$$\text{Final Score} = \text{round}\!\left(\max(0,\ \text{Play Score}) \times M \times 0.9^{\,\frac{t}{60}}\right)$$

Where:
- $M$ = Difficulty Multiplier (`Easy` = $1$, `Medium` = $2$, `Hard` = $3$)
- $t$ = Total elapsed time in seconds (continuous minutes: $t / 60$)

### Worked Example
- **Easy** ($M = 1$, 6 pairs), **Play Score** = `12`, completed in **90 seconds** ($1.5$ minutes):
  $$\text{Final Score} = \text{round}\!\left(12 \times 1 \times 0.9^{1.5}\right) = \text{round}(12 \times 0.8538) = \mathbf{10}$$

---

## 4. Data Persistence & Error Handling
- **Leaderboard Storage:** Saved in a local **CSV** file (e.g., `data/leaderboard.csv`) with columns:
  `name,score,difficulty,time_seconds,attempts,timestamp`
- **Graceful Recovery:**
  - If the CSV file is missing, automatically create it with headers.
  - If the CSV file is corrupted or contains malformed rows, handle `(KeyError, ValueError, TypeError)` gracefully without crashing and log/skip invalid rows.
- **Pending Timers:** Always cancel any scheduled Tkinter `after(...)` mismatch callback when clicking **Restart**, **Back**, or **Main Menu**, or when closing the window.
- **Only Completed Games Saved:** Incomplete, restarted, or exited games are never written to the leaderboard.

## 5. Project Structure (`src/` Layout)

To keep the core logic executable and testable independently of Tkinter:

```text
memory-match-game/
├── assets/
│   ├── audio/
│   │   ├── bgm/
│   │   └── sfx/
│   └── images/
│       ├── card_back.webp
│       └── cards/
├── data/
│   └── leaderboard.csv
├── src/
│   ├── config.py
│   └── matching_game/
│       ├── __init__.py
│       ├── main.py
│       ├── cli.py
│       ├── audio/
│       │   └── audio_manager.py
│       ├── core/
│       │   ├── __init__.py
│       │   ├── board.py
│       │   ├── game.py
│       │   ├── models.py
│       │   └── storage.py
│       └── gui/
│           ├── app.py
│           ├── arcana_modal.py
│           ├── about_view.py
│           ├── game_view.py
│           ├── home_view.py
│           ├── results_view.py
│           └── setup_view.py
├── tests/
├── .gitignore
├── pyproject.toml
└── README.md
```

### Module Responsibilities

- `src/config.py` — Asset paths, name validation regex (`NAME_PATTERN`), leaderboard path, and CSV headers.
- `src/matching_game/core/models.py` — `Difficulty`, `CardState`, `Card`, `LeaderboardEntry`, and `validate_player_name()`.
- `src/matching_game/core/board.py` — `load_cards()` and `generate_board()`.
- `src/matching_game/core/game.py` — `MemoryGame` (flipping, matching, mismatch handling, streak, live & final scoring, timer, `cards_tracker`, `build_entry()`, `reset()`, win detection).
- `src/matching_game/core/storage.py` — `ensure_csv()`, `write_player_run()`, `read_leaderboard()`.
- `src/matching_game/audio/audio_manager.py` — BGM/SFX playback and global mute toggle.
- `src/matching_game/cli.py` — Standalone command-line interface for headless testing of core logic.
- `src/matching_game/gui/` — Tkinter application shell, persistent top-right mute button, `ArcanaModal`, and the 5 screens.
- `src/matching_game/main.py` — Application entry point.