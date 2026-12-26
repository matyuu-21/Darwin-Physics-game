import pygame, settings

class BlockManager:
    def __init__(self, tilemap):
        self.blocks = []

        for tile_type, col, row in tilemap.spawns:
            if tile_type not in "?HSJDRM":
                continue

            rect = pygame.Rect(
                col * settings.tile,
                row * settings.tile,
                settings.tile,
                settings.tile
            )

            self.blocks.append({
                "type": tile_type,
                "rect": rect,
                "used": False,
                "bump_timer": 0,
                "bump_offset": 0
            })

    def update(self, dt):
        for block in self.blocks:
            if block["bump_timer"] <= 0:
                continue

            block["bump_timer"] -= dt

            progress = max(
                0, block["bump_timer"] / settings.block_bump_time
            )

            block["bump_offset"] = (
                settings.block_bump_height * progress
            )

            if block["bump_timer"] <= 0:
                block["bump_offset"] = 0

    def hit_block(self, player, session, powerup_manager):
        block = player.hit_block

        if block is None or block["used"]:
            return

        block["used"] = True
        block["bump_timer"] = settings.block_bump_time

        if block["type"] == "?":
            session.add_coin()
        else:
            powerup_manager.spawn(block)

    def draw(self, screen, camera):
        for block in self.blocks:
            rect = block["rect"].copy()
            rect.y -= int(block["bump_offset"])

            screen_rect = camera.apply(rect)

            if block["used"]:
                color = (100, 100, 100)
            elif block["type"] == "?":
                color = (230, 190, 40)
            elif block["type"] == "H":
                color = (220, 70, 70)
            elif block["type"] == "S":
                color = (80, 170, 230)
            elif block["type"] == "J":
                color = (80, 210, 100)
            elif block["type"] == "D":
                color = (230, 210, 60)
            elif block["type"] == "M":
                color = (190, 90, 70)
            else:
                color = (180, 100, 230)

            pygame.draw.rect(screen, color, screen_rect)
            pygame.draw.rect(
                screen, (40, 40, 40), screen_rect, 3
            )