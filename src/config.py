import re

CARDS_DIR = "assets/images/cards"
CARDS_BACK_PATH = "assets/images/card_back.webp"
BGM_PATH = "assets/audio/bgm/Beneath the Mask -instrumental version-.mp3"
SFX_PATH = "assets/audio/sfx"
NAME_PATTERN = re.compile(r"^[A-Za-z0-9 ]+$")
LEADERBOARD_PATH = "data/leaderboard.csv"
LEADERBOARD_HEADERS = [
    "name",
    "score",
    "difficulty",
    "time_seconds",
    "attempts",
    "timestamp",
]
