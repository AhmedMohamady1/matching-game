import random
from pathlib import Path

import numpy as np

import config
from matching_game.core.models import Card, Difficulty


def load_cards(cards_dir: str) -> list[Card]:
    """Load all Major Arcana WebP images from `cards_dir` sorted by card number."""
    folder = Path(cards_dir)
    cards = []

    for img_path in folder.glob("*.webp"):
        number_str, name = img_path.stem.split("_", maxsplit=1)
        number = int(number_str)

        cards.append(Card(number=number, name=name, image_path=str(img_path)))

    cards.sort(key=lambda card: card.number)
    return cards


def generate_board(difficulty: Difficulty) -> list[list[Card]]:
    """Build a shuffled 2D grid of unique paired `Card` objects for `difficulty`."""
    rows, cols = difficulty.rows, difficulty.cols
    cards_to_choose_from = load_cards(config.CARDS_DIR)

    board = []

    for _ in range(difficulty.pairs):
        pick = random.choice(cards_to_choose_from)
        board.append(Card(pick.number, pick.name, pick.image_path))
        board.append(Card(pick.number, pick.name, pick.image_path))
        cards_to_choose_from.remove(pick)

    random.shuffle(board)
    board = np.array(board).reshape(rows, cols).tolist()

    return board
