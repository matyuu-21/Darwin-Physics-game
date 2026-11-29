import pygame, settings

class GameUI:
    def __init__(self):
        self.font = pygame.font.Font(None, 32)
        self.large_font = pygame.font.Font(None, 64)

    def draw(self, screen, player, score, coins, session):
        planet_text = self.font.render(
            f"Planet: {player.planet_name}",
            True,
            (255, 255, 255)
        )
        screen.blit(planet_text, (20, 20))

        lives_text = self.font.render(
            f"Lives: {player.lives}",
            True, 
            (255, 100, 100)
        )
        screen.blit(lives_text, (20, 55))

        score_text = self.font.render(
            f"Score: {score}",
            True, (255, 255, 255)
        )
        screen.blit(score_text, (screen.get_width() - 180, 20))

        coin_text = self.font.render(
            f"Coins: {coins}",
            True, (255, 215, 0)
        )
        screen.blit(coin_text, (screen.get_width() - 180, 55))

        coin_text = self.font.render(
            f"Coins: {coins}",
            True, (255, 215, 0)
        )
        screen.blit(coin_text, (screen.get_width() -  180, 55))

        effect_y = 100

        if player.shield_active:
            text = self.font.render(
                "Shield: READY",
                True, (80, 170, 230)
            ) 

            screen.blit(text, (20, effect_y))
            effect_y += 35

        if player.super_jump_timer > 0:
            text = self.font.render(
                f"Super Jump: {player.super_jump_timer:.1f}s",
                True, (80, 210, 100)
            )
            screen.blit(text, (20, effect_y))
            effect_y += 35

        if session.double_score_timer > 0:
            text = self.font.render(
                f"Double Score: {session.double_score_timer:.1f}s",
                True, (230, 210, 60)
            )
            screen.blit(text, (20, effect_y))
            effect_y += 35

        if player.rainbow_timer > 0:
            text = self.font.render(
                f"Rainbow Star: {player.rainbow_Timer:.1f}s",
                True, (180, 100, 230)
            )
            screen.blit(text, (20, effect_y))

    def draw_game_over(self, screen):
        title = self.large_font.render(
            "Game Over",
            True, (255, 80, 80)
        )
        restart = self.font.render(
            "Press R to restart",
            True, (255, 255, 255)
        )

        screen.blit(
            title,
            title.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2 - 30))
        )
        screen.blit(
            restart,
            restart.get_rect(center=(screen.get_width() // 2, screen.get_height() // 2 + 30))
        )