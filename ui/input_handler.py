import pygame


class InputHandler:

    def __init__(self, board_view):

        self.board_view = board_view

        self.wall_mode = False
        self.wall_direction = "H"

        self.selected_move = None
        self.preview = None

    @property
    def mode(self):
        """'wall' or 'move' (the names the side panel uses for its buttons)."""
        return "wall" if self.wall_mode else "move"

    def set_mode(self, mode):

        self.wall_mode = mode == "wall"
        self.preview = None

    def rotate(self):

        self.wall_direction = (
            "V" if self.wall_direction == "H" else "H"
        )

        if self.wall_mode:
            self.update_preview(pygame.mouse.get_pos())

    def handle_event(self, event):

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_w:
                self.set_mode("move" if self.wall_mode else "wall")

            elif event.key == pygame.K_m:
                self.set_mode("move")

            elif event.key == pygame.K_r:
                self.rotate()

            elif event.key == pygame.K_h:
                self.wall_direction = "H"

            elif event.key == pygame.K_v:
                self.wall_direction = "V"

            elif event.key == pygame.K_ESCAPE:
                self.set_mode("move")

        if event.type == pygame.MOUSEMOTION:

            if self.wall_mode:
                self.update_preview(event.pos)

        if event.type == pygame.MOUSEWHEEL:

            if self.wall_mode:
                self.rotate()

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                cell = self.board_view.pixel_to_cell(
                    event.pos
                )

                if cell is None:
                    return None

                if self.wall_mode:

                    if self.preview is not None:
                        return ("wall", self.preview)

                else:

                    return ("move", cell)

            elif event.button == 3 and self.wall_mode:
                self.rotate()

        return None

    def update_preview(self, position):

        cell = self.board_view.pixel_to_cell(position)

        if cell is None:
            self.preview = None
            return

        row, col = cell

        # A wall occupies two edges.
        if row >= 8 or col >= 8:
            self.preview = None
            return

        self.preview = (
            row,
            col,
            self.wall_direction
        )

    def get_preview(self):

        return self.preview

    def reset(self):

        self.wall_mode = False
        self.wall_direction = "H"
        self.preview = None