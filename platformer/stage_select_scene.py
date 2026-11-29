import pygame, settings

class StageSelectScene:
    def __init__(self, game):
        self.game = game

        self.font = pygame.font.Font(None, 48)
        self.small_font = pygame.font.Font(None, 32)

        self.stage_rects = []

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.game.change_scene("menu")

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.handle_click(event.pos)

    def handle_click(self, pos):
        for index, rect in enumerate(self.stage_rects):
            if rect.collidepoint(pos):
                if self.game.stage_manager.is_unlocked(index):
                    stage = self.game.stage_manager.stages[index]
                    self.game.start_stage(stage["id"])
                    return

    def update(self, dt):
        pass

    def draw(self, screen):
        screen.fill((25, 30, 45))

        title = self.font.render(
            "SELECT CLASSROOM", True, (255, 255, 255)
        )

        screen.blit(
            title, (settings.screen_width // 2 - title.get_width() // 2, 100)
        )

        self.stage_rects = []

        for index, stage in enumerate(self.game.stage_manager.stages):
            rect = pygame.Rect(
                settings.screen_width // 2 - 250,
                220 + index * 140, 
                500, 100
            )

            self.stage_rects.append(rect)

            unlocked = self.game.stage_manager.is_unlocked(index)
            completed = self.game.stage_manager.is_completed(index)

            color = (70, 120, 90) if unlocked else (70, 70, 70)

            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, (255, 255, 255), rect, 3)

            text = stage["name"]

            if not unlocked:
                text += " - LOCKED"
            elif completed:
                text += "- COMPLETE"

            best_rank = self.game.stage_manager.best_ranks.get(
                stage["id"]
            )

            if best_rank is not None:
                text += f" - BEST: {best_rank}"

            image = self.small_font.render(
                text, True, (255, 255, 25)
            )

            screen.blit(
                image,
                (
                    rect.centerx - image.get_width() // 2,
                    rect.centery - image.get_height() // 2
                )
            )

        back_text = self.small_font.render(
            "ESC - Back", True, (200, 200, 200)
        )

        screen.blit(
            back_text, (30, settings.screen_height - 60)
        )


