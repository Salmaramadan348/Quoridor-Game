import pygame


class BoardView:

    BOARD_SIZE = 9

    # Same palette as Main Menu
    BG_TOP = (19, 13, 48)
    BG_BOTTOM = (35, 18, 76)

    PURPLE = (119, 45, 190)
    PURPLE_LIGHT = (169, 86, 235)
    PINK = (232, 65, 170)
    PINK_LIGHT = (246, 125, 207)

    WHITE = (255, 255, 255)

    CELL = (58, 37, 100)
    CELL_EDGE = (92, 62, 140)
    VALID_FILL = (96, 48, 128)
    WALL = (255, 190, 232)
    INVALID = (235, 87, 87)

    def __init__(self, screen):

        self.screen = screen

        self.cell_size = 65
        self.gap = 7

        self.board_x = 70
        self.board_y = 65

        # Player colors follow Main Menu palette
        self.player_colors = {
            1: self.PINK,
            2: self.PURPLE_LIGHT
        }

        # Draw background once
        self.background = self._make_background()

    # -------------------------------------------------
    # Geometry
    # -------------------------------------------------

    def cell_rect(self, row, col):

        x = self.board_x + col * (self.cell_size + self.gap)
        y = self.board_y + row * (self.cell_size + self.gap)

        return pygame.Rect(
            x, y,
            self.cell_size,
            self.cell_size
        )

    def wall_rect(self, row, col, direction):

        cell = self.cell_rect(row, col)
        length = self.cell_size * 2 + self.gap

        if direction == "H":
            return pygame.Rect(
                cell.x,
                cell.bottom - 1,
                length,
                9
            )

        return pygame.Rect(
            cell.right - 1,
            cell.y,
            9,
            length
        )

    def pixel_to_cell(self, position):

        x, y = position
        step = self.cell_size + self.gap

        col = (x - self.board_x) // step
        row = (y - self.board_y) // step

        if not (
            0 <= row < self.BOARD_SIZE
            and 0 <= col < self.BOARD_SIZE
        ):
            return None

        if self.cell_rect(row, col).collidepoint(position):
            return int(row), int(col)

        return None

    # -------------------------------------------------
    # Background
    # -------------------------------------------------

    def _make_background(self):

        width, height = self.screen.get_size()
        surface = pygame.Surface((width, height))

        for y in range(height):

            ratio = y / max(height, 1)

            color = [
                int(a * (1 - ratio) + b * ratio)
                for a, b in zip(
                    self.BG_TOP,
                    self.BG_BOTTOM
                )
            ]

            pygame.draw.line(
                surface,
                color,
                (0, y),
                (width, y)
            )

        # Soft glowing circles
        glow = pygame.Surface(
            (width, height),
            pygame.SRCALPHA
        )

        for color, fx, fy, fr in (
            ((135, 35, 205, 35), 0.15, 0.35, 0.40),
            ((190, 35, 170, 28), 0.88, 0.18, 0.34),
            ((65, 45, 180, 30), 0.65, 0.90, 0.38),
        ):

            pygame.draw.circle(
                glow,
                color,
                (
                    int(width * fx),
                    int(height * fy)
                ),
                int(height * fr)
            )

        surface.blit(glow, (0, 0))

        return surface

    # -------------------------------------------------
    # Main Board Drawing
    # -------------------------------------------------

    def draw(self, state, valid_moves=None, preview=None, preview_valid=True):

        self.screen.blit(
            self.background,
            (0, 0)
        )

        self.draw_frame()

        # Draw board cells
        for row in range(self.BOARD_SIZE):
            for col in range(self.BOARD_SIZE):

                rect = self.cell_rect(row, col)

                pygame.draw.rect(
                    self.screen,
                    self.CELL,
                    rect,
                    border_radius=10
                )

                pygame.draw.rect(
                    self.screen,
                    self.CELL_EDGE,
                    rect,
                    width=1,
                    border_radius=10
                )

        # Highlight valid moves (GameController gives the real pawn moves,
        # jumps and diagonal jumps included)
        for move_type, position in valid_moves or []:

            if move_type == "move":

                rect = self.cell_rect(*position)

                pygame.draw.rect(
                    self.screen,
                    self.VALID_FILL,
                    rect,
                    border_radius=10
                )

                pygame.draw.rect(
                    self.screen,
                    self.PINK_LIGHT,
                    rect,
                    width=2,
                    border_radius=10
                )

                pygame.draw.circle(
                    self.screen,
                    self.PINK_LIGHT,
                    rect.center,
                    7
                )

        self.draw_walls(state)
        self.draw_pawns(state)

        # The controller validates the wall: green-ish = legal, red = illegal
        if preview is not None:
            self.draw_wall_preview(preview, preview_valid)

    # -------------------------------------------------
    # Board Frame
    # -------------------------------------------------

    def draw_frame(self):

        size = (
            self.BOARD_SIZE * self.cell_size
            + (self.BOARD_SIZE - 1) * self.gap
        )

        frame = pygame.Rect(
            self.board_x,
            self.board_y,
            size,
            size
        ).inflate(28, 28)

        card = pygame.Surface(
            frame.size,
            pygame.SRCALPHA
        )

        pygame.draw.rect(
            card,
            (255, 255, 255, 22),
            card.get_rect(),
            border_radius=22
        )

        pygame.draw.rect(
            card,
            (210, 160, 235, 90),
            card.get_rect(),
            width=2,
            border_radius=22
        )

        self.screen.blit(
            card,
            frame.topleft
        )

    # -------------------------------------------------
    # Players
    # -------------------------------------------------

    def draw_pawns(self, state):

        for player, position in state.board.pawns.items():

            center = self.cell_rect(*position).center
            radius = self.cell_size // 3

            color = self.player_colors[player]

            # Soft glow
            size = radius * 2 + 20

            glow = pygame.Surface(
                (size, size),
                pygame.SRCALPHA
            )

            pygame.draw.circle(
                glow,
                (*color, 70),
                (size // 2, size // 2),
                size // 2
            )

            self.screen.blit(
                glow,
                glow.get_rect(center=center)
            )

            # Pawn
            pygame.draw.circle(
                self.screen,
                color,
                center,
                radius
            )

            pygame.draw.circle(
                self.screen,
                self.WHITE,
                center,
                radius,
                3
            )

    # -------------------------------------------------
    # Walls
    # -------------------------------------------------

    def draw_walls(self, state):

        for row, col, direction in state.board.walls:

            pygame.draw.rect(
                self.screen,
                self.WALL,
                self.wall_rect(row, col, direction),
                border_radius=5
            )

    def draw_wall_preview(self, wall, valid=True):

        rect = self.wall_rect(*wall)

        ghost = pygame.Surface(
            rect.size,
            pygame.SRCALPHA
        )

        pygame.draw.rect(
            ghost,
            (*(self.PURPLE_LIGHT if valid else self.INVALID), 190),
            ghost.get_rect(),
            border_radius=5
        )

        pygame.draw.rect(
            ghost,
            self.WHITE,
            ghost.get_rect(),
            width=1,
            border_radius=5
        )

        self.screen.blit(
            ghost,
            rect.topleft
        )