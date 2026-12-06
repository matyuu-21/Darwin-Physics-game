
from scene import Scene
import pygame, settings


class LevelCompleteScene(Scene):
    def __init__(self, game):
        self.game = game
        self.rank = None
        self.is_new_rank = False
        self.is_outside_complete = False

    def calculate_rank(self):
        game = self.game
        stage = game.stage_manager.get_current_stage()
        self.is_outside_complete = stage["id"] == "outside_3"

        par_time = stage["par_time"]
        total_coins = len(game.coin_manager.coins)

        time_ratio = game.session.elapsed_time / par_time

        if total_coins > 0:
            coin_ratio = game.session.coins / total_coins
        else:
            coin_ratio = 1

        if (
            time_ratio <= 1 and coin_ratio >= settings.rank_s_coin_ratio
            and coin_ratio >= settings.rank_s_coin_ratio
        ):
            self.rank = "S"

        elif (
            time_ratio <= settings.rank_a_time_ratio
            and coin_ratio >= settings.rank_a_coin_ratio
        ):
            self.rank = "A"

        elif (
            time_ratio <= settings.rank_b_time_ratio
            and coin_ratio >= settings.rank_b_coin_ratio
        ):
            self.rank = "B"

        else:
            self.rank = "C"

        self.is_new_best = game.stage_manager.update_best_rank(
            stage["id"], self.rank
        )

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_n):
                    if self.is_outside_complete:
                        self.game.change_scene("stage_select")
                        return

                    next_stage_id = self.game.stage_manager.next_stage_id()

                    if (
                        next_stage_id is not None
                        and self.game.stage_manager.is_unlocked(next_stage_id)
                    ):
                        self.game.start_stage(next_stage_id)
                    else:
                        self.game.change_scene("stage_select")

                elif event.key == pygame.K_r:
                    self.game.restart_level()
                    self.game.change_scene("gameplay")

                elif event.key == pygame.K_m:
                    self.game.change_scene("stage_select")

    def update(self, dt):
        pass

    def draw(self, screen):
        game = self.game

        screen.fill((25, 45, 65))

        title_font = pygame.font.Font(None, 80)
        info_font = pygame.font.Font(None, 42)
        small_font = pygame.font.Font(None, 30)

        title = title_font.render("LEVEL COMPLETE!", True, (80, 255, 140))
        score = info_font.render(
            f"Final Score: {game.session.score}",
            True,
            (255, 255, 255)
        )
        coins = info_font.render(
            f"Coins Collected: {game.session.coins}",
            True,
            (255, 220, 50)
        )

        minutes = int(game.session.elapsed_time // 60)
        seconds = int(game.session.elapsed_time % 60)

        time_text = info_font.render(
            f"Completion Time: {minutes:02}:{seconds:02}",
            True,
            (255, 255, 255)
        )

        rank_font = pygame.font.Font(None, 64)
        rank_color = {
            "S": (255, 220, 50),
            "A": (100, 255, 140),
            "B": (100, 190, 255),
            "C": (200, 200, 200)
        }

        rank_text = rank_font.render(
            f"RANK: {self.rank}",
            True, rank_color.get(self.rank, (255, 255, 255))
        )

        new_best_text = small_font.render(
            "NEW BEST!",
            True, (255, 220, 50)
        )

        next_stage = self.game.stage_manager.next_stage_id()

        if next_stage is not None:
            next_text = "Enter / N - Next Stage"
        elif next_stage is not None:
            next_text = "Enter / N - Next Stage"
        else:
            next_text = "Enter - Classrooms Complete!"

        next_option = small_font.render(
            next_text, True, (255, 220, 50)
        )

        if self.is_outside_complete:
            next_option = small_font.render(
                next_text, True, (120, 210, 255)
            )

        restart = small_font.render("R - Play Again", True, (200, 200, 200))
        menu = small_font.render("M - Main Menu", True, (200, 200, 200))

        center_x = screen.get_width() // 2

        screen.blit(title, title.get_rect(center=(center_x, 200)))
        screen.blit(score, score.get_rect(center=(center_x, 330)))
        screen.blit(coins, coins.get_rect(center=(center_x, 390)))
        screen.blit(time_text, time_text.get_rect(center=(center_x, 450)))
        screen.blit(next_option, next_option.get_rect(center=(center_x, 600))) #530
        screen.blit(restart, restart.get_rect(center=(center_x, 650))) #580
        screen.blit(menu, menu.get_rect(center=(center_x, 700))) #630
        screen.blit(rank_text, rank_text.get_rect(center=(center_x, 510)))

        if self.is_new_best:
            screen.blit(
                new_best_text,
                new_best_text.get_rect(center=(center_x, 550))
            )
