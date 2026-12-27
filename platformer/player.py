import math, pygame, settings
from pathlib import Path

class Player:
    def __init__(self, spawn_point):
        self.pos = pygame.Vector2(spawn_point)
        self.vel = pygame.Vector2(0, 0)

        self.rect = pygame.Rect(
            round(self.pos.x),
            round(self.pos.y),
            settings.player_width,
            settings.player_height
        )

        self.sprite_folder = Path(__file__).resolve().parent / "assets" 

        self.sprites = {
            "idle": None,
            "crouch": None,
            "jump": None,
            "walk": []
        }

        self.load_sprites()

        self.crouching = False
        self.walk_frame = 0
        self.walk_animation_timer = 0
        self.walk_frame_time = 0.12
        self.walk_animation_speed = 1

        self.facing = 1 #right is 1 -1 is left

        self.gravity_scale = settings.PLANETS["EARTH"]
        self.planet_name = "EARTH"

        self.coyote_timer = 0
        self.jump_buffer_timer = 0

        self.jump_cut_used = False

        self.lives = settings.starting_lives
        self.invincible_timer = 0
        self.shield_active = False
        self.super_jump_timer = 0
        self.rainbow_timer = 0
        self.fell_out = False
        self.wind_speed_limit = None

        self.on_ground = False
        self.prev_bottom = self.rect.bottom
        self.hit_ceiling = False
        self.hit_block = None
        
        self.grown = False

    def set_planet(self, name):
        name = name.upper()

        if name in settings.PLANETS:
            self.planet_name = name
            self.gravity_scale = settings.PLANETS[name]
    
    def can_grow(self, tilemap, blocks=None):
        if self.grown:
            return True
        
        test_rect = self.rect.copy()
        test_rect.height = settings.grown_player_height
        test_rect.bottom = self.rect.bottom
        
        for tile_rect in tilemap.get_solid_tiles(test_rect):
            if test_rect.colliderect(tile_rect):
                return False
        
        if blocks is not None:
            for block in blocks:
                if test_rect.colliderect(block["rect"]):
                    return False
        
        return True
    
    def set_grown(self, grown):
        if self.grown == grown:
            return
        
        bottom = self.rect.bottom
        self.grown = grown
        
        if grown:
            self.rect.height = settings.grown_player_height
        else:
            self.rect.height = settings.player_height
            
        self.rect.bottom = bottom
        self.pos.y = float(self.rect.y)
        self.prev_bottom = bottom
    
    def respawn(self, spawn_point):
        self.pos.update(spawn_point)
        self.vel.update(0,0)

        self.grown = False
        self.rect.height = settings.player_height
        
        self.rect.topleft = (
            round(self.pos.x),
            round(self.pos.y)
        )

        self.on_ground = False
        self.hit_ceiling = False
        self.coyote_timer = 0
        self.jump_buffer_timer = 0
        self.jump_cut_used = False

    def take_hit(self, source_x):
        if self.rainbow_timer > 0:
            return False
        
        if self.invincible_timer > 0 or self.lives <= 0:
            return False
        
        if self.shield_active:
            self.shield_active = False
            return False
        
        self.invincible_timer = settings.invincible_time
        
        direction = 1 if self.pos.x >= source_x else -1
        self.vel.x = direction * settings.hit_knockback_x
        self.vel.y = settings.hit_knockback_y
        
        self.on_ground = False
        if self.grown:
            self.set_grown(False)
            return True

        self.lives -= 1
        return True
    
    def handle_event(self, event):
        jump_keys = (
            pygame.K_SPACE,
            pygame.K_UP,
            pygame.K_w
        )

        if event.type == pygame.KEYDOWN:
            if event.key in jump_keys:
                self.jump_buffer_timer = settings.jump_buffer

            elif event.key == pygame.K_1:
                self.set_planet("EARTH")
            elif event.key == pygame.K_2:
                self.set_planet("MOON")
            elif event.key == pygame.K_3:
                self.set_planet("JUPITER")

        elif event.type == pygame.KEYUP:
            if event.key in jump_keys:

                if self.vel.y < 0 and not self.jump_cut_used:
                    self.vel.y *= settings.jump_cut
                    self.jump_cut_used = True

    def get_jump_speed(self):
        if settings.gravity_jump_mode == "same_height":
            jump_speed = settings.jump_speed * math.sqrt(self.gravity_scale)
        else:
            jump_speed = settings.jump_speed

        if self.super_jump_timer > 0:
            jump_speed *= settings.super_jump_mult

        return jump_speed

    def move_towards(self, current, target, amount):
        if current < target:
            return min(current + amount, target)

        if current > target:
            return max(current - amount, target)

        return current

    def update(self, dt, keys, tilemap, blocks=None, wind_force=0):
        self.hit_ceiling = False
        self.hit_block = None
        self.prev_bottom = self.rect.bottom
        
        self.invincible_timer = max(0, self.invincible_timer - dt)
        self.super_jump_timer = max(0, self.super_jump_timer - dt)
        self.rainbow_timer = max(0, self.rainbow_timer - dt)
        dt = min(dt, 1 / 30)

        if self.on_ground:
            self.coyote_timer = settings.coyote_time
        else:
            self.coyote_timer = max(0, self.coyote_timer - dt)

        self.jump_buffer_timer = max(
            0, self.jump_buffer_timer - dt
        )

        move_direction = 0
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            move_direction -= 1

        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            move_direction += 1

        on_puddle = False

        if self.on_ground:
            for puddle_rect in tilemap.puddle_rects:
                if (
                    abs(self.rect.bottom - puddle_rect.top) <= 4
                    and self.rect.right > puddle_rect.left
                    and self.rect.left < puddle_rect.right
                ):
                    on_puddle = True
                    break

        if move_direction != 0:
            self.facing = move_direction

            if self.on_ground:
                acceleration = settings.ground_accel

                if on_puddle:
                    acceleration *= 0.45
            else:
                acceleration = settings.air_accel

            if self.vel.x * move_direction < 0:
                acceleration *= settings.turn_boost

            self.vel.x += (
                move_direction * acceleration + wind_force
            ) * dt

            run_speed = settings.max_run

            if self.rainbow_timer > 0:
                run_speed *= settings.rainbow_speed_mult

            if self.wind_speed_limit is not None:
                run_speed = max(run_speed, self.wind_speed_limit)

            self.vel.x = max(
                -run_speed,
                min(self.vel.x, run_speed)
            )

        else:

            if self.on_ground:
                friction = settings.ground_friction

                if on_puddle:
                    friction *= 0.15
            else:
                friction = settings.air_accel

            wind_speed = wind_force * 0.12

            self.vel.x = self.move_towards(
                self.vel.x,
                wind_speed,
                friction * dt
            )

        if self.jump_buffer_timer > 0 and self.coyote_timer > 0:
            self.vel.y = -self.get_jump_speed()

            self.on_ground = False
            self.coyote_timer = 0
            self.jump_buffer_timer = 0
            self.jump_cut_used = False

        gravity = settings.earth_gravity * self.gravity_scale

        if self.vel.y > 0:
            gravity *= settings.fall_mult
        self.vel.y += gravity * dt

        self.vel.y = min(self.vel.y, settings.max_fall)

        # x axis colis
        self.pos.x += self.vel.x * dt
        self.rect.x = round(self.pos.x)

        for tile_rect in tilemap.get_solid_tiles(self.rect):
            if self.rect.colliderect(tile_rect):
                if self.vel.x > 0:
                    self.rect.right = tile_rect.left
                elif self.vel.x < 0:
                    self.rect.left = tile_rect.right

                self.pos.x = float(self.rect.x)
                self.vel.x = 0

        # y collis
        self.on_ground = False

        moving_up = self.vel.y < 0
        self.pos.y += self.vel.y * dt
        self.rect.y = round(self.pos.y)

        for tile_rect in tilemap.get_solid_tiles(self.rect):
            if self.rect.colliderect(tile_rect):
                if self.vel.y > 0:
                    self.rect.bottom = tile_rect.top    
                    self.on_ground = True

                    self.coyote_timer = settings.coyote_time

                elif self.vel.y < 0:
                    self.rect.top = tile_rect.bottom
                    self.hit_ceiling = True
            

                self.pos.y = float(self.rect.y)
                self.vel.y = 0

        if blocks is not None:
            for block in blocks:
                block_rect = block["rect"]

                if not self.rect.colliderect(block_rect):
                    continue

                if (
                    self.vel.y >= 0
                    and self.prev_bottom <= block_rect.top
                    and self.rect.bottom >= block_rect.top
                ):
                    self.rect.bottom = block_rect.top
                    self.pos.y = float(self.rect.y)
                    self.vel.y = 0
                    self.on_ground = True
                    self.coyote_timer  = settings.coyote_time

                elif moving_up:
                    self.rect.top = block_rect.bottom
                    self.pos.y = float(self.rect.y)
                    self.vel.y = 0
                    self.hit_ceiling = True
                    self.hit_block = block
                    break

        #respawning

        if self.pos.y > tilemap.height_px + settings.tile:
            self.fell_out = True

        self.crouching = keys[pygame.K_DOWN]

        walking = self.on_ground and abs(self.vel.x) > 20

        if walking and self.sprites["walk"]:
            animation_speed = 1

            if abs(self.vel.x) > settings.max_run * 0.75:
                animation_speed = 1.35

            self.walk_animation_timer += dt * animation_speed

            if self.walk_animation_timer >= self.walk_frame_time:
                self.walk_animation_timer -= self.walk_frame_time
                self.walk_frame = (
                    self.walk_frame + 1
                ) % len(self.sprite["walk"])

            else:
                self.walk_animation_timer = 0
                self.walk_frame = 0

    def draw(self, screen, camera):
        if self.invincible_timer > 0:
            if int(self.invincible_timer * 10) % 2 == 0:
                return

        screen_rect = camera.apply(self.rect)

        if not settings.use_player_sprites:
            player_color = (255, 140, 0)

            if self.rainbow_timer > 0:
                hue = (pygame.time.get_ticks() * 0.001) % 1
                player_color = pygame.Color(0)
                player_color.hsva = (hue * 360, 100, 100, 100)

            pygame.draw.rect(screen, player_color, screen_rect)
            return

        sprite = None

        if self.crouching and self.on_ground:
            sprite = self.sprites["crouch"]

        elif not self.on_ground:
            sprite = self.sprites["jump"]

        elif abs(self.vel.x) > 20 and self.sprites["walk"]:
            sprite = self.sprites["walk"][self.walk_frame]

        else:
            sprite = self.sprites["idle"]

        if sprite is None:
            sprite = self.sprites["idle"]

        if sprite is None:
            pygame.draw.rect(screen, (255, 140, 0), screen_rect)
            return

        scale = 2 if self.grown else 1

        draw_width = settings.player_width * scale
        draw_height = settings.player_height * scale

        sprite = pygame.transform.scale(
            sprite,
            (draw_width, draw_height)
        )

        if self.facing < 0:
            sprite = pygame.transform.flip(sprite, True, False)

        if self.rainbow_timer > 0:
            hue = (pygame.time.get_ticks() * 0.001) % 1
            tint = pygame.Color(0)
            tint.hsva = (hue * 360, 100, 100, 100)

            sprite = sprite.copy()
            sprite.fill(tint, special_flags=pygame.BLEND_RGBA_MULT)

        visible_rect = sprite.get_bounding_rect(min_alpha=1)

        if visible_rect.width > 0 and visible_rect.height > 0:

            draw_x = screen_rect.centerx - visible_rect.centerx
            draw_y = screen_rect.bottom - visible_rect.bottom

            screen.blit(sprite, (draw_x, draw_y)) 

    def load_sprites(self):
        for sprite_name in ("idle", "crouch", "jump"):
            sprite_path = self.sprite_folder / f"{sprite_name}.png"

            if sprite_path.exists():
                self.sprites[sprite_name] = pygame.image.load(
                    str(sprite_path)
                ).convert_alpha()

        walk_folder = self.sprite_folder / "walk"

        for frame_number in range(2):
            sprite_path = walk_folder / f"{frame_number}.png"

            if sprite_path.exists():
                sprite = pygame.image.load(
                    str(sprite_path)
                ).convert_alpha()

                self.sprites["walk"].append(sprite)