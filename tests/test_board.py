import pygame
from types import SimpleNamespace

from ui.board_view import BoardView, SidePanel


pygame.init()

screen = pygame.display.set_mode((1100, 750))
pygame.display.set_caption("Quoridor - Board Test")

clock = pygame.time.Clock()

board_view = BoardView(screen)
side_panel = SidePanel(screen)

# Fake state for testing the drawing only
state = SimpleNamespace(
    board=SimpleNamespace(
        pawns={
            1: (8, 4),
            2: (0, 4)
        },
        walls=[]
    )
)

running = True

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((19, 13, 48))

    board_view.draw(state)

    side_panel.draw(
        current_player=1,
        walls_left={1: 10, 2: 10},
        mode="Human vs Human"
    )

    pygame.display.flip()
    clock.tick(60)

pygame.quit()