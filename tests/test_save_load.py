import os
from game.game_state import GameState
from game.save_load import save_game,load_game

filename = "test_save.json"

# Test 1: Save and load initial state
state = GameState()

save_game(state, filename)
loaded_state = load_game(filename)
assert loaded_state.current_player() == 1
assert loaded_state.walls_left(1) == 10
assert loaded_state.walls_left(2) == 10
assert loaded_state.winner() is None

print("Test 1 passed: Initial state saved and loaded.")

# Test 2: Save and load after moves
state = state.apply(("move", (7, 4)))
state = state.apply(("move", (1, 4)))
state = state.apply(("wall", (3, 3, "H")))

save_game(state, filename)
loaded_state = load_game(filename)

assert loaded_state.board.pawns == state.board.pawns
assert loaded_state.board.walls == state.board.walls
assert loaded_state.current_player() == state.current_player()
assert loaded_state.walls_left(1) == state.walls_left(1)
assert loaded_state.walls_left(2) == state.walls_left(2)

print("Test 2 passed: Game with moves saved and loaded.")

# os.remove(filename)
# print("All save/load tests passed.")