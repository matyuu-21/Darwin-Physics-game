from scene import Scene
import pygame

class MenuScene(Scene):
    def __init__(self, game):
        self.game = game

        self.title_font = pygame.font.Font(None, 100)
        self.button_font = pygame.font.Font(None, 42)

        center_x = game.screen.get_width() // 2
        center_y = game.screen.get_height() // 2

        self.start_button = pygame.Rect(
            0, 0, 300, 70
        )
        self.start_button.center = (center_x, center_y + 40)

        self.continue_button = pygame.Rect(
            0, 0, 300, 70
        )
        self.continue_button.center = (center_x, center_y + 130)

        self.stage_select_button = pygame.Rect(
            0, 0, 300, 70
        )

        self.stage_select_button.center = (center_x, center_y + 220)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.start_game()

                elif event.key == pygame.K_c:
                    self.continue_game()

                elif event.key == pygame.K_s:
                    self.game.change_scene("stage_select")

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    if self.start_button.collidepoint(event.pos):
                        self.start_game()

                    elif self.continue_button.collidepoint(event.pos):
                        self.continue_game()

                    elif self.stage_select_button.collidepoint(event.pos):
                        self.game.change_scene("stage_select")

    def start_game(self):
        self.game.change_scene("stage_select")

    def continue_game(self):
        stages = self.game.stage_manager.stages

        for index in range(len(stages) -1, -1, -1):
            if (
                self.game.stage_manager.is_unlocked(index)
                and not self.game.stage_manager.is_completed(index)
            ):
                self.game.start_stage(stages[index]["id"])
                return

        if stages:
            self.game.start_stage(stages[-1]["id"])

    def update(self, dt):
        pass

    def draw(self, screen):
        title = self.title_font.render(
            "DARWIN'S JOURNEY", True, (255, 255, 255)
        )

        title_rect = title.get_rect(
            center=(
                screen.get_width() // 2,
                screen.get_height() // 2 - 150
            )
        )
        screen.blit(title, title_rect)

        buttons = [
            (self.start_button, "START GAME", (40, 120, 70)),
            (self.continue_button, "CONTINUE", (50, 100, 160)),
            (self.stage_select_button, "STAGE SELECT", (50, 80, 140))
        ]

        for rect, label, color in buttons:
            pygame.draw.rect(
                screen, color, rect, border_radius=12
            )
            pygame.draw.rect(
                screen, (255, 255, 255), rect,
                width=3, border_radius=12
            )

            text = self.button_font.render(
                label, True, (255, 255, 255)
            )

            screen.blit(
                text, text.get_rect(center=rect.center)
            )