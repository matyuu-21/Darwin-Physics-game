import math, pygame, settings

class Coin:
    def __init__(self, col, row):
        coin_x = col * settings.tile + settings.tile / 2
        coin_y = row * settings.tile + settings.tile / 2

        self.pos = pygame.Vector2(coin_x, coin_y)

        self.width = 28
        self.height = 28

        self.rect = pygame.Rect(
            0, 0, self.width, self.height
        )

        self.rect.center = (
            round(self.pos.x),
            round(self.pos.y)
        )

        self.base_y = self.pos.y
        self.bob_timer = 0

        self.collected = False

    def update(self, dt):

        self.bob_timer += dt

        bob_offset = math.sin(self.bob_timer * 2.5) * 5

        self.pos.y = self.base_y + bob_offset
        self.rect.center = (
            round(self.pos.x),
            round(self.pos.y)
        )

    def is_near_camera(self, camera, screen, margin):

        camera_rect = pygame.Rect(
            camera.x - margin, 
            camera.y - margin,
            screen.get_width() + margin * 2,
            screen.get_width() + margin* 2
        )

        return camera_rect.collidedict(self.rect)

    def draw(self, screen, camera):
        pygame.draw.rect(
            screen,
            (255, 215, 0), camera.apply(self.rect)
        )

        pygame.draw.rect(
            screen, (180, 130, 0), camera.apply(self.rect), 2
        )

class Enemy:
    def __init__(self, col, row):
        self.width = settings.enemy_width
        self.height = settings.enemy_height

        spawn_x = col * settings.tile + settings.tile / 2
        spawn_y = (row + 1) * settings.tile - self.height

        self.pos = pygame.Vector2(
            spawn_x - self.width / 2,
            spawn_y
        )

        self.rect = pygame.Rect(
            round(self.pos.x),
            round(self.pos.y),
            self.width,
            self.height
        )

        self.facing = -1
        self.vel_y = 0
        self.state = "walking"
        self.squash_timer = 0

    def turn_around(self):
        self.facing *= -1

    def squash(self):
        if self.state != "walking":
            return

        self.state = "squashed"
        self.squash_timer = settings.enemy_squash_time

    def update(self, dt, tilemap, gravity_scale):
        if self.state == "gone":
            return

        if self.state == "squashed":
            self.squash_timer -= dt

            if self.squash_timer <= 0:
                self.state = "gone"

            return

        dt = min(dt, 1 / 30)

        gravity = settings.earth_gravity * gravity_scale
        self.vel_y += gravity * dt
        self.vel_y = min(self.vel_y, settings.max_fall)

        obstacle_x = (
            self.rect.right + 2
            if self.facing > 0
            else self.rect.left - 6
        )

        obstacle_rect = pygame.Rect(
            obstacle_x, self.rect.top + 8, 4, self.height - 16
        )

        hazard_ahead = any(
            obstacle_rect.colliderect(hazard)
            for hazard in tilemap.hazard_rects
        )

        if hazard_ahead:
            self.turn_around()

        foot_x = (
            self.rect.right + 2
            if self.facing > 0
            else self.rect.left -2
        )

        foot_rect = pygame.Rect(
            foot_x, self.rect.bottom + 1, 4, 2
        )

        has_ground = bool(
            tilemap.get_solid_tiles(foot_rect)
        )

        landing_probe = pygame.Rect(
            foot_x, self.rect.bottom + 1, 4, settings.tile * 3
        )

        has_landing = bool(
            tilemap.get_solid_tiles(landing_probe)
        )

        if not has_ground and not has_landing and not hazard_ahead:
            self.turn_around()

        self.pos.x += self.facing * settings.enemy_speed * dt
        self.rect.x = round(self.pos.x)

        for tile_rect in tilemap.get_solid_tiles(self.rect):
            if self.rect.colliderect(tile_rect):
                self.turn_around()

                if self.facing > 0:
                    self.rect.right = tile_rect.left
                else:
                    self.rect.left = tile_rect.right

                self.pos.x = float(self.rect.x)

        self.pos.y += self.vel_y * dt
        self.rect.y = round(self.pos.y)

        for tile_rect in tilemap.get_solid_tiles(self.rect):
            if self.rect.colliderect(tile_rect):
                if self.vel_y > 0:
                    self.rect.bottom = tile_rect.top

                elif self.vel_y < 0:
                    self.rect.top = tile_rect.bottom

                self.pos.y = float(self.rect.y)
                self.vel_y = 0

        if self.rect.top > tilemap.height_px:
            self.state = "gone"

    def draw(self, screen, camera):
        if self.state == "gone":
            return

        screen_rect = camera.apply(self.rect)

        if self.state == "squashed":
            screen_rect.height = 12
            screen_rect.bottom = camera.apply(self.rect).bottom

        pygame.draw.rect(
            screen, (200, 50, 50),
            screen_rect
        )

        if self.state == "walking":
            eye_x = (
                screen_rect.right - 12
                if self.facing > 0
                else screen_rect.left + 6
            )

            pygame.draw.rect(
                screen, (255, 255, 255),
                (eye_x, screen_rect.top + 10, 8, 8)
            )

            pygame.draw.rect(
                screen, (255, 255, 255),
                (eye_x, screen_rect.top + 24, 8, 8)
            )

class Projectile:
    def __init__(self, player):
        self.direction = player.facing

        self.width = settings.shot_width
        self.height = settings.shot_height

        if self.direction  > 0:
            start_x = player.rect.right
        else:
            start_x = player.rect.left - self.width

        start_y = player.rect.top + 30
        self.pos = pygame.Vector2(start_x, start_y)

        self.vel = pygame.Vector2(settings.shot_speed * self.direction, 0)

        self.rect = pygame.Rect(
            round(self.pos.x),
            round(self.pos.y),
            self.width, self.height
        )

        self.age = 0
        self.damage = settings.shot_damage
        self.alive = True

    def update(self, dt):
        self.pos.x += self.vel.x * dt
        self.pos.y += self.vel.y * dt

        self.rect.topleft = (
            round(self.pos.x),
            round(self.pos.y)
        )

        self.age += dt

    def draw(self, screen, camera):
        screen_rect = camera.apply(self.rect)

        pygame.draw.rect(
            screen, (255, 220, 40), screen_rect
        )

        pygame.draw.rect(
            screen, (160, 110, 0), screen_rect, 2
        )

class PowerUp:
    def __init__(self, x, y, powerup_type, rise_time):
        self.type = powerup_type

        self.width = 36
        self.height = 36

        self.pos = pygame.Vector2(x, y)
        self.rect = pygame.Rect(
            round(x),
            round(y),
            self.width,
            self.height
        )

        self.start_y = y
        self.target_y = y - settings.tile

        self.rise_time = rise_time
        self.rise_timer = 0
        self.bob_timer = 0

        self.active = False
        self.collected = False

    def update(self, dt):
        if self.collected:
            return

        if not self.active:
            self.rise_timer += dt

            progress = min(
                self.rise_timer / self.rise_time, 1
            )

            self.pos.y = (
                self.start_y - settings.tile * progress
            )

            if progress >= 1:
                self.active = True
                self.bob_timer = 0

        else:
            self.bob_timer += dt

            bob_offset = math.sin(
                self.bob_timer * 3
            ) * 4

            self.pos.y = self.target_y + bob_offset

        self.rect.topleft = (
            round(self.pos.x),
            round(self.pos.y)
        )

    def draw(self, screen, camera):
        if self.collected:
            return

        screen_rect = camera.apply(self.rect)
        center = screen_rect.center

        colors = {
            "H": (220, 70, 70),
            "S": (80, 170, 230),
            "J": (80, 210, 100),
            "D": (230, 210, 60),
            "R": (180, 100, 230)
        }

        color = colors.get(self.type, (255, 25, 255))

        pygame.draw.rect(screen, color, screen_rect)

        if self.type == "M":
            stem_rect = pygame.Rect(
                screen_rect.centerx - 7, 
                screen_rect.centery, 
                14, 14
            )

            pygame.draw.rect(
                screen, (245, 225, 180), stem_rect
            )

            cap_rect = pygame.Rect(
                screen_rect.left + 2,
                screen_rect.top + 2,
                screen_rect.width - 4,
                24
            )

            pygame.draw.ellipse(
                screen, (220, 55, 55), cap_rect
            )

            pygame.draw.circle(
                screen, (255, 255, 255),
                (center[0] - 7, screen_rect.top + 12), 4
            )

            pygame.draw.circle(
                screen, (255, 255, 255),
                (center[0] + 7, screen_rect.top + 9), 4
            )

        elif self.type == "H":
            points = [
                (center[0], center[1] + 13),
                (center[0] - 15, center[1] - 2),
                (center[0] - 14, center[1] - 11),
                (center[0] - 6, center[1] - 14),
                (center[0], center[1] - 7),
                (center[0] + 6, center[1] - 14),
                (center[0] + 14, center[1] - 11),
                (center[0] + 15, center[1] - 2)
            ]

            pygame.draw.polygon(
                screen, (255, 245, 245),
                points
            )

        elif self.type == "S":
            points = [
                (center[0], screen_rect.top + 5),
                (screen_rect.right - 6, screen_rect.top + 11),
                (screen_rect.right - 9, center[1] + 5),
                (center[0], screen_rect.bottom - 5),
                (screen_rect.left + 9, center[1] + 5),
                (screen_rect.left + 6, screen_rect.top + 11)
            ]

            pygame.draw.polygon(
                screen, (235, 250, 255), points
            )

        elif self.type == "J":
            points = [
                (center[0], screen_rect.top + 5),
                (screen_rect.right - 7, center[1] + 3),
                (center[0] + 7, center[1] + 3),
                (center[0] + 7, screen_rect.bottom - 5),
                (center[0] - 7, screen_rect.bottom - 5),
                (center[0] - 7, center[1] + 3),
                (screen_rect.left + 7, center[1] + 3)
            ]

            pygame.draw.polygon(
                screen, (245, 255, 245), points
            )

        elif self.type == "D":
            pygame.draw.circle(
                screen, (255, 245, 175), center, 15
            )

            font = pygame.font.Font(None, 23)
            image = font.render("2x", True, (100, 75, 15))

            screen.blit(
                image,
                (
                    center[0] - image.get_width() // 2,
                    center[1] - image.get_width() // 2
                )
            )

        elif self.type == "R":
            points = []

            for i in range(10):
                angle = -math.pi / 2 + i * math.pi / 5

                radius = 16 if i % 2 == 0 else 7

                x = center[0] + math.cos(angle) * radius
                y = center[1] + math.sin(angle) * radius

                points.append((round(x), round(y)))

            pygame.draw.polygon(
                screen, (255, 255, 255), points
            )

        pygame.draw.rect(
            screen, (40, 40, 40), screen_rect, 2
        )