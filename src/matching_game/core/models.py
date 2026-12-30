from enum import Enum
import config

class Difficulty(Enum):
    EASY = ("Easy", 3, 4, 1)
    MEDIUM = ("Medium", 4, 4, 2)
    HARD = ("Hard", 4, 6, 3)

    def __init__(self, label: str, rows: int, cols: int, multiplier):
        self.label = label
        self.rows = rows
        self.cols = cols
        self.multiplier = multiplier

    @property
    def pairs(self) -> int:
        return self.rows * self.cols // 2   
class CardState(Enum):
    HIDDEN = "hidden"
    REVEALED = "revealed"
    MATCHED = "matched"
class Card:
    def __init__(self, number: int, name: str, image_path: str, state=CardState.HIDDEN, seen=False) -> None:
        self.number = number
        self.name = name
        self.image_path = image_path
        self.card_state = state
        self.seen = seen

class LeaderboardEntry:
    def __init__(self, name: str, score: int, difficulty: Difficulty, time_seconds: int, attempts: int, timestamp: str) -> None:
        self.name = name
        self.score = score
        self.difficulty = difficulty
        self.time_seconds = time_seconds
        self.attempts = attempts
        self.timestamp = timestamp

    def to_csv(self) -> str:
        return f"{self.name},{self.score},{self.difficulty.label},{self.time_seconds},{self.attempts},{self.timestamp}"

def validate_player_name(raw_name: str) -> tuple[bool, str]:
    cleaned = raw_name.strip()
    if not cleaned:
        return False, "Player name cannot be empty."
    if not config.NAME_PATTERN.match(cleaned):
        return False, "Use only letters, numbers, and spaces."
    return True, cleaned