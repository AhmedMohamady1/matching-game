from src.matching_game.core.board import *
import math

class MemoryGame:
    def __init__(self, difficulty: Difficulty) -> None:
        self.difficulty = difficulty
        self.board = generate_board(difficulty)
        self.attempts = 0
        self.elapsed_time = 0
        self.streak = 0
        self.score = 0

    def apply_match_score(self):
        return (self.score + 1 + self.streak, self.streak + 1)

    def apply_mismatch_score(self):
        return (self.score - 1, 0)

    def calculate_final_score(self):
        return round(self.score * self.difficulty.multiplier *  math.pow(0.9, self.elapsed_time / 60))