from enum import Enum

class Difficulty(Enum):
    EASY = (3, 4, 1)
    MEDIUM = (4, 4, 2)
    HARD = (4, 6, 3)

    def __init__(self, rows: int, cols: int, multiplier):
        self.rows = rows
        self.cols = cols
        self.multiplier = multiplier

class Card:
    def __init__(self, number: int, name: str, image_path: str, state=0, seen=False) -> None:
        self.number = number
        self.name = name
        self.image_path = image_path
        self.card_state = state # 0 Hidden, 1 Revealed, 2 Matched
        self.seen = seen
