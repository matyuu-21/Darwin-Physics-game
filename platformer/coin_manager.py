import math, random, pygame
from entities import Coin

class CoinManager:
    def __init__(self, tilemap):
        self.coins = []
        self.effects = []
        self.effect_font = pygame.font.Font(None, 26)

        for spawn in tilemap.spawns:
            tile_type, col, row = spawn

            if tile_type == "C":
                self.coins.append(Coin(col, row))

    def update(self, dt):
        for coin in self.coins:
            if not coin.collected:
                coin.update(dt)

        for effect in self.effects[:]:
            effect["timer"] += dt

            effect["pos"].y += effect["vel"].y * dt
            effect["pos"].x += effect["vel"].x * dt

            effect["vel"].y += 350 * dt

            if effect["timer"] >= effect["duration"]:
                self.effects.remove(effect)

    def create_collection_effect(self, coin):
        center = pygame.Vector2(coin.rect.center)

        self.effects.append({
            "type": "text",
            "pos": center.copy(),
            "vel": pygame.Vector2(0, -65),
            "timer": 0,
            "duration": 0.65
        })

        for _ in range(7):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(65, 145)

            velocity = pygame.Vector2(
                math.cos(angle) * speed,
                math.sin(angle) * speed
            )

            self.effects.append({
                "type": "particle",
                "pos": center.copy(),
                "vel": velocity,
                "timer": 0,
                "duration": random.uniform(0.25, 0.45)
            })

    def collect(self, player):
        collected = 0

        for coin in self.coins:
            if (
                not coin.collected
                and player.rect.colliderect(coin.rect)
            ):
                coin.collected = True
                collected += 1

                self.create_collection_effect(coin)
        return collected

    def draw(self, screen, camera):
        for coin in self.coins:
            if not coin.collected:
                coin.draw(screen, camera)

        for effect in self.effects:
            progress = effect["timer"] / effect["duration"]
            alpha = int(255 * (1 - progress))

            screen_pos = camera.world_to_screen(effect["pos"])

            if effect["type"] == "particle":
                radius = max(1, int(4 * (1 - progress)))

                particle_surface = pygame.Surface(
                    (radius * 2 + 2, radius * 2 + 2),
                    pygame.SRCALPHA
                )

                pygame.draw.circle(
                    particle_surface,
                    (255, 215, 60, alpha),
                    (radius + 1, radius + 1),
                    radius
                )

                screen.blit(
                    particle_surface,
                    (
                        round(screen_pos.x - radius - 1),
                        round(screen_pos.y - radius - 1)
                    )
                )

            elif effect["type"] == "text":
                image = self.effect_font.render(
                    "+1", True, (255, 235, 120)
                )

                image.set_alpha(alpha)

                screen.blit(
                    image,
                    (
                        round(screen_pos.x - image.get_width() / 2),
                        round(screen_pos.y - image.get_height() / 2)
                    )
                )