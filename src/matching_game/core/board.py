from pathlib import Path
import numpy as np
import random
import math

from matching_game.core.models import Card, Difficulty
import config

def load_cards(cards_dir: str) -> list[Card]:
    folder = Path(cards_dir)
    cards = []

    for img_path in folder.glob("*.webp"):
        number_str, name = img_path.stem.split("_")
        number = int(number_str)

        cards.append(Card(number=number, name=name, image_path=str(img_path)))

    cards.sort(key=lambda card: card.number)
    return cards

def generate_board(difficulty: Difficulty) -> list[list[Card]]:
    rows, cols = difficulty.rows, difficulty.cols
    cards_to_choose_from = load_cards(config.CARDS_DIR)

    board = []

    for _ in range(difficulty.pairs):
        pick = random.choice(cards_to_choose_from)
        board.extend([pick] * 2)
        cards_to_choose_from.remove(pick)

    random.shuffle(board)
    board = np.array(board).reshape(rows, cols).tolist()

    return board

def apply_match_score(score, streak):
    new_score = score + 1 + streak
    new_streak = streak + 1

    return new_score, new_streak

def apply_mismatch_score(score, streak):
    new_score = score - 1
    new_streak = 0

    return new_score, new_streak

def calculate_final_score(self):
    return round(self.score * self.difficulty.multiplier * math.pow(0.9, self.elapsed_time / 60))