from game.history import GameHistory
from game.game_state import GameState

history =GameHistory(GameState())

#Test 1:Apply move
history.apply_move(("move", (7, 4)))
assert history.current_state().board.get_pawn_position(1) == (7, 4)
assert history.current_state().current_player() == 2

print("Test 1 passed :Apply move")

#Test 2 :Undo
assert history.undo() is True
assert history.current_state().board.get_pawn_position(1) == (8, 4)
assert history.current_state().current_player() == 1

print("Test 2 passed: Undo.")

# Test 3: Redo
assert history.redo() is True
assert history.current_state().board.get_pawn_position(1) == (7, 4)
assert history.current_state().current_player() == 2

print("Test 3 passed: Redo.")

# Test 4: Empty undo
history = GameHistory(GameState())
assert history.undo() is False

print("Test 4 passed: Empty undo.")

# Test 5: New move clears redo
history = GameHistory(GameState())
history.apply_move(("move", (7, 4)))
history.undo()
history.apply_move(("move", (8, 3)))
assert history.redo() is False

print("Test 5 passed: New move clears redo.")

#  6 Multiple udo and redo
history = GameHistory(GameState())

history.apply_move(("move", (7, 4)))
history.apply_move(("move", (1, 4)))

assert history.undo() is True
assert history.current_state().board.get_pawn_position(1) == (7, 4)
assert history.undo() is True
assert history.current_state().board.get_pawn_position(1) == (8, 4)
assert history.redo() is True
assert history.current_state().board.get_pawn_position(1) == (7, 4)

print("Test 6 passed: Multiple undo and redo.")