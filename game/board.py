from dataclasses import dataclass ,field
from typing import ClassVar

Position = tuple[int,int]
Wall = tuple[int,int,str]  # (row, col, orientation)

@dataclass
class Board:
    SIZE: ClassVar[int] = 9

    START_POSITIONS: ClassVar[dict[int, Position]] ={
        1: (8, 4),  # Player 1 starts at center of  the top    
        2: (0, 4),  # Player 2 starts at center of the bottom
    }

    pawns: dict[int, Position] = field(default_factory=lambda: dict(Board.START_POSITIONS))

    walls: set[Wall] = field(default_factory=set)

    def __post_init__(self):
        self.pawns = dict(self.pawns) 
        self.walls = set(self.walls)

    def copy(self) -> "Board":
        """Return an independent copy of the board."""
        return Board(pawns=self.pawns, walls=self.walls)

    @staticmethod
    def is_inside(pos: Position) -> bool:
        """Check if a position is inside the board boundaries."""
        row, col = pos
        return (
            0 <= row < Board.SIZE 
            and 0 <= col < Board.SIZE
        )

    @staticmethod
    def is_valid_wall_position(wall:Wall) -> bool:
        """Check wall position and orientation."""
        row, col, orientation = wall
        return (
            0 <= row < Board.SIZE - 1
            and 0 <= col < Board.SIZE - 1
            and orientation in ["H", "V"]
        )

    def get_pawn_position(self, player:int) -> Position:
        """Return the current position of the specified player's pawn."""

        if player not in self.pawns:
            raise ValueError("Invalid player number.")
        
        return self.pawns[player]

    def move_pawn(self, player:int, position:Position) -> None:
        """Move the specified player's pawn to a new position."""
        if player not in self.pawns:
            raise ValueError("Invalid player number.")

        if not self.is_inside(position):
            raise ValueError(" position is outside the board .")
        
        self.pawns[player] = position

    def add_wall(self, wall:Wall) -> None:
        """Add a wall to the board."""
        if not self.is_valid_wall_position(wall):
            raise ValueError("Invalid wall position or orientation.")
        
        self.walls.add(wall)