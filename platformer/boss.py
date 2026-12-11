import pygame, settings, math
from boss_data import BOSSES

class Boss:
    def __init__(self, boss_id, spawn_point, tilemap):
        boss_config = BOSSES[boss_id]
        self.base_boss_id = boss_config.get('base', boss_id)

        self.data = {
            **BOSSES[self.base_boss_id],
            **boss_config
        }

        self.boss_id = boss_id

        self.pos = pygame.Vector2(0, 0)
        self.rect = pygame.Rect(
            0, 0, self.data["width"], self.data["height"]
        )

        self.rect.midbottom = spawn_point
        self.pos.update(self.rect.topleft)

        self.room_left = tilemap.boss_room_left + settings.tile
        self.room_right = (
            tilemap.boss_room_left + settings.boss_room_columns * settings.tile
        )

        self.max_health = self.data["health"]
        self.health = self.max_health

        self.facing = -1 #-1 left 1 is right

        self.state = "dormant"
        self.state_timer = 0

        self.hit_flash_timer = 0
        self.finished = False

        self.gravity_index = 0
        self.hover_timer = 0
        self.hover_base_y = self.rect.y
        self.lunge_target_x = 0
        self.lunge_distance = 0
        self.lunge_hit = False

        self.slash_timer = 0
        self.slash_count = 0
        self.slash_projectiles = []
        self.slash_points = []
        self.slash_progress = 0
        self.slash_hit = False
        self.slash_gap_timer = 0

        #b4
        self.attack_direction = 1
        self.attack_x = 0
        self.attack_timer = 0

        self.hover_base_x = self.rect.x
        self.hover_base_y = self.rect.y
        self.hover_timer = 0

        self.updraft_x_positions = []
        self.updraft_cycle = 0

    def wake_up(self):

        if self.state == "dormant":
            self.state = "idle"
            self.state_timer = self.data["idle_time"]

    def move_horizontal(self, dt, tilemap):
        old_x = self.rect.x

        self.pos.x += self.facing * self.current_speed * dt
        self.rect.x = round(self.pos.x)

        hit_wall = False

        for tile_rect in tilemap.get_solid_tiles(self.rect):
            if self.rect.colliderect(tile_rect):
                hit_wall = True

                if self.facing > 0:
                    self.rect.right = tile_rect.left
                else:
                    self.rect.left = tile_rect.right

                self.pos.x = float(self.rect.x)

        if self.rect.left < self.room_left:
            self.rect.left = self.room_left
            self.pos.x = float(self.rect.x)
            hit_wall = True

        if self.rect.right > self.room_right:
            self.rect.right = self.room_right
            self.pos.x = float(self.rect.x)
            hit_wall = True

        if self.rect.x == old_x and self.current_speed == 0:
            hit_wall = False

        return hit_wall

    def move_boss3(self, dt, player):
        self.hover_timer += dt

        hover_offset = self.data["hover_amp"] * math.sin(
            self.hover_timer * self.data["hover_speed"]
        )

        self.rect.y = self.hover_base_y + hover_offset

        distance = abs(player.rect.centerx - self.rect.centerx)

        if distance > self.data["stop_distance"]:
            direction = 1 if player.rect.centerx > self.rect.centerx else -1

            self.pos.x += direction * self.data["walk_speed"] * dt
            self.rect.x = round(self.pos.x)

        # Keep the boss inside its arena.
        if self.rect.left < self.room_left:
            self.rect.left = self.room_left

        if self.rect.right > self.room_right:
            self.rect.right = self.room_right

        self.pos.x = float(self.rect.x)
        self.pos.y = float(self.rect.y)

        self.facing = -1 if player.rect.centerx < self.rect.centerx else 1

    def update(self, dt, player, tilemap, projectile_manager=None):
        self.hit_flash_timer = max(
            0, self.hit_flash_timer - dt
        )

        if self.state == "dormant":

            if player.rect.centerx < self.rect.centerx:
                self.facing = -1
            else: 
                self.facing = 1

            return

        if self.state == "dead":
            self.state_timer -= dt
            if self.state_timer <= 0:
                self.finished = True

            return

        if self.boss_id == "boss_4":
            self.update_updraft(dt, player, projectile_manager)
            return

        if self.state == "idle":

            if self.base_boss_id == "boss_3":
                self.move_boss3(dt, player)

                self.state_timer -= dt
                if self.state_timer <= 0:
                    self.state = "gravity_warning"
                    self.state_timer = self.data["gravity_warning"]
                return
            
            if player.rect.centerx < self.rect.centerx:
                self.facing = -1
            else:
                self.facing = 1

            self.current_speed = self.data["walk_speed"]
            self.move_horizontal(dt, tilemap)

            self.state_timer -= dt

            if self.state_timer <= 0:
                if "slash_speed" in self.data:
                    self.start_slash(player)
                else:
                    self.state = "telegraph"
                    self.state_timer = self.data["telegraph_time"]

                    if player.rect.centerx < self.rect.centerx:
                        self.facing = -1
                    else:
                        self.facing = 1

            return
        if self.state == "slash_warning":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "slash"
                self.slash_projectiles = 0
                self.slash_hit = False

            return

        if self.state == "slash":
            path_length = 0

            for i in range(1, len(self.slash_points)):
                path_length += pygame.Vector2(
                    self.slash_points[i]
                ).distance_to(self.slash_points[i - 1])

            if path_length <= 0:
                self.state = "recover"
                self.state_timer = self.data["recover_time"]
                return

            self.slash_progress += (
                self.data["slash_speed"] * dt / path_length
            )

            index = min(20, int(self.slash_progress * 20))

            slash_pos = self.slash_points[index]

            slash_rect = pygame.Rect(
                slash_pos[0] - 20,
                slash_pos[1] - 20,
                40,
                40 
            )

            if (
                not self.slash_hit
                and slash_rect.colliderect(player.rect)
            ):
                player.take_hit(self.rect.centerx)
                self.slash_hit = True


            if self.slash_progress >= 1:
                self.slash_count += 1

                if self.slash_count >= self.data["slash_count"]:
                    self.state = "recover"
                    self.state_timer = self.data["recover_time"]
                else:
                    self.state = "slash_gap"
                    self.slash_gap_timer = self.data["slash_gap"]

            return

        if self.state == "slash_gap":
            self.slash_gap_timer -= dt

            if self.slash_gap_timer <= 0:
                self.start_slash(player)
            return

        
        if self.state == "telegraph":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "charge"
                self.current_speed = self.data["charge_speed"]

            return

        if self.state == "charge":
            self.current_speed = self.data["charge_speed"]
            hit_wall = self.move_horizontal(dt, tilemap)

            if hit_wall:
                self.state = "recover"
                self.state_timer = self.data["recover_time"]

            return
        if self.state == "gravity_warning":
            self.state_timer -= dt

            if self.state_timer <= 0:
                planets = self.data["gravity_planets"]

                player.set_planet(
                    planets[self.gravity_index]
                )

                self.gravity_index += 1
                if self.gravity_index >= len(planets):
                    self.gravity_index = 0

                self.state = "lunge_warning"
                self.state_timer = self.data["lunge_warning"]
                self.lunge_target_x = player.rect.centerx

            return

        if self.state == "lunge_warning":
            self.state_timer -= dt

            if self.state_timer <= 0:
                direction = (
                    1 if self.lunge_target_x > self.rect.centerx
                    else -1
                )

                self.facing = direction
                self.lunge_distance = 0
                self.lunge_hit = False
                self.state = "lunge"
            return

        if self.state == "lunge":
            move_amount = self.data["lunge_speed"] * dt

            remaining = (
                self.data["lunge_max_distance"]
                - self.lunge_distance
            )

            move_amount = min(move_amount, remaining)

            self.rect.x += self.facing * move_amount

            self.rect.left = max(
                self.room_left, self.rect.left
            )
            self.rect.right = min(
                self.room_right, self.rect.right
            )

            self.lunge_distance += move_amount

            self.pos.update(self.rect.topleft)

            if (
                not self.lunge_hit and self.rect.colliderect(player.rect)
            ):
                player.take_hit(self.rect.centerx)
                self.lunge_hit = True

            if self.lunge_distance >= self.data["lunge_max_distance"]:
                self.state = "recover"
                self.state_timer = self.data["recover_time"]

            return

        
        if self.state == "recover":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "idle"
                self.state_timer = self.data["idle_time"]

    def update_updraft(self, dt, player, projectile_manager=None):
        self.hover_timer += dt

        hover_y = (
            self.hover_base_y + self.data["hover_amp"]
            * math.sin(self.hover_timer * self.data["hover_speed"])
        )

        hover_x = (
            self.hover_base_x + self.data["hover_drift"]
            * math.sin(self.hover_timer * 1.1)
        )

        self.rect.x = round(hover_x)
        self.rect.y = round(hover_y)

        self.rect.left = max(self.room_left, self.rect.left)
        self.rect.right = min(self.room_right, self.rect.right)

        self.pos.update(self.rect.topleft)

        self.facing = (
            -1 if player.rect.centerx < self.rec.centerx else 1
        )

        if self.state == "idle":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.attack_direction = (
                    -1 if player.rect.centerx < self.rect.centerx else 1
                )

                self.state = "wind_warning"
                self.state_timer = self.data["wind_warning"]

            return

        if self.state == "wind_warning":
            player.vel.x += (
                self.attack_direction * self.data["wind_force"] * dt
            )

            player.vel.x = max(-850, min(player.vel.x, 850))

            if projectile_manager is not None:
                for shot in projectile_manager.shots:
                    if (
                        shot.alive and shot.rect.right >= self.room_left and shot.rect.left <= self.room_right
                    ):
                        shot.vel.x += (
                            self.attack_direction * self.data["wind_force"] * dt
                        )
                        shot.vel.x = max(
                            -1200, min(shot.vel.x, 1200)
                        )
            self.state_timer -= dt

            if self.state_timer <= 0:
                room_width = self.room_right - self.room_left

                patterns = [
                    (0.20, 0.50, 0.80),
                    (0.30, 0.60, 0.90),
                    (0.10, 0.40, 0.70)
                ]

                pattern = patterns[
                    self.updraft_cycle % len(patterns)
                ]

                self.upfraft_columns = [
                    round(self.room_left + room_width * fraction)
                    for fraction in pattern
                ]

                self.updraft_cycle += 1
                self.state = "updraft_warning"
                self.state_timer = self.data["updraft_warning"]

            return

        if self.state == "updraft_warning":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "updraft"
                self.state_timer = self.data["updraft_duration"]

            return

        if self.state == "updraft":
            half_width = self.data["updraft_width"] // 2

            for column_x in self.updraft_columns:
                if abs(player.rect.centerx - column_x) <= half_width:
                    player.vel.y -= self.data["updraft_force"] * dt
                    player.vel.y = max(player.vel.y, -900)

            if projectile_manager is not None:
                for shot in projectile_manager.shots:
                    for column_x in self.updraft_columns:
                        if abs(shot.rect.centerx - column_x) <= half_width:
                            shot.vel.y -= self.data["updraft_force"] * dt
                            shot.vel.y = max(shot.vel.y, -900)

            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "recover"
                self.state_timer = self.data["recover_time"]

        if self.state == "recover":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "idle"
                self.state_timer = self.data["idle_time"]

                self.updraft_columns.clear()

            return
    
    def draw(self, screen, camera):
        if self.boss_id == "boss_4":
            self.draw_updraft(screen, camera)
            return

        screen_rect = camera.apply(self.rect)

        draw_color = self.data["color"]

        if self.hit_flash_timer > 0:
            draw_color = (255, 255, 255)

        if self.state == "telegraph":
            elapsed = (
                self.data["telegraph_time"] - self.state_timer
            )

            if int(elapsed / 0.1) % 2 == 0:
                draw_color = (255, 80, 80)

        if self.state == "gravity_warning":
            warning_font = pygame.font.Font(None, 36)

            warning_text = warning_font.render(
                "Gravity Shift!", True, (255, 255, 0)
            )

            warning_pos = camera.world_to_screen(
                (self.rect.centerx, self.rect.top - 40)
            )

            screen.blit(
                warning_text,
                (round(warning_pos.x), round(warning_pos.y))
            )  

        if self.state == "lunge_warning":
            pygame.draw.circle(
                screen, (255, 100, 100),
                (
                    round(self.rect.centerx - camera.x),
                    round(self.rect.centery - camera.y)
                ),
                45, 3
            )

        if self.state == "dead":
            progress = (
                self.state_timer / settings.boss_defeat_time
            )

            alpha = max(0, min(255, int(255 * progress)))

            boss_surface = pygame.Surface(
                self.rect.size,
                pygame.SRCALPHA
            )

            pygame.draw.rect(
                boss_surface,
                (*draw_color, alpha),
                boss_surface.get_rect()
            )

            pygame.draw.rect(
                boss_surface,
                (40, 20, 20, alpha),
                boss_surface.get_rect(),
                4
            )

            screen.blit(boss_surface, screen_rect)
            return

        pygame.draw.rect(
            screen,
            draw_color,
            screen_rect
        )

        pygame.draw.rect(
            screen,
            (40, 20, 20),
            screen_rect,
            4
        )

        # Simple eyes show which direction the boss is facing.
        eye_x = screen_rect.centerx + self.facing * 25
        eye_y = screen_rect.top + 35

        pygame.draw.circle(
            screen,
            (255, 255, 255),
            (eye_x, eye_y),
            9
        )

        pygame.draw.circle(
            screen,
            (20, 20, 20),
            (eye_x, eye_y),
            4
        )

        # Show an exclamation mark during the charge warning.
        if self.state == "telegraph":
            font = pygame.font.Font(None, 64)
            warning = font.render("!", True, (255, 40, 40))

            screen.blit(
                warning,
                (screen_rect.centerx - warning.get_width() // 2,
                 screen_rect.top - 55)
            )

        if self.state == "slash_warning":
            self.draw_slash_path(screen, camera)

            font = pygame.font.Font(None, 64)
            warning = font.render("!", True, (255, 220, 80))

            screen.blit(
                warning,
                (
                    screen_rect.centerx - warning.get_width() // 2,
                    screen_rect.top - 55
                )
            ) 

        if self.state == "slash":
            self.draw_slash_path(screen, camera)
