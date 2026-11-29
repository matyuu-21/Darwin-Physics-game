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

        self.facing = 1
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

        foot_x = (
            self.rect.right + 2
            if self.facing > 0
            else self.rect.left - 2
        )

        foot_rect = pygame.Rect(
            foot_x,
            self.rect.bottom + 1,
            2, 2
        )

        has_ground = bool(
            tilemap.get_solid_tiles(foot_rect)
        )

        if not has_ground:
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

        if self.direction > 0:
            start_x = player.rect.right
        else:
            start_x = player.rect.left - self.width

        start_y = player.rect.top + 30

        self.pos = pygame.Vector2(start_x, start_y)

        self.rect = pygame.Rect(
            round(self.pos.x),
            round(self.pos.y),
            self.width,
            self.height
        )

        self.age = 0
        self.damage = 1
        self.alive = True

    def update(self, dt):
        self.pos.x += (
            settings.shot_speed * self.direction * dt
        )

        self.rect.x = round(self.pos.x)
        self.age += dt

    def draw(self, screen, camera):
        screen_rect = camera.apply(self.rect)

        pygame.draw.rect(
            screen, (255, 220, 40), screen_rect
        )

        pygame.draw.rect(
            screen, (160, 110, 0), screen_rect, 2
        )
