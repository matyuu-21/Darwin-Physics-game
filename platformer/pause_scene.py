
from scene import Scene
import pygame


class PauseScene(Scene):
    def __init__(self, game):
        self.game = game

        self.font = pygame.font.Font(None, 80)
        self.option_font = pygame.font.Font(None, 44)
        self.small_font = pygame.font.Font(None, 28)

        self.options = [
            "Resume",
            "Restart Level",
            "Stage Select",
            "Quit"
        ]

        self.selected_index = 0
        self.confirm_stage_select = False
        self.option_rects = []

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    self.game.change_scene("gameplay")
                    self.confirm_stage_select = False

                elif event.key == pygame.K_UP:
                    self.selected_index = (
                        self.selected_index - 1
                    ) % len(self.options)
                    self.confirm_stage_select = False

                elif event.key == pygame.K_DOWN:
                    self.selected_index = (
                        self.selected_index + 1
                    ) % len(self.options)
                    self.confirm_stage_select = False

                elif event.key in (
                    pygame.K_RETURN,
                    pygame.K_SPACE
                ):
                    self.activate_option()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    for index, rect in enumerate(self.option_rects):
                        if rect.collidepoint(event.pos):
                            self.selected_index = index
                            self.activate_option()
                            break

    def activate_option(self):
        if self.selected_index == 0:
            self.game.change_scene("gameplay")

        elif self.selected_index == 1:
            self.game.restart_level()
            self.game.change_scene("gameplay")

        elif self.selected_index == 2:
            if not self.confirm_stage_select:
                self.confirm_stage_select = True
            else:
                self.game.change_scene("stage_select")
                self.confirm_stage_select = False

        elif self.selected_index == 3:
            pygame.event.post(
                pygame.event.Event(pygame.QUIT)
            )

    def update(self, dt):
        pass

    def draw(self, screen):
        self.game.gameplay_scene.draw(screen)

        overlay = pygame.Surface(
            screen.get_size(), pygame.SRCALPHA
        )
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))

        title = self.font.render(
            "PAUSED", True, (255, 255, 255)
        )
        screen.blit(
            title,
            title.get_rect(
                center=(screen.get_width() // 2, 250)
            )
        )

        self.option_rects = []

        for index, option in enumerate(self.options):
            display_text = option

            if index == 2 and self.confirm_stage_select:
                display_text = "Confirm Stage Select?"

            color = (
                (255, 220, 80)
                if index == self.selected_index
                else (220, 220, 220)
            )

            text = self.option_font.render(
                display_text, True, color
            )

            rect = text.get_rect(
                center=(
                    screen.get_width() // 2,
                    370 + index * 65
                )
            )

            self.option_rects.append(rect)
            screen.blit(text, rect)

        hint = self.small_font.render(
            "UP / DOWN - Select     ENTER - Confirm     ESC - Resume",
            True,
            (180, 180, 180)
        )

        screen.blit(
            hint,
            hint.get_rect(
                center=(screen.get_width() // 2, 700)
            )
        )

        if self.confirm_stage_select:
            warning = self.small_font.render(
                "Leaving now will lose this level's unfinished progress.",
                True,
                (255, 150, 100)
            )
            screen.blit(
                warning,
                warning.get_rect(
                    center=(screen.get_width() // 2, 750)
                )
            )
