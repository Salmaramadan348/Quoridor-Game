# Move formats:
# - ("move", (row, col))
# - ("wall", (row, col, "H" or "V"))

Move = tuple

class GameState:
    def legal_moves(self) -> list[Move]:
        """Return all legal moves for the current player."""
        ...

    def apply(self, move: Move) -> "GameState":
        """Return a new GameState after applying a legal move."""
        ...

    def current_player(self) -> int:
        """Return the current player's number (1 or 2)."""
        ...

    def shortest_path_len(self, player: int) -> int:
        """Return the shortest path length to the player's goal."""
        ...

    def walls_left(self, player: int) -> int:
        """Return the remaining walls of the specified player."""
        ...

    def winner(self) -> int | None:
        """Return the winning player's number, or None."""
        ...
