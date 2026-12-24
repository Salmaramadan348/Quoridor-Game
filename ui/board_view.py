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


# =====================================================
# SIDE PANEL
# =====================================================

class SidePanel:

    MUTED = (194, 177, 211)
    CARD = (48, 30, 86)
    BUTTON = (68, 45, 112)
    DISABLED = (44, 30, 74)

    def __init__(self, screen, x=760):

        self.screen = screen
        self.x = x
        self.width = 310

        self.bold = pygame.font.SysFont(
            "segoeui", 21, bold=True
        )

        self.font = pygame.font.SysFont(
            "segoeui", 17
        )

        self.big = pygame.font.SysFont(
            "segoeui", 30, bold=True
        )

        half = (self.width - 12) // 2
        right = x + half + 12

        # Action buttons
        self.buttons = {

            "move": pygame.Rect(
                x, 335, half, 50
            ),

            "wall": pygame.Rect(
                right, 335, half, 50
            ),

            "rotate": pygame.Rect(
                x, 397, self.width, 46
            ),

            "new": pygame.Rect(
                x, 660, half, 52
            ),

            "menu": pygame.Rect(
                right, 660, half, 52
            ),
        }

    # -------------------------------------------------
    # Button Actions
    # -------------------------------------------------

    def get_action(self, position, mode):

        """
        Return the clicked action name.

        The GameController is responsible for
        executing the returned action.
        """

        for name, rect in self.buttons.items():

            if rect.collidepoint(position):

                if name == "rotate" and mode != "wall":
                    return None

                # ui/main.py executes the returned action:
                # move / wall -> change interaction mode, rotate -> rotate the wall,
                # new -> reset the game, menu -> back to the main menu

                return name

        return None

    # -------------------------------------------------
    # Text
    # -------------------------------------------------

    def _text(self, text, font, color, **position):

        surface = font.render(
            text,
            True,
            color
        )

        self.screen.blit(
            surface,
            surface.get_rect(**position)
        )

    # -------------------------------------------------
    # Glass Cards
    # -------------------------------------------------

    def _box(self, rect, color, border=None):

        pygame.draw.rect(
            self.screen,
            color,
            rect,
            border_radius=14
        )

        if border:

            pygame.draw.rect(
                self.screen,
                border,
                rect,
                width=2,
                border_radius=14
            )

    # -------------------------------------------------
    # Side Panel Drawing
    # -------------------------------------------------

    def draw(self, current_player, walls_left, mode,
             message="", winner=None, thinking=False, notice="", names=None):

        colors = {
            1: BoardView.PINK,
            2: BoardView.PURPLE_LIGHT
        }

        white = BoardView.WHITE
        x = self.x

        names = names or {}

        def label(player):
            return names.get(player, f"Player {player}")

        # ---------------------------------------------
        # Turn Card
        # ---------------------------------------------

        turn = pygame.Rect(
            x, 51, self.width, 62
        )

        self._box(
            turn,
            self.CARD
        )

        pygame.draw.circle(
            self.screen,
            colors[current_player],
            (x + 30, turn.centery),
            11
        )

        self._text(
            "Game over" if winner is not None
            else "Your turn" if label(current_player) == "You"
            else f"{label(current_player)}'s turn",
            self.bold,
            white,
            midleft=(x + 54, turn.centery)
        )

        # ---------------------------------------------
        # Player Cards
        # ---------------------------------------------

        for player, y in ((1, 127), (2, 219)):

            card = pygame.Rect(
                x, y,
                self.width, 80
            )

            self._box(
                card,
                self.CARD,
                colors[player]
                if player == current_player
                else None
            )

            pygame.draw.circle(
                self.screen,
                colors[player],
                (x + 26, y + 25),
                9
            )

            self._text(
                label(player),
                self.bold,
                white,
                midleft=(x + 44, y + 25)
            )

            self._text(
                f"{walls_left[player]} walls",
                self.font,
                self.MUTED,
                midright=(card.right - 16, y + 25)
            )

            # Wall indicators
            for i in range(10):

                color = (
                    BoardView.WALL
                    if i < walls_left[player]
                    else self.DISABLED
                )

                pygame.draw.rect(
                    self.screen,
                    color,
                    (
                        x + 18 + i * 28,
                        y + 46,
                        14,
                        24
                    ),
                    border_radius=5
                )

        # ---------------------------------------------
        # Actions
        # ---------------------------------------------

        self._text(
            "Action",
            self.font,
            self.MUTED,
            topleft=(x, 308)
        )

        labels = {
            "move": "Move (M)",
            "wall": "Wall (W)",
            "rotate": "Rotate wall (R)",
            "new": "New game (N)",
            "menu": "Main menu",
        }

        mouse = pygame.mouse.get_pos()

        for name, rect in self.buttons.items():

            disabled = (
                name == "rotate"
                and mode != "wall"
            )

            color = (
                self.DISABLED
                if disabled
                else self.BUTTON
            )

            if not disabled and rect.collidepoint(mouse):
                color = (92, 62, 145)

            if name == mode:
                color = BoardView.PURPLE_LIGHT

            self._box(rect, color)

            self._text(
                labels[name],
                self.bold,
                (120, 104, 150) if disabled else white,
                center=rect.center
            )

        # ---------------------------------------------
        # Instructions
        # ---------------------------------------------

        if mode == "wall":

            lines = (
                "Click between squares to place a wall.",
                "Right-click or wheel also rotates.",
                "Esc = back to moving.",
            )

        else:

            lines = (
                "Click a highlighted square to move.",
                "Press W to place a wall.",
            )

        for i, line in enumerate(lines):

            self._text(
                line,
                self.font,
                self.MUTED,
                topleft=(x, 464 + i * 27)
            )

        self._draw_status(message, winner, thinking, notice, label)

    # -------------------------------------------------
    # Status area: winner, AI thinking, errors
    # -------------------------------------------------

    def _wrap(self, text, font, width):

        lines, line = [], ""

        for word in text.split():

            trial = f"{line} {word}".strip()

            if font.size(trial)[0] <= width or not line:
                line = trial
            else:
                lines.append(line)
                line = word

        if line:
            lines.append(line)

        return lines

    def _draw_status(self, message, winner, thinking, notice, label):

        x, y = self.x, 560

        if winner is not None:

            box = pygame.Rect(x, y, self.width, 84)

            self._box(box, self.CARD, (100, 220, 130))

            self._text(
                f"{label(winner)} won!",
                self.big,
                (100, 220, 130),
                center=box.center
            )

            return

        if thinking:

            dots = "." * (1 + pygame.time.get_ticks() // 400 % 3)

            self._text(
                f"Computer is thinking{dots}",
                self.bold,
                BoardView.PINK_LIGHT,
                topleft=(x, y)
            )

            y += 34

        if message:

            for line in self._wrap(message, self.bold, self.width):

                self._text(
                    line,
                    self.bold,
                    (255, 210, 100),
                    topleft=(x, y)
                )

                y += 28

        if notice:

            for line in self._wrap(notice, self.font, self.width):

                self._text(
                    line,
                    self.font,
                    self.MUTED,
                    topleft=(x, y + 4)
                )

                y += 22