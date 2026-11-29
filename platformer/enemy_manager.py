import pygame, settings
from entities import Enemy

class EnemyManager:
    def __init__(self, tilemap):
        self.enemies = []

        for spawn in tilemap.spawns:
            tile_type, col, row = spawn

            if tile_type == "E":
                self.enemies.append(Enemy(col ,row))

    def update(self, dt, tilemap, player):
        active_rect = pygame.Rect(
            player.rect.centerx - settings.screen_width // 2
            - settings.enemy_active_margin,
            player.rect.centery - settings.screen_height //2
            - settings.enemy_active_margin,
            settings.screen_width + settings.enemy_active_margin * 2,
            settings.screen_height + settings.enemy_active_margin * 2
        )

        for enemy in self.enemies:
            if enemy.state == "gone":
                continue

            if active_rect.colliderect(enemy.rect):
                enemy.update(dt, tilemap, player.gravity_scale)

        self.enemies = [
            enemy for enemy in self.enemies
            if enemy.state != "gone"
        ]

    def draw(self, screen, camera):
        for enemy in self.enemies:
            enemy.draw(screen, camera)

    def clear(self):
        self.enemies.clear()