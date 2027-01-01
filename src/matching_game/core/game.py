import math
import time

from matching_game.core.board import generate_board
from matching_game.core.models import Card, CardState, Difficulty, LeaderboardEntry


class MemoryGame:
    def __init__(self, difficulty: Difficulty) -> None:
        """Initialize a new memory match session with a shuffled board and zeroed stats."""
        self.difficulty = difficulty
        self.board = generate_board(difficulty)
        self.attempts = 0
        self.streak = 0
        self.score = 0
        self.matched_pairs = 0
        self.is_won = False
        self.revealed_cards = []
        self.cards_tracker = {}
        self.start_time: float | None = None
        self.end_time: float | None = None

    @property
    def remaining_pairs(self) -> int:
        """Return how many unmatched pairs remain on the board."""
        return self.difficulty.pairs - self.matched_pairs

    def flip_card(self, x_pos: int, y_pos: int) -> bool:
        """Reveal a hidden card at `(x_pos, y_pos)`, starting the timer on first flip."""
        if self.is_won or len(self.revealed_cards) > 1:
            return False

        if not (
            0 <= x_pos < self.difficulty.rows and 0 <= y_pos < self.difficulty.cols
        ):
            raise IndexError(f"Position ({x_pos}, {y_pos}) out of bounds")

        card = self.board[x_pos][y_pos]
        if card.card_state in (CardState.REVEALED, CardState.MATCHED):
            return False

        if self.start_time is None:
            self.start_time = time.monotonic()

        card.card_state = CardState.REVEALED
        self.revealed_cards.append(card)
        if card.name not in self.cards_tracker:
            self.cards_tracker[card.name] = CardState.REVEALED
        return True

    def apply_match_score(self):
        """Award `1 + streak` points for a match and increment the active streak."""
        self.score += 1 + self.streak
        self.streak += 1

    def apply_mismatch_score(self):
        """Deduct 1 point (floored at 0) for a mismatch and reset the streak to 0."""
        self.score = max(0, self.score - 1)
        self.streak = 0

    def calculate_final_score(self):
        """Compute the rounded final score using difficulty multiplier and time decay."""
        return round(
            self.score
            * self.difficulty.multiplier
            * math.pow(0.9, self.elapsed_time / 60)
        )

    def match_cards(self):
        """Record a matched pair and mark the game won when all pairs are found."""
        self.matched_pairs += 1
        if self.matched_pairs == self.difficulty.pairs:
            self.is_won = True
            self.end_time = time.monotonic()

    def check_cards(self, card_1: Card, card_2: Card):
        """Compare two revealed cards, update states/score/tracker, and increment attempts."""
        if self.is_won or card_1 is card_2:
            return
        if card_1.number == card_2.number:
            card_1.card_state = CardState.MATCHED
            card_2.card_state = CardState.MATCHED
            self.apply_match_score()
            self.match_cards()
            self.cards_tracker[card_1.name] = CardState.MATCHED
        else:
            card_1.card_state = CardState.HIDDEN
            card_2.card_state = CardState.HIDDEN
            self.apply_mismatch_score()
        self.attempts += 1
        self.revealed_cards = []

    @property
    def elapsed_time(self) -> float:
        """Return elapsed play seconds from first flip until win (or current time)."""
        if self.start_time is None:
            return 0.0
        end = self.end_time if self.end_time is not None else time.monotonic()
        return end - self.start_time

    def build_entry(self, player_name: str) -> LeaderboardEntry | None:
        """Build a `LeaderboardEntry` if the game is won, otherwise return `None`."""
        if self.is_won:
            entry = LeaderboardEntry(
                name=player_name,
                score=self.calculate_final_score(),
                difficulty=self.difficulty,
                time_seconds=self.elapsed_time,
                attempts=self.attempts,
                timestamp=time.time(),
            )
            return entry
        else:
            return None

    def reset(self):
        """Reshuffle the board and reset all stats, tracker entries, and timer state."""
        self.board = generate_board(self.difficulty)
        self.attempts = 0
        self.streak = 0
        self.score = 0
        self.matched_pairs = 0
        self.is_won = False
        self.revealed_cards = []
        self.cards_tracker = {}
        self.start_time = None
        self.end_time = None
