import pygame, settings
from entities import PowerUp

class PowerUpManager:
    def __init__(self):
        self.powerups = []

    def spawn(self, block):
        powerup_type = block["type"]
        block_rect = block["rect"]

        x = block_rect.centerx - 18
        y = block_rect.top - 36

        powerup = PowerUp(
            x, y, powerup_type, settings.powerup_rise_time
        )

        self.powerups.append(powerup)

    def update(self, dt):
        for powerup in self.powerups:
            powerup.update(dt)

        self.powerups = [
            powerup for powerup in self.powerups
            if not powerup.collected
        ]

    def collect(self, player, tilemap, blocks=None):
        collected = []

        for powerup in self.powerups:
            if not powerup.active:
                continue
            
            if not player.rect.colliderect(powerup.rect):
                continue
            
            if powerup.type == "M":
                if not player.can_grow(tilemap, blocks):
                    continue
            
            powerup.collected = True
            collected.append(powerup.type)
        
        return collected

    def draw(self, screen, camera):
        for powerup in self.powerups:
            powerup.draw(screen, camera)

    def clear(self):
        self.powerups.clear()