import json
from game.game_state import GameState
from game.board import Board
def save_game(state: GameState, filename: str) -> None:
    data = {
        "pawns": {
            str(player): list(position)
            for player, position in state.board.pawns.items()
        },
        "walls": [
            list(wall) for wall in state.board.walls
        ],
        "current_player": state.current_player(),
        "remaining_walls": {
            str(player): state.walls_left(player)
            for player in (1, 2)
        },
        "winner": state.winner()
    }

    with open(filename, "w") as file:
        json.dump(data, file, indent=4)

def load_game(filename: str) -> GameState:
    with open(filename, "r") as file:
        data = json.load(file)

    board = Board(
        pawns={
            int(player): tuple(position)
            for player, position in data["pawns"].items()
        },
        walls={
            tuple(wall) for wall in data["walls"]
        }
    )

    remaining_walls = {
        int(player): count
        for player, count in data["remaining_walls"].items()
    }

    return GameState(
        board=board,
        player=data["current_player"],
        remaining_walls=remaining_walls,
        game_winner=data["winner"]
    )