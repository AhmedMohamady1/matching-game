from src.matching_game.core.models import LeaderboardEntry
import csv
from pathlib import Path
import config

def ensure_csv(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

    first_row = None
    if path.exists():
        with path.open("r", newline="", encoding="utf-8") as f:
            first_row = next(csv.reader(f), None)

    if first_row != config.LEADERBOARD_HEADERS:
        with path.open("w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(config.LEADERBOARD_HEADERS)

def write_player_run(entry: LeaderboardEntry):
    path = Path(config.LEADERBOARD_PATH)
    ensure_csv(path)

    with path.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerow(entry.to_csv())