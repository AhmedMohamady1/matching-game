import re

cards_dir = "assets/images/cards"
card_back = "assets/images/card_back.webp"
bgm = "assets/audio/bgm/Beneath the Mask -instrumental version-.mp3"
sfx_dir = "assets/audio/sfx"
name_pattern = re.compile(r"^[A-Za-z0-9 ]+$")
data = "data/player_runs.csv"
leaderboard_headers = ["name", "score", "difficulty", "time_seconds", "attempts", "timestamp",]