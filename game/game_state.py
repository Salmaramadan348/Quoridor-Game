from core.interfaces import Move, GameState as GameStateInterface
from game.board import Board
from game.rules import get_legal_moves
from game.pathfinding import shortest_path_len as calculate_shortest_path

class GameState(GameStateInterface):
    def __init__(self,
                  board: Board=None,
                  player:int=1 , 
                  remaining_walls:dict[int,int]=None ,
                  game_winner:int=None):

        # validation
        if player not in (1, 2):
            raise ValueError("Invalid player number.")

        if remaining_walls is not None:
            if (
                set(remaining_walls) != {1, 2}
                or any(
                    not isinstance(count, int)
                    or isinstance(count, bool)
                    or not 0 <= count <= 10
                    for count in remaining_walls.values()
                )
            ):
                raise ValueError("Invalid remaining wall counts.")
            
            if game_winner not in (None, 1, 2):
                raise ValueError("Invalid winner.")
                
        # Initialize the game state 
        self.board = board.copy() if board is not None else Board()
        self._current_player = player
        self.remaining_walls = (dict(remaining_walls) if remaining_walls is not None else {1: 10, 2: 10})
        self._winner = game_winner

    def legal_moves(self) -> list[Move]:
        if self._winner is not None:
            return []

        moves = get_legal_moves(self.board, self._current_player)
        # A player cannot place a wall if they have none remaining.
        if self.remaining_walls[self._current_player] == 0:
            moves = [move for move in moves if move[0] == "move"]

        return moves

    def apply(self,move:Move) -> 'GameState':

        if move not in self.legal_moves():
            raise ValueError(f"Illegal move.")

        new_board = self.board.copy()
        new_walls = dict(self.remaining_walls)
        move_type, position = move

        if move_type == "move":
            new_board.move_pawn(self._current_player, position)

        elif move_type == "wall":
            new_board.add_wall(position)
            new_walls[self._current_player] -= 1

        # Check whether the current player reached their goal.
        row, col = new_board.get_pawn_position(self._current_player)

        if self._current_player == 1 and row == 0:
            new_winner = 1

        elif self._current_player == 2 and row == Board.SIZE - 1:
            new_winner = 2

        else:
            new_winner = None

        next_player = 2 if self._current_player == 1 else 1
        return GameState(new_board, next_player, new_walls, new_winner)

    def current_player(self) -> int:
        return self._current_player

    def shortest_path_len(self, player: int) -> int:
        return calculate_shortest_path(self.board, player)

    def walls_left(self, player: int) -> int: 
        if player not in (1, 2):
            raise ValueError("Invalid player number.")
    
        return self.remaining_walls[player]
    
    def winner(self) -> int | None: 
        return self._winner