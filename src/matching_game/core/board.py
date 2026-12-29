from matching_game.core.models import Card, Difficulty
from pathlib import Path
import numpy as np
import random

def load_cards(cards_dir: str) -> list[Card]:
    folder = Path(cards_dir)
    cards = []

    for img_path in folder.glob("*.webp"):
        number_str, name = img_path.stem.split("_")
        number = int(number_str)

        cards.append(Card(number=number, name=name, image_path=str(img_path)))

    cards.sort(key=lambda card: card.number)
    return cards

def generate_board(difficulty):
    rows, cols = difficulty.rows, difficulty.cols
    cards_to_choose_from = load_cards("assets/images/cards")

    board = []

    for i in range(rows * cols // 2):
        pick = random.choice(cards_to_choose_from)
        board.extend([pick] * 2)
        cards_to_choose_from.remove(pick)

    random.shuffle(board)
    board = np.array(board).reshape(rows, cols)

    return board

def apply_match_score(score, streak):
    return (score + 1 + streak, streak + 1)

def apply_mismatch_score(score):
    return (score - 1, 0)