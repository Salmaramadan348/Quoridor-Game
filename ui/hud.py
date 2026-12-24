import pygame

from ui.board_view import BoardView


class HUD:

    MUTED = (194, 177, 211)
    CARD = (48, 30, 86)
    BUTTON = (68, 45, 112)
    BUTTON_HOVER = (92, 62, 145)
    DISABLED = (44, 30, 74)
    GREEN = (100, 220, 130)
    AMBER = (255, 210, 100)

    LABELS = {
        "move": "Move (M)",
        "wall": "Wall (W)",
        "rotate": "Rotate wall (R)",
        "undo": "Undo",
        "redo": "Redo",
        "save": "Save",
        "load": "Load",
        "new": "New game (N)",
        "menu": "Main menu",
    }

    def __init__(self, screen, x=760):

        self.screen = screen
        self.x = x
        self.width = 310

        self.bold = pygame.font.SysFont("segoeui", 21, bold=True)
        self.font = pygame.font.SysFont("segoeui", 17)
        self.msg_font = pygame.font.SysFont("segoeui", 18, bold=True)
        self.big = pygame.font.SysFont("segoeui", 30, bold=True)

        half = (self.width - 12) // 2
        right = x + half + 12
        quarter = (self.width - 30) // 4          # four small buttons, 10 px apart

        self.buttons = {
            "move": pygame.Rect(x, 332, half, 44),
            "wall": pygame.Rect(right, 332, half, 44),
            "rotate": pygame.Rect(x, 384, self.width, 40),
            "undo": pygame.Rect(x, 456, quarter, 40),
            "redo": pygame.Rect(x + (quarter + 10), 456, quarter, 40),
            "save": pygame.Rect(x + 2 * (quarter + 10), 456, quarter, 40),
            "load": pygame.Rect(x + 3 * (quarter + 10), 456, quarter, 40),
            "new": pygame.Rect(x, 660, half, 52),
            "menu": pygame.Rect(right, 660, half, 52),
        }

    # -------------------------------------------------
    # Buttons
    # -------------------------------------------------

    def _disabled(self, name, mode, can_undo, can_redo):

        return (
            (name == "rotate" and mode != "wall")
            or (name == "undo" and not can_undo)
            or (name == "redo" and not can_redo)
        )

    def get_action(self, position, mode, can_undo=False, can_redo=False):
        """Name of the clicked button, or None (also None for a disabled button)."""

        for name, rect in self.buttons.items():

            if rect.collidepoint(position):

                if self._disabled(name, mode, can_undo, can_redo):
                    return None

                return name

        return None

    # -------------------------------------------------
    # Small drawing helpers
    # -------------------------------------------------

    def _text(self, text, font, color, **position):

        surface = font.render(text, True, color)

        self.screen.blit(surface, surface.get_rect(**position))

    def _box(self, rect, color, border=None):

        pygame.draw.rect(self.screen, color, rect, border_radius=14)

        if border:
            pygame.draw.rect(
                self.screen, border, rect, width=2, border_radius=14
            )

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

    # -------------------------------------------------
    # Drawing
    # -------------------------------------------------

    def draw(self, current_player, walls_left, mode, message="",
             winner=None, thinking=False, names=None,
             can_undo=False, can_redo=False):

        names = names or {}

        def label(player):
            return names.get(player, f"Player {player}")

        colors = {1: BoardView.PINK, 2: BoardView.PURPLE_LIGHT}
        white = BoardView.WHITE
        x = self.x

        # ---------------- turn card
        turn = pygame.Rect(x, 51, self.width, 62)
        self._box(turn, self.CARD)

        pygame.draw.circle(
            self.screen,
            colors[winner if winner is not None else current_player],
            (x + 30, turn.centery), 11
        )

        if winner is not None:
            turn_text = "Game over"
        elif label(current_player) == "You":
            turn_text = "Your turn"
        else:
            turn_text = f"{label(current_player)}'s turn"

        self._text(turn_text, self.bold, white,
                   midleft=(x + 54, turn.centery))

        # ---------------- player cards (name + walls left)
        for player, y in ((1, 127), (2, 219)):

            card = pygame.Rect(x, y, self.width, 80)

            self._box(
                card, self.CARD,
                colors[player]
                if player == current_player and winner is None else None
            )

            pygame.draw.circle(
                self.screen, colors[player], (x + 26, y + 25), 9
            )

            self._text(label(player), self.bold, white,
                       midleft=(x + 44, y + 25))

            self._text(f"{walls_left[player]} walls", self.font, self.MUTED,
                       midright=(card.right - 16, y + 25))

            for i in range(10):

                pygame.draw.rect(
                    self.screen,
                    BoardView.WALL if i < walls_left[player]
                    else self.DISABLED,
                    (x + 18 + i * 28, y + 46, 14, 24),
                    border_radius=5
                )

        # ---------------- buttons
        self._text("Action", self.font, self.MUTED, topleft=(x, 306))
        self._text("Game", self.font, self.MUTED, topleft=(x, 432))

        mouse = pygame.mouse.get_pos()

        for name, rect in self.buttons.items():

            disabled = self._disabled(name, mode, can_undo, can_redo)

            color = self.DISABLED if disabled else self.BUTTON

            if not disabled and rect.collidepoint(mouse):
                color = self.BUTTON_HOVER

            if name == mode:
                color = BoardView.PURPLE_LIGHT

            self._box(rect, color)

            self._text(
                self.LABELS[name], self.bold,
                (120, 104, 150) if disabled else white,
                center=rect.center
            )

        # ---------------- instructions
        if mode == "wall":
            lines = (
                "Click a square to put a wall at its edge.",
                "Right-click or wheel also rotates.",
                "Esc = back to moving.",
            )
        else:
            lines = (
                "Click a highlighted square to move.",
                "W = place a wall.",
                "Z / Y = undo / redo,  S / L = save / load.",
            )

        for i, line in enumerate(lines):
            self._text(line, self.font, self.MUTED,
                       topleft=(x, 508 + i * 22))

        # ---------------- status: winner / thinking / messages
        y = 580

        if winner is not None:

            box = pygame.Rect(x, y, self.width, 64)

            self._box(box, self.CARD, self.GREEN)

            self._text(f"{label(winner)} won!", self.big, self.GREEN,
                       center=box.center)

            return

        if thinking:

            dots = "." * (1 + pygame.time.get_ticks() // 400 % 3)

            self._text(f"Computer is thinking{dots}", self.bold,
                       BoardView.PINK_LIGHT, topleft=(x, y))

            y += 30

        for line in self._wrap(message, self.msg_font, self.width):

            self._text(line, self.msg_font, self.AMBER, topleft=(x, y))

            y += 24