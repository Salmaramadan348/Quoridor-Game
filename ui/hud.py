
import pygame


class HUD:

    def __init__(self, screen):

        self.screen = screen

        self.font = pygame.font.Font(None, 30)
        self.big_font = pygame.font.Font(None, 45)

        self.reset_rect = pygame.Rect(
            800, 500, 150, 45
        )

        self.quit_rect = pygame.Rect(
            800, 560, 150, 45
        )

    def draw_text(self, text, x, y, color=(255, 255, 255)):

        surface = self.font.render(
            str(text), True, color
        )

        self.screen.blit(surface, (x, y))

    def draw_button(self, text, rect):

        pygame.draw.rect(
            self.screen,
            (65, 90, 120),
            rect,
            border_radius=8
        )

        pygame.draw.rect(
            self.screen,
            (200, 200, 200),
            rect,
            2,
            border_radius=8
        )

        surface = self.font.render(
            text, True, (255, 255, 255)
        )

        self.screen.blit(
            surface,
            surface.get_rect(center=rect.center)
        )

    def draw(self, state, message=""):

        current = state.current_player()

        self.draw_text(
            "QUORIDOR",
            800, 60,
            (230, 190, 100)
        )

        self.draw_text(
            f"Current Turn: Player {current}",
            800, 130
        )

        self.draw_text(
            f"Player 1 Walls: {state.walls_left(1)}",
            800, 200,
            (230, 100, 100)
        )

        self.draw_text(
            f"Player 2 Walls: {state.walls_left(2)}",
            800, 250,
            (100, 150, 240)
        )

        if message:

            self.draw_text(
                message,
                800, 350,
                (255, 210, 100)
            )

        winner = state.winner()

        if winner is not None:

            surface = self.big_font.render(
                f"Player {winner} Wins!",
                True,
                (100, 220, 130)
            )

            self.screen.blit(surface, (800, 420))

        self.draw_button("RESET", self.reset_rect)
        self.draw_button("QUIT", self.quit_rect)

    def handle_event(self, event):

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                if self.reset_rect.collidepoint(event.pos):
                    return "reset"

                if self.quit_rect.collidepoint(event.pos):
                    return "quit"

        return None
