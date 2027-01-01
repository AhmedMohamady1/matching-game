import csv
from pathlib import Path

import config
from matching_game.core.models import Difficulty, LeaderboardEntry


def ensure_csv(path: Path) -> None:
    """Create the leaderboard CSV with expected headers if missing or malformed."""
    path.parent.mkdir(parents=True, exist_ok=True)

    first_row = None
    if path.exists():
        with path.open("r", newline="", encoding="utf-8") as f:
            first_row = next(csv.reader(f), None)

    if first_row != config.LEADERBOARD_HEADERS:
        with path.open("w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(config.LEADERBOARD_HEADERS)


def write_player_run(entry: LeaderboardEntry):
    """Append a completed `LeaderboardEntry` row to the leaderboard CSV file."""
    path = Path(config.LEADERBOARD_PATH)
    ensure_csv(path)

    with path.open("a", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(entry.to_list())


def read_leaderboard(difficulty: Difficulty | None = None, limit=10):
    """Read, validate, filter, and rank leaderboard entries from the CSV file."""
    path = Path(config.LEADERBOARD_PATH)
    ensure_csv(path)

    entries = []

    with path.open("r", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            try:
                entry = LeaderboardEntry(
                    name=row["name"],
                    score=int(row["score"]),
                    difficulty=Difficulty[row["difficulty"].upper()],
                    time_seconds=float(row["time_seconds"]),
                    attempts=int(row["attempts"]),
                    # datetime.fromtimestamp(e.timestamp).strftime("%Y-%m-%d %H:%M")
                    timestamp=float(row["timestamp"]),
                )
            except (KeyError, ValueError, TypeError):
                continue

            if difficulty is None or entry.difficulty == difficulty:
                entries.append(entry)

    entries.sort(
        key=lambda e: (-e.score, -e.difficulty.multiplier, e.time_seconds, e.attempts)
    )
    return entries[:limit]
