
import pygame


class MainMenu:

    # Purple / Pink premium palette
    BG_TOP = (19, 13, 48)
    BG_BOTTOM = (35, 18, 76)

    PURPLE = (119, 45, 190)
    PURPLE_LIGHT = (169, 86, 235)
    PINK = (232, 65, 170)
    PINK_LIGHT = (246, 125, 207)

    WHITE = (255, 255, 255)
    TEXT_MUTED = (194, 177, 211)

    def __init__(self, screen):
        self.screen = screen
        self.width, self.height = screen.get_size()

        # Built-in system fonts only
        self.title_font = pygame.font.SysFont(
            "segoeui", 64, bold=True
        )
        self.subtitle_font = pygame.font.SysFont(
            "segoeui", 20
        )
        self.heading_font = pygame.font.SysFont(
            "segoeui", 25, bold=True
        )
        self.button_font = pygame.font.SysFont(
            "segoeui", 22, bold=True
        )
        self.stat_font = pygame.font.SysFont(
            "segoeui", 25, bold=True
        )
        self.small_font = pygame.font.SysFont(
            "segoeui", 15
        )
        self.quit_font = pygame.font.SysFont(
            "segoeui", 18, bold=True
        )

        # Font that contains the symbols
        self.symbol_font = pygame.font.SysFont(
            "segoeuisymbol", 25
        )

        self.modes = [
            "Human vs Human",
            "Human vs Computer"
        ]

        self.levels = ["Easy", "Medium", "Hard"]

        self.selected_mode = 0
        self.selected_level = 0

        self.clock = pygame.time.Clock()

    # -------------------------------------------------
    # Text
    # -------------------------------------------------

    def draw_text(
        self, text, x, y, font,
        color=WHITE, shadow=False
    ):
        if shadow:
            shadow_surface = font.render(
                text, True, (35, 15, 55)
            )
            shadow_rect = shadow_surface.get_rect(
                center=(x + 2, y + 3)
            )
            self.screen.blit(shadow_surface, shadow_rect)

        surface = font.render(text, True, color)
        rect = surface.get_rect(center=(x, y))
        self.screen.blit(surface, rect)

    # -------------------------------------------------
    # Background
    # -------------------------------------------------

    def draw_background(self):
        for y in range(self.height):
            ratio = y / max(self.height, 1)

            color = tuple(
                int(
                    self.BG_TOP[i] * (1 - ratio)
                    + self.BG_BOTTOM[i] * ratio
                )
                for i in range(3)
            )

            pygame.draw.line(
                self.screen,
                color,
                (0, y),
                (self.width, y)
            )

        # Soft glowing circles
        glow = pygame.Surface(
            (self.width, self.height),
            pygame.SRCALPHA
        )

        pygame.draw.circle(
            glow,
            (135, 35, 205, 35),
            (
                int(self.width * 0.25),
                int(self.height * 0.40)
            ),
            int(self.height * 0.35)
        )

        pygame.draw.circle(
            glow,
            (190, 35, 170, 28),
            (
                int(self.width * 0.78),
                int(self.height * 0.25)
            ),
            int(self.height * 0.32)
        )

        pygame.draw.circle(
            glow,
            (65, 45, 180, 30),
            (
                int(self.width * 0.55),
                int(self.height * 0.85)
            ),
            int(self.height * 0.35)
        )

        self.screen.blit(glow, (0, 0))

    # -------------------------------------------------
    # Gradient rounded rectangle
    # -------------------------------------------------

    def draw_gradient_rect(
        self, rect, color1, color2, radius=16
    ):
        gradient = pygame.Surface(
            (rect.width, rect.height),
            pygame.SRCALPHA
        )

        for x in range(rect.width):
            ratio = x / max(rect.width - 1, 1)

            color = tuple(
                int(
                    color1[i] * (1 - ratio)
                    + color2[i] * ratio
                )
                for i in range(3)
            )

            pygame.draw.line(
                gradient,
                color,
                (x, 0),
                (x, rect.height)
            )

        mask = pygame.Surface(
            (rect.width, rect.height),
            pygame.SRCALPHA
        )

        pygame.draw.rect(
            mask,
            (255, 255, 255, 255),
            (0, 0, rect.width, rect.height),
            border_radius=radius
        )

        gradient.blit(
            mask,
            (0, 0),
            special_flags=pygame.BLEND_RGBA_MULT
        )

        self.screen.blit(gradient, rect.topleft)

    # -------------------------------------------------
    # Glass cards
    # -------------------------------------------------

    def draw_glass_card(self, rect, hovered=False):
        card = pygame.Surface(
            (rect.width, rect.height),
            pygame.SRCALPHA
        )

        background_color = (
            (155, 95, 190, 65)
            if hovered
            else (255, 255, 255, 25)
        )

        pygame.draw.rect(
            card,
            background_color,
            (0, 0, rect.width, rect.height),
            border_radius=18
        )

        pygame.draw.rect(
            card,
            (210, 160, 235, 90),
            (0, 0, rect.width, rect.height),
            width=2,
            border_radius=18
        )

        self.screen.blit(card, rect.topleft)

    # -------------------------------------------------
    # Stat cards
    # -------------------------------------------------

    def draw_stat_card(
        self, rect, number, label, symbol
    ):
        self.draw_glass_card(rect)

        self.draw_text(
            symbol,
            rect.centerx,
            rect.y + 28,
            self.symbol_font,
            self.PINK_LIGHT
        )

        self.draw_text(
            number,
            rect.centerx,
            rect.y + 64,
            self.stat_font,
            self.WHITE
        )

        self.draw_text(
            label,
            rect.centerx,
            rect.y + 96,
            self.small_font,
            self.TEXT_MUTED
        )

    # -------------------------------------------------
    # Selection buttons
    # -------------------------------------------------

    def draw_option_button(
        self, text, rect, selected=False
    ):
        mouse_pos = pygame.mouse.get_pos()
        hovered = rect.collidepoint(mouse_pos)

        if selected:
            self.draw_gradient_rect(
                rect,
                self.PURPLE_LIGHT,
                self.PINK,
                radius=14
            )

            pygame.draw.rect(
                self.screen,
                (225, 165, 245),
                rect,
                width=2,
                border_radius=14
            )

        else:
            self.draw_glass_card(rect, hovered)

        text_color = (
            self.WHITE
            if selected or hovered
            else self.TEXT_MUTED
        )

        self.draw_text(
            text,
            rect.centerx,
            rect.centery,
            self.button_font,
            text_color
        )

    # -------------------------------------------------
    # Main play button
    # -------------------------------------------------

    def draw_play_button(self, rect):
        shadow_rect = rect.move(0, 5)

        pygame.draw.rect(
            self.screen,
            (65, 25, 105),
            shadow_rect,
            border_radius=16
        )

        self.draw_gradient_rect(
            rect,
            self.PURPLE_LIGHT,
            self.PINK,
            radius=16
        )

        self.draw_text(
            "PLAY",
            rect.centerx,
            rect.centery,
            self.button_font,
            self.WHITE
        )

    # -------------------------------------------------
    # Main Menu
    # -------------------------------------------------

    def run(self):

        center_x = self.width // 2

        content_height = 620
        top = max(0, (self.height - content_height) // 2)

        title_y = top + 45
        subtitle_y = top + 95

        # Stat cards
        stats_y = top + 135

        card_width = min(190, (self.width - 100) // 3)
        card_height = 120
        card_gap = 15

        total_width = card_width * 3 + card_gap * 2
        first_x = center_x - total_width // 2

        stat_rects = [
            pygame.Rect(
                first_x + i * (card_width + card_gap),
                stats_y,
                card_width,
                card_height
            )
            for i in range(3)
        ]

        # Game mode
        mode_title_y = top + 288
        mode_y = top + 312

        mode_width = min(270, (self.width - 90) // 2)
        mode_height = 55
        mode_gap = 15

        mode_total = mode_width * 2 + mode_gap

        mode_rects = [
            pygame.Rect(
                center_x - mode_total // 2
                + i * (mode_width + mode_gap),
                mode_y,
                mode_width,
                mode_height
            )
            for i in range(2)
        ]

        # Difficulty
        level_title_y = top + 388
        level_y = top + 405

        level_width = 125
        level_height = 45
        level_gap = 15

        level_total = level_width * 3 + level_gap * 2
        level_start_x = center_x - level_total // 2

        level_rects = [
            pygame.Rect(
                level_start_x
                + i * (level_width + level_gap),
                level_y,
                level_width,
                level_height
            )
            for i in range(3)
        ]

        # Play button
        play_rect = pygame.Rect(
            center_x - 190,
            top + 480,
            380,
            60
        )

        # Quit button
        quit_rect = pygame.Rect(0, 0, 170, 40)

        quit_rect.center = (
            center_x,
            max(self.height - 40, play_rect.bottom + 40)
        )

        while True:

            self.draw_background()

            # Title
            self.draw_text(
                "QUORIDOR",
                center_x,
                title_y,
                self.title_font,
                self.PINK_LIGHT,
                shadow=True
            )

            self.draw_text(
                "A STRATEGY BOARD GAME",
                center_x,
                subtitle_y,
                self.subtitle_font,
                self.TEXT_MUTED
            )

            # Game information cards
            self.draw_stat_card(
                stat_rects[0], "9 x 9", "Board Size", "▦"
            )

            self.draw_stat_card(
                stat_rects[1], "10", "Walls Each", "▤"
            )

            self.draw_stat_card(
                stat_rects[2], "2", "Players", "♟"
            )

            # Game mode
            self.draw_text(
                "CHOOSE GAME MODE",
                center_x,
                mode_title_y,
                self.heading_font,
                self.WHITE
            )

            for i, mode in enumerate(self.modes):
                self.draw_option_button(
                    mode,
                    mode_rects[i],
                    i == self.selected_mode
                )

            # Difficulty
            if self.selected_mode == 1:

                self.draw_text(
                    "AI DIFFICULTY",
                    center_x,
                    level_title_y,
                    self.small_font,
                    self.TEXT_MUTED
                )

                for i, level in enumerate(self.levels):
                    self.draw_option_button(
                        level,
                        level_rects[i],
                        i == self.selected_level
                    )

            # Play button
            self.draw_play_button(play_rect)

            # Quit button
            self.draw_glass_card(quit_rect)

            self.draw_text(
                "ESC  |  QUIT",
                quit_rect.centerx,
                quit_rect.centery,
                self.quit_font,
                self.WHITE
            )

            pygame.display.flip()

            # Events
            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    return None

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return None

                if event.type == pygame.MOUSEBUTTONDOWN:

                    if event.button != 1:
                        continue

                    # ---------------------------------
                    # QUIT BUTTON
                    # Already implemented
                    # ---------------------------------

                    if quit_rect.collidepoint(event.pos):
                        return None

                    # ---------------------------------
                    # GAME MODE SELECTION
                    # UI selection is implemented.
                    # TODO: Connect selected mode to
                    # the corresponding game logic.
                    # ---------------------------------

                    for i, rect in enumerate(mode_rects):
                        if rect.collidepoint(event.pos):
                            self.selected_mode = i

                            # TODO:
                            # Connect Human vs Human mode
                            # to the two-human game setup.
                            #
                            # TODO:
                            # Connect Human vs Computer mode
                            # to the AI game setup.

                    # ---------------------------------
                    # AI DIFFICULTY SELECTION
                    # UI selection is implemented.
                    # TODO: Connect each level to its
                    # corresponding AI strategy.
                    # ---------------------------------

                    if self.selected_mode == 1:
                        for i, rect in enumerate(level_rects):
                            if rect.collidepoint(event.pos):
                                self.selected_level = i

                                # TODO:
                                # Easy   -> Easy AI strategy
                                # Medium -> Medium AI strategy
                                # Hard   -> Hard AI strategy

                    # ---------------------------------
                    # PLAY BUTTON
                    # Selection data is returned.
                    # TODO: Connect to Game Controller
                    # and initialize the selected game.
                    # ---------------------------------

                    if play_rect.collidepoint(event.pos):
                        return {
                            "mode": self.modes[
                                self.selected_mode
                            ],
                            "difficulty": self.levels[
                                self.selected_level
                            ]
                        }

            self.clock.tick(60)
