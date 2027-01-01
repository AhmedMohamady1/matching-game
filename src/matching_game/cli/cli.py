from datetime import datetime

from matching_game.core.game import MemoryGame
from matching_game.core.models import (
    CardState,
    Difficulty,
    validate_player_name,
)
from matching_game.core.storage import read_leaderboard, write_player_run


def format_time(seconds: float) -> str:
    """Format elapsed seconds as `MM:SS`."""
    mins, secs = divmod(int(seconds), 60)
    return f"{mins:02d}:{secs:02d}"


def format_timestamp(ts: float) -> str:
    """Format a Unix timestamp as `YYYY-MM-DD HH:MM`."""
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M")


def display_tracker(game: MemoryGame) -> None:
    """Print the current Arcana tracker showing unseen, seen, and matched cards."""
    items = []
    for name, state in game.cards_tracker.items():
        if state == CardState.MATCHED:
            items.append(name)
        else:
            items.append(f"({name})")

    unseen_count = game.difficulty.pairs - len(game.cards_tracker)
    items.extend(["??"] * unseen_count)
    print("Arcana: " + " | ".join(items))


def display_board(game: MemoryGame) -> None:
    """Render the current card grid to stdout with row and column indices."""
    cols = game.difficulty.cols
    col_header = "     " + "  ".join(f"{c:^12}" for c in range(cols))
    print(col_header)
    print("     " + "-" * (cols * 14 - 2))

    for r, row in enumerate(game.board):
        cells = []
        for card in row:
            text = "??" if card.card_state == CardState.HIDDEN else card.name[:12]
            cells.append(f"{text:^12}")
        print(f"{r:>2} | " + "  ".join(cells))


def display_stats(game: MemoryGame) -> None:
    """Print live match counts, attempts, score, streak, and elapsed time."""
    print(
        f"\nMatched: {game.matched_pairs}/{game.difficulty.pairs} | "
        f"Remaining: {game.remaining_pairs} | "
        f"Attempts: {game.attempts} | Score: {game.score} | "
        f"Streak: {game.streak} | Time: {format_time(game.elapsed_time)}"
    )


def prompt_player_name() -> str:
    """Prompt until the user enters a valid player name."""
    while True:
        raw = input("Enter player name: ")
        valid, result = validate_player_name(raw)
        if valid:
            return result
        print(f"Invalid name: {result}")


def prompt_difficulty() -> Difficulty:
    """Prompt the user to choose Easy, Medium, or Hard difficulty."""
    options = list(Difficulty)
    print("\nSelect difficulty:")
    for idx, diff in enumerate(options, start=1):
        print(f"  {idx}. {diff.label} ({diff.rows}x{diff.cols}, {diff.pairs} pairs)")

    while True:
        choice = input("Choice (1-3): ").strip()
        if choice in {"1", "2", "3"}:
            return options[int(choice) - 1]
        print("Please enter 1, 2, or 3.")


def prompt_card_coords(game: MemoryGame, label: str) -> tuple[int, int] | str:
    """Prompt for valid card coordinates `(row, col)` or a `restart`/`quit` command."""
    while True:
        raw = (
            input(f"{label} card (row col, or 'r' restart / 'q' quit): ")
            .strip()
            .lower()
        )
        if raw in {"r", "restart"}:
            return "restart"
        if raw in {"q", "quit", "exit"}:
            return "quit"

        parts = raw.split()
        if len(parts) != 2:
            print("Enter two numbers separated by a space, e.g. '0 1'.")
            continue

        try:
            r, c = int(parts[0]), int(parts[1])
            if not (0 <= r < game.difficulty.rows and 0 <= c < game.difficulty.cols):
                print(
                    f"Out of bounds. Rows: 0-{game.difficulty.rows - 1}, "
                    f"Cols: 0-{game.difficulty.cols - 1}."
                )
                continue
            return r, c
        except ValueError:
            print("Please enter valid integers for row and column.")


def display_leaderboard(difficulty: Difficulty | None = None) -> None:
    """Print the top-10 leaderboard optionally filtered by difficulty."""
    title = difficulty.label if difficulty else "All"
    print(f"\n=== Leaderboard ({title}) ===")
    entries = read_leaderboard(difficulty=difficulty, limit=10)
    if not entries:
        print("No completed runs yet.")
        return

    print(
        f"{'Rank':<5} {'Player':<16} {'Score':<7} {'Diff':<8} "
        f"{'Time':<7} {'Attempts':<9} {'Date'}"
    )
    print("-" * 72)
    for rank, e in enumerate(entries, start=1):
        print(
            f"{rank:<5} {e.name:<16} {e.score:<7} {e.difficulty.label:<8} "
            f"{format_time(e.time_seconds):<7} {e.attempts:<9} "
            f"{format_timestamp(e.timestamp)}"
        )


def play_game(player_name: str, difficulty: Difficulty) -> None:
    """Run one complete interactive CLI game session and save completed runs."""
    game = MemoryGame(difficulty)

    while not game.is_won:
        display_stats(game)
        display_tracker(game)
        display_board(game)

        # Flip up to two cards (MemoryGame enforces max 2 revealed, no dupes, and starts timer)
        action = None
        while len(game.revealed_cards) < 2:
            label = "First" if len(game.revealed_cards) == 0 else "Second"
            choice = prompt_card_coords(game, label)
            if choice in ("restart", "quit"):
                action = choice
                break

            r, c = choice
            if not game.flip_card(r, c):
                print("Card is already revealed or matched. Pick another.")
                continue

            display_board(game)

        if action == "restart":
            print("\nRestarting game...")
            game.reset()
            continue
        if action == "quit":
            return

        card_1, card_2 = game.revealed_cards
        if card_1.number == card_2.number:
            print(f"MATCH! You found {card_1.name}!")
        else:
            print(f"No match: {card_1.name} != {card_2.name}")

        game.check_cards(card_1, card_2)

        if not game.is_won:
            input("Press Enter to continue...")

    entry = game.build_entry(player_name)
    if entry is not None:
        print("\n=== YOU WIN! ===")
        print(f"Player: {entry.name}")
        print(f"Difficulty: {entry.difficulty.label}")
        print(f"Attempts: {entry.attempts}")
        print(f"Time: {format_time(entry.time_seconds)}")
        print(f"Final Score: {entry.score}")

        write_player_run(entry)
        display_leaderboard(difficulty)


def main() -> None:
    """Run the main CLI menu loop for starting games or viewing the leaderboard."""
    print("=== Persona: Memory Match (CLI) ===")
    while True:
        print("\n1. New Game\n2. Leaderboard\n3. Exit")
        choice = input("Choice: ").strip()
        if choice == "1":
            name = prompt_player_name()
            diff = prompt_difficulty()
            play_game(name, diff)
        elif choice == "2":
            display_leaderboard(None)
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Please enter 1, 2, or 3.")


if __name__ == "__main__":
    main()
