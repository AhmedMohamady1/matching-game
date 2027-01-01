# Memory Match Game — UML Diagram

A simplified class diagram showing the core architecture and main relationships. Paste into [mermaid.live](https://mermaid.live) or render directly on GitHub.

```mermaid
classDiagram
    direction TB

    %% ===== CORE =====
    class Difficulty {
        <<enum>>
        EASY / MEDIUM / HARD
        +rows, cols, multiplier
        +pairs() int
    }

    class CardState {
        <<enum>>
        HIDDEN
        REVEALED
        MATCHED
    }

    class Card {
        +int number
        +str name
        +str image_path
        +CardState card_state
    }

    class LeaderboardEntry {
        +str name
        +int score
        +Difficulty difficulty
        +float time_seconds
        +int attempts
        +to_list() list
    }

    class MemoryGame {
        +Difficulty difficulty
        +list~list~Card~~ board
        +int score, streak, attempts
        +bool is_won
        +dict cards_tracker
        +flip_card(x, y) bool
        +check_cards(c1, c2)
        +calculate_final_score() int
        +build_entry(name) LeaderboardEntry
        +reset()
    }

    class Storage {
        <<core/storage.py>>
        +write_player_run(entry)
        +read_leaderboard(difficulty, limit) list
    }

    %% ===== AUDIO & CLI =====
    class AudioManager {
        +bool muted
        +play_bgm()
        +play_sfx(name)
        +toggle_mute() bool
    }

    class CLI {
        <<cli/cli.py>>
        +play_game(name, difficulty)
        +main()
    }

    %% ===== GUI =====
    class App {
        <<tk.Tk>>
        +AudioManager audio
        +show_home()
        +show_about()
        +show_setup()
        +start_game(name, difficulty)
        +show_results(entry)
    }

    class HomeView
    class AboutView
    class SetupView
    class ArcanaModal
    class GameView
    class ResultsView

    %% ===== RELATIONSHIPS =====
    Card --> CardState
    LeaderboardEntry --> Difficulty
    MemoryGame --> Difficulty
    MemoryGame *-- Card
    MemoryGame ..> LeaderboardEntry : builds
    Storage ..> LeaderboardEntry : persists

    CLI --> MemoryGame
    CLI ..> Storage

    App *-- AudioManager
    App --> HomeView
    App --> AboutView
    App --> SetupView
    App --> GameView
    App --> ResultsView

    HomeView ..> Storage : reads top 10
    SetupView ..> ArcanaModal : opens
    SetupView ..> Storage : checks player
    GameView --> MemoryGame
    ResultsView ..> Storage : saves run
```

> Shared utility modules (`src/config.py`, `core/board.py`, `core/models.validate_player_name`, `gui/theme.py`, and `main.py`) are omitted from the diagram edges to keep it readable.
