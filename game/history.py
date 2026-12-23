from core.interfaces import Move
from game.game_state import GameState

class GameHistory:
    def __init__(self, initial_state):
        self.undo_stack = []
        self.redo_stack = []
        self.state = initial_state

    def apply_move(self, move :Move):
        """Apply a move and save the previous state for undo."""
        new_state = self.state.apply(move)
        self.undo_stack.append(self.state)
        self.state = new_state
        self.redo_stack.clear()

    def undo(self):
        if not self.undo_stack:
            return False
        
        self.redo_stack.append(self.state)
        self.state = self.undo_stack.pop()
        return True

    def redo(self):
        if not self.redo_stack:
            return False
        
        self.undo_stack.append(self.state)
        self.state = self.redo_stack.pop()
        return True
    
    def current_state(self)-> GameState:
        return self.state  #return the current state of the game