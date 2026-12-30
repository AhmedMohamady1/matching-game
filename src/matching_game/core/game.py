from src.matching_game.core.board import *
from src.matching_game.core.models import CardState
import math

class MemoryGame:
    def __init__(self, difficulty: Difficulty) -> None:
        self.difficulty = difficulty
        self.board = generate_board(difficulty)
        self.attempts = 0
        self.elapsed_time = 0
        self.streak = 0
        self.score = 0

    def flip_card(self, x_pos: int, y_pos: int) -> bool:
        if not (0 <= x_pos < self.difficulty.rows and 0 <= y_pos < self.difficulty.cols):
            raise IndexError(f"Position ({x_pos}, {y_pos}) out of bounds")

        card = self.board[x_pos][y_pos]
        if card.card_state in (CardState.REVEALED, CardState.MATCHED):
            return False

        card.card_state = CardState.REVEALED
        card.seen = True
        return True

    def match_cards(self, card_1: Card, card_2: Card):
        if card_1.number == card_2.number:
            card_1.card_state = CardState.MATCHED
            card_2.card_state = CardState.MATCHED
            self.score, self.streak = apply_match_score(self.score, self.streak)
        else:
            card_1.card_state = CardState.HIDDEN
            card_2.card_state = CardState.HIDDEN
            self.score, self.streak = apply_mismatch_score(self.score, self.streak)
        self.attempts += 1