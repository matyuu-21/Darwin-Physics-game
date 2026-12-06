import pygame, settings

class StageSelectScene:
    def __init__(self, game):
        self.game = game

        self.font = pygame.font.Font(None, 48)
        self.small_font = pygame.font.Font(None, 32)
        self.heading_font = pygame.font.Font(None, 38)

        self.stage.rects = []
        self.selected_index = 0

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    self.game_change_scene("menu")

                elif event.key == pygame.K_LEFT:
                    self.selected_index = max(
                        0, self.selected_index - 1
                    )

                elif event.key == pygame.K_RIGHT:
                    self.selected_index = min(len(self.game.stage_manager.stages)
                    - 1, self.selected_index + 1)

                elif event.key == pygame.K_UP:
                    self.selected_index = max(
                        0, self.selected_index - 3
                    )

                elif event.key == pygame.K_DOWN:
                    self.selected_index = min(len(self.game.stage_manager.stages)
                    - 1, self.selected_index + 3)

                elif event.key in (
                    pygame.K_RETURN, pygame.K_SPACE
                ):
                    self.start_selected_stage()

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.handle_click(event.pos)

    def start_selected_stage(self):
        if self.game.stage_manager.is_unlocked(
            self.selected_index
        ):
            stage = self.game.stage_manager.stages[
                self.selected_index
            ]

            self.game.start_stage(stage["id"])

    def handle_click(self, pos):
        for index, rect in enumerate(self.stage_rects):
            if rect.collidepoint(pos):
                self.selected_index = index
                self.start_selected_stage()
                return

    def update(self, dt):
        pass

    def draw_stage_card(self, screen, index, stage, rect):
        unlocked = self.game.stage_manager.is_unlocked(index)
        completed = self.game.stage_manager.is_completed(index)

        if unlocked:
            color = (70, 120, 90)
        else:
            color = (65, 65, 70)

        pygame.draw.rect(screen, color, rect)

        border_color = (255, 220, 90) if index == self.selected_index else (255, 255, 255)
        border_width = 4 if index == self.selected_index else 2

        pygame.draw.rect(
            screen, border_color, rect, border_width
        )

        text = stage["name"]

        if not unlocked:
            text += " - LOCKED"
        elif completed:
            text += " - COMPLETE"

        best_rank = self.game.stage_manager.best_ranks.get(
            stage["id"]
        )

        if best_rank is not None:
            text += " - " + best_rank

        image = self.small_font.render(
            text, True, (255, 255, 255)
        )

        screen.blit(image, image.get_rect(center=rect.center))

    def draw(self, screen):
        screen.fill((25, 30, 45))

        title = self.font.render(
            "SELECT STAGE", True, (255, 255, 255)
        )

        screen.blit(
            title, title.get_rect(
                center=(settings.screen_width // 2, 85)
            )
        )

        self.stage_rects = []

        classroom_heading = self.heading_font.render(
            "CLASSROOMS", True, (180, 210, 255)
        )

        outside_heading = self.heading_font.render(
            "OUTSIDE", True, (180, 210, 255)
        )

        screen.blit(classroom_heading, (80, 160))
        screen.blit(outside_heading, (80, 465))

        card_width = 340
        card_height = 110
        gap = 45

        total_width = card_width * 3 + gap * 2
        start_x = (settings.screen_width - total_width) // 2

        for index, stage in enumerate(
            self.game.stage_manager.stages
        ):
            column = index % 3

            if stage.get("area") == "classrooms":
                row_y = 220
            else:
                row_y = 530

            rect = pygame.Rect(
                start_x + column * (card_width + gap),
                row_y, card_width, card_height)

            self.stage_rects.append(rect)

            self.draw_stage_card(
                screen, index, stage, rect
            )

        back_text = self.small_font.render(
            "ARROWS - NAVIGATE      ENTER - Select      ESC - Back",
            True, (200, 200, 200)
        )

        screen.blit(back_text,
            (30, settings.screen_height - 60)
        )