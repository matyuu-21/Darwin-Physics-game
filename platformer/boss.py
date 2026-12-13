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

        self.updraft_columns = []
        self.updraft_cycle = 0

        #b5
        self.rotation_angle = 0
        self.rotation_hit_timer = 0
        self.rotation_hit_player = False

        self.rush_speed = 0
        self.rush_direction = 1
        self.rush_hit_player = False

        self.shockwaves = []
        self.deceleration_direction = 1
        self.blades = []

        self.defeat_sink_y = None
        self.defeat_sink_speed = 100

        #boss 6
        self.lightning_x = 0
        self.lightning_floor_y = 0
        self.lightning_hit_player = False
        self.lightning_rect = pygame.Rect(0, 0, 0, 0)

        self.tempest_target_x = self.rect.x
        self.tempest_target_y = self.rect.y
        self.tempest_move_timer = 0

        self.chain_remaining = 0
        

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

        if self.boss_id == "boss_5":
            self.update_slipstream(dt, player, tilemap, projectile_manager)
            return

        if self.state == "dead":
            self.state_timer -= dt
            if self.state_timer <= 0:
                self.finished = True

            return

        if self.boss_id == "boss_4":
            self.update_updraft(dt, player, projectile_manager)
            return

        if self.boss_id == "boss_6":
            self.update_tempest(dt, player, tilemap)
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
                self.slash_projectiles = []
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

    def take_damage(self, amount):
        if self.state in ("dormant", "dead") or amount <= 0:
            return

        if self.boss_id == "boss_4" and self.state != "recover":
            return

        damage = amount

        if self.state == "recover":
            damage *= self.data["recover_damage_mult"]

        self.health = max(0, self.health - damage)
        self.hit_flash_timer = settings.boss_hit_flash

        if self.health <= 0:
            self.state = "dead"
            self.state_timer = settings.boss_defeat_time

            self.defeat_sink_y = self.pos.y + 150
            self.defeat_sink_speed = 180

            if self.boss_id == "boss_5":
                self.pos.y = float(self.rect.y)
                self.defeat_sink_y = self.pos.y + 150
                self.defeat_sink_speed = 180
    
    def hurts_player(self):
        if self.boss_id == "boss_4":
            return self.state != "recover"

        if self.base_boss_id == "boss_3":
            return self.state in ("idle", "lunge")

        if "slash_speed" in self.data:
            return self.state == "idle"

        return self.state in ("idle", "telegraph", "charge")
    
    def update_updraft(self, dt, player, projectile_manager=None, tilemap=None):
        if self.state == "dead":

            if self.defeat_sink_y is None:
                probe_rect = pygame.rect(
                    self.rect.left,
                    self.rect.bottom,
                    self.rect.width,
                    settings.tile * 5
                )

                floor_tiles = [
                    tile for tile in tilemap.get_solid_tiles(probe_rect)
                    if tile.top >= self.rect.bottom
                    and tile.left < self.rect.right
                    and tile.right > self.rect.left
                ]

                if floor_tiles:
                    floor_y = min(tile.top for tile in floor_tiles)
                    self.defeat_sink_y = floor_y + self.rect.height
                else:
                    self.defeat_sink_y = self.rect.bottom + 20

            self.rect.y += self.defeat_sink_speed * dt
            self.pos.y = float(self.rect.y)

            if self.rect.top >= self.defeat_sink_y:
                self.finished = True

            return
        
        self.hover_timer += dt

        # Keep the boss floating around its starting position.
        hover_y = (
            self.hover_base_y
            + self.data["hover_amp"]
            * math.sin(self.hover_timer * self.data["hover_speed"])
        )

        hover_x = (
            self.hover_base_x
            + self.data["hover_drift"]
            * math.sin(self.hover_timer * 1.1)
        )

        self.rect.x = round(hover_x)
        self.rect.y = round(hover_y)

        self.rect.left = max(self.room_left, self.rect.left)
        self.rect.right = min(self.room_right, self.rect.right)

        self.pos.update(self.rect.topleft)

        self.facing = (
            -1 if player.rect.centerx < self.rect.centerx else 1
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
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "wind_blast"
                self.state_timer = self.data["wind_duration"]

            return

        if self.state == "wind_blast":
            player.vel.x += (
                self.attack_direction * self.data["wind_force"] * dt
            )

            player.vel.x = max(-850, min(player.vel.x, 850))

            if projectile_manager is not None:
                for shot in projectile_manager.shots:
                    if (
                        shot.alive
                        and shot.rect.right >= self.room_left
                        and shot.rect.left <= self.room_right
                    ):
                        shot.vel.x += (
                            self.attack_direction
                            * self.data["wind_force"] * dt
                        )

                        shot.vel.x = max(-1200, min(shot.vel.x, 1200))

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

                self.updraft_columns = [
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

            return

        
        if self.state == "recover":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "idle"
                self.state_timer = self.data["idle_time"]
                self.updraft_columns.clear()

            return

        

    def draw_updraft(self, screen, camera):
        screen_rect = camera.apply(self.rect)
        center = screen_rect.center

        if self.state == "dead":
            duration = max(0.01, settings.boss_defeat_time)
            progress = 1 - (self.state_timer / duration)
            progress = max(0, min(1, progress))

            particles = pygame.Surface(
                screen.get_size(),
                pygame.SRCALPHA
            )

            for i in range(24):
                angle = (math.pi * 2 * i) / 24

                distance = 15 + progress * 100

                x = center[0] + math.cos(angle) * distance
                y = center[1] + math.sin(angle) * distance

                size = max(1, round  (7 * (1 - progress)))
                alpha = round(255 * (1 - progress))

                pygame.draw.circle(
                    particles,
                    (100, 240, 170, alpha),
                    (round(x), round(y)),
                    size
                )

            screen.blit(particles, (0, 0))
            return

        if self.state in ("wind_warning", "wind_blast"):
            left = round(self.room_left - camera.x)
            right = round(self.room_right - camera.x)

            if self.state == "wind_warning":
                wind_color = (150, 220, 190)
                line_width = 2
            else:
                wind_color = (100, 255, 200)
                line_width = 4

            for i in range(7):
                y = center[1] - 55 + i * 18

                pygame.draw.line(
                    screen,
                    wind_color,
                    (left, y),
                    (right, y),
                    line_width
                )

                arrow_x = right - 20 if self.attack_direction > 0 else left + 20

                arrow_points = [
                    (arrow_x, y),
                    (arrow_x - self.attack_direction * 15, y - 9),
                    (arrow_x - self.attack_direction * 15, y + 9)
                ]

                pygame.draw.polygon(
                    screen, wind_color, arrow_points
                )

        if self.state in ("updraft_warning", "updraft"):
            half_width = self.data["updraft_width"] // 2

            for column_x in self.updraft_columns:
                screen_x = round(column_x - camera.x)

                if self.state == "updraft_warning":
                    color = (180, 220, 180)
                else:
                    color = (70, 230, 170)

                pygame.draw.rect(
                    screen,
                    color,
                    (
                        screen_x - half_width,
                        0,
                        self.data["updraft_width"],
                        screen.get_height()
                    ),
                    3
                )

                if self.state == "updraft":
                    for i in range(4):
                        x = screen_x - 35 + i * 23

                        pygame.draw.line(
                            screen, 
                            (210, 255, 255),
                            (x, screen.get_height() - 25),
                            (x, screen.get_height() - 80),
                            2
                        )

        body_color = self.data["color"]

        if self.hit_flash_timer > 0:
            body_color = (255, 255, 255)

        radius = 43

        pygame.draw.circle(
            screen, (25, 75, 65), center, 72, 4
        )

        pygame.draw.circle(
            screen, (45, 125, 95), center, 63, 3
        )

        pygame.draw.circle(
            screen, (100, 210, 155), center, 54, 3
        )

        pygame.draw.circle(
            screen, body_color, center, radius
        )

        pygame.draw.circle(
            screen, (25, 85, 65), center, radius, 4
        )

        shade_rect = pygame.Rect(
            center[0] - 35, center[1] + 5, 70, 30
        )

        pygame.draw.ellipse(
            screen, (45, 135, 95), shade_rect
        )

        pygame.draw.ellipse(
            screen, (175, 245, 190),
            (
                center[0] - 23,
                center[1] - 32,
                25, 11
            )
        )

        for offset in (-22, 22):
            pygame.draw.arc(
                screen, 
                (195, 255, 215),
                (
                    center[0] + offset - 9,
                    center[1] + 12,
                    18, 16
                ),
                math.pi,
                math.pi * 2,
                2
            )

        eye_y = center[1] - 9
        eye_spacing = 15

        for eye_offset in (-eye_spacing, eye_spacing):
            eye_x = center[0] + eye_offset

            pygame.draw.circle(
                screen, (245, 255, 245),
                (eye_x, eye_y),
                9
            )

            pygame.draw.circle(
                screen, (20, 45, 35),
                (
                    eye_x + self.facing * 3, eye_y
                ),
                4
            )

            if self.state == "recover":
                pygame.draw.circle(
                    screen,
                    (255, 240, 120),
                    center, 55, 4
                )

    def draw_rotation_effect(self, screen, camera):
        center = camera.apply(self.rect).center

        if self.state == "rotation_warning":
            pygame.draw.circle(
                screen, 
                (255, 190, 70),
                center,
                self.data["sweep_radius"],
                3
            )

        blade_length = 105
        blade_width = 15

        for i in range(4):
            angle = math.radians(
                self.rotation_angle + i * 90
            )

            end_x = center[0] + math.cos(angle) * blade_length
            end_y = center[1] + math.sin(angle) * blade_length

            pygame.draw.line(
                screen,
                (100, 210, 235),
                center,
                (int(end_x), int(end_y)),
                blade_width
            )

            pygame.draw.circle(
                screen,
                (190, 240, 250),
                (int(end_x), int(end_y)),
                9
            )

            pygame.draw.circle(
                screen,
                (45, 95, 125),
                center, 25
            )

            pygame.draw.circle(
                screen,
                (180, 225, 240),
                center, 12
            )

    def start_rush(self, player):
        self.state = "rush_warning"
        self.state_timer = self.data["rush_warning"]

        if player.rect.centerx < self.rect.centerx:
            self.rush_direction = -1
        else:
            self.rush_direction = 1

        self.rush_speed = 0
        self.rush_hit_player = False

    def start_deceleration(self, player):
        self.state = "deceleration_warning"
        self.state_timer = self.data["deceleration_warning"]

        if player.rect.centerx < self.rect.centerx:
            self.deceleration_direction = -1
        else:
            self.deceleration_direction = 1

    def start_slipstream_attack(self, player):
        self.state = "slipstream_warning"
        self.state_timer = self.data["slipstream_warning"]

        if player.rect.centerx < self.rect.centerx:
            self.attack_direction = -1
        else:
            self.attack_direction = 1

    def update_slipstream(self, dt, player, tilemap, projectile_manager):
        if self.state == "dead":
            if self.defeat_sink_y is None:
                self.defeat_sink_y = self.pos.y + 150

            self.pos.y += self.defeat_sink_speed * dt
            self.rect.y = round(self.pos.y)

            if self.pos.y >= self.defeat_sink_y:
                self.finished = True

            return

        if self.state != "rotation":
            self.rotation_angle += 120 * dt

        for wave in self.shockwaves[:]:
            wave["phase"] += dt * 9
            
            wave["x"] += (
                wave["direction"]
                * self.data["shockwave_speed"]
                * dt
            )

            wave_rect = pygame.Rect(
                int(wave["x"] - 35),
                int(wave["y"]), 
                70,
                self.data["shockwave_height"]
            )

            if (
                wave_rect.colliderect(player.rect)
                and not wave["hit_player"]
            ):
                player.take_hit(self.rect.centerx)
                wave["hit_player"] = True

            if (
                wave["x"] < self.room_left
                or wave["x"] > self.room_right
            ):
                self.shockwaves.remove(wave)

        if self.state == "recover":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "idle"
                self.state_timer = self.data["idle_time"]

            return

        if self.state == "idle":
            self.state_timer -= dt
            self.hover_timer += dt

            self.rect.y = (
                self.hover_base_y
                + math.sin(
                    self.hover_timer * self.data["hover_speed"]
                ) * self.data["hover_amp"]
            )

            self.rect.x += round(
                math.sin(self.hover_timer * 1.5) * 45 * dt
            )

            self.rect.x = max(
                self.room_left,
                min(self.rect.x, self.room_right - self.rect.width)
            )

            self.pos.x = float(self.rect.x)

            if self.state_timer <= 0:
                if self.attack_timer == 0:
                    self.start_slipstream_attack(player)
                    self.attack_timer = 1

                elif self.attack_timer == 1:
                    self.start_rotation_attack()
                    self.attack_timer = 2

                elif self.attack_timer == 2:
                    self.start_rush(player)
                    self.attack_timer = 3

                else:
                    self.start_deceleration(player)
                    self.attack_timer = 0
            return

        if self.state == "rotation_warning":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "rotation"
                self.state_timer = self.data["rotation_duration"]

                for angle in (0, 90, 180, 270):
                    radians = math.radians(angle)

                    self.blades.append({
                        "x": float(self.rect.centerx),
                        "y": float(self.rect.centery),
                        "vx": math.cos(radians) * 600,
                        "vy": math.sin(radians) * 600,
                        "angle": angle,
                        "hit": False
                    })
            return

        if self.state == "rotation":
            self.state_timer -= dt

            for blade in self.blades[:]:
                blade["x"] += blade["vx"] * dt
                blade["y"] += blade["vy"] * dt
                blade["angle"] += 720 * dt

                blade_rect = pygame.Rect(
                    int(blade["x"] - 15),
                    int(blade["y"] - 15),
                    30, 30
                )

                if (
                    blade_rect.colliderect(player.rect) and 
                    not blade["hit"]
                ):
                    player.take_hit(self.rect.centerx)
                    blade["hit"] = True

                if (
                    blade["x"] < self.room_left
                    or blade["x"] > self.room_right
                    or blade["y"] < 0
                    or blade["y"] > tilemap.height_px
                ):
                    self.blades.remove(blade)

            if self.state_timer <= 0:
                self.blades.clear()
                self.state = "recover"
                self.state_timer = self.data["recover_time"]

            return

        if self.state == "rush_warning":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "rush"
                self.state_timer = 2
                self.rush_speed = 0

            return

        if self.state == "rush":
            self.state_timer -= dt

            self.rush_speed += (
                self.data["rush_acceleration"] * dt
            )

            self.rush_speed = min(
                self.rush_speed,
                self.data["rush_max_speed"]
            )

            self.rect.x += round(
                self.rush_direction * self.rush_speed * dt
            )

            hit_wall = False

            if self.rect.left <= self.room_left:
                self.rect.left = self.room_left
                hit_wall = True

            elif self.rect.right >= self.room_right:
                self.rect.right = self.room_right
                hit_wall = True

            if self.rect.colliderect(player.rect):
                if not self.rush_hit_player:
                    player.take_hit(self.rect.centerx)
                    self.rush_hit_player = True

            self.pos.x = float(self.rect.x)

            if hit_wall or self.state_timer <= 0:
                self.state = "recover"
                self.state_timer = self.data["recover_time"]
                self.rush_speed = 0

            return

        if self.state == "deceleration_warning":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "deceleration"
                self.state_timer = 0.5

                self.shockwaves.append({
                    "x": self.rect.centerx,
                    "y": self.rect.bottom - 15,
                    "direction": self.deceleration_direction,
                    "hit_player": False,
                    "phase": 0
                })

            return

        if self.state == "deceleration":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "recover"
                self.state_timer = self.data["recover_time"]

            return

        if self.state == "slipstream_warning":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "slipstream"
                self.state_timer = self.data["slipstream_duration"]

            return

        if self.state == "slipstream":
            force = self.data["slipstream_force"]

            player.vel.x += self.attack_direction * force * dt
            player.vel.x = max(-850, min(player.vel.x, 850))

            if projectile_manager is not None:
                for shot in projectile_manager.shots:
                    if (
                        shot.alive
                        and shot.rect.right >= self.room_left
                        and shot.rect.left <= self.room_right
                    ):
                        shot.vel.x += self.attack_direction * force * dt
                        shot.vel.x = max(
                            -1200, min(shot.vel.x, 1200)
                        )

            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "recover"
                self.state_timer = self.data["recover_time"]

            return

    def update_tempest(self, dt, player, tilemap):
        self.hover_timer += dt

        hover_x = (
            self.hover_base_x
            + math.sin(self.hover_timer * self.data["hover_speed"] * 0.6)
            * self.data["hover_drift"]
        )

        hover_y = (
            self.hover_base_y
            + math.sin(self.hover_timer * self.data["hover_speed"])
            * self.data["hover_amp"]
        )

        self.rect.x = round(hover_x)
        self.rect.y = round(hover_y)

        self.rect.left = max(self.room_left, self.rect.left)
        self.rect.right = min(self.room_right, self.rect.right)

        self.pos.update(self.rect.topleft)

        self.facing = (
            -1 if player.rect.centerx < self.rect.centerx else 1
        )

        if self.state == "idle":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.lightning_x = max(
                    self.room_left + 40,
                    min(player.rect.centerx, self.room_right - 40)
                )

                probe_top = max(0, player.rect.bottom - 1)

                probe = pygame.Rect(
                    self.lightning_x - 5,
                    probe_top,
                    10,
                    max(1, tilemap.height_px - probe_top)
                )

                floor_tiles = [
                    tile for tile in tilemap.get_solid_tiles(probe)
                    if tile.top >= player.rect.bottom - 1
                ]

                if floor_tiles:
                    self.lightning_floor_y = min(
                        tile.top for tile in floor_tiles
                    )
                else:
                    self.lightning_floor_y = player.rect.bottom
                
                self.lightning_rect = pygame.Rect(
                    self.lightning_x - 38, 
                    self.lightning_floor_y - 120,
                    76, 120
                )

                self.lightning_hit_player = False

                self.state = "lightning_warning"
                self.state_timer = self.data.get(
                    "lightning_warning", 1.2
                )
            return

        if self.state == "lightning_warning":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "lightning_strike"
                self.state_timer = 0.18

                if self.lightning_rect.colliderect(player.rect):
                    player.take_hit(self.rect.centerx)
                    self.lightning_hit_player = True

            return

        if self.state == "lightning_strike":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "lightning_hazard"
                self.state_timer = self.data.get(
                    "lightning_hazard_time", 0.8
                )
            return

        if self.state == "lightning_hazard":
            if (
                not self.lightning_hit_player
                and self.lightning_rect.colliderect(player.rect)
            ):
                player.take_hit(self.rect.centerx)
                self.lightning_hit_player = True

            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "recover"
                self.state_timer = self.data["recover_time"]
            
            return

        if self.state == "recover":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "recover"
                self.state_timer = self.data["recover_time"]
            
            return
    
        if self.state == "recover":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "idle"
                self.state_timer = self.data["idle_time"]
            
            return

    def draw_tempest(self, screen, camera):
        screen_rect = camera.apply(self.rect)
        center = screen_rect.center

        cx, cy = center
        t = self.hover_timer

        body_color = (48, 48, 95)

        if self.hit_flash_timer > 0:
            body_color = (230, 245, 255)
        
        aura_radius = 78 + round(math.sin(t * 3) * 4)

        pygame.draw.circle(
            screen, (65, 95, 170), center, aura_radius, 3
        )

        pygame.draw.circle(
            screen, (35, 55, 115), center, 68, 4
        )

        for side in (-1, 1):
            x = cx + side * 35

            points = [
                (x, cy - 42),
                (x + side * 12, cy - 65),
                (x + side * 7, cy - 76),
                (x + side * 25, cy - 91),
                (x + side * 17, cy - 58),
                (x + side * 9, cy - 48)
            ]

            pygame.draw.lines(
                screen, (90, 175, 255), False, points, 7
            )

            pygame.draw.lines(
                screen, (255, 245, 255), False, points, 3
            )

        cloud_parts = [
            (-48, 5, 37),
            (-30, -24, 38),
            (5, -35, 43),
            (42, -20, 38),
            (20, 24, 42),
            (-25, 22, 42)
        ]

        for offset_x, offset_y, radius in cloud_parts:
            pygame.draw.circle(
                screen, 
                body_color,
                (cx + offset_x, cy + offset_y),
                radius
            )

            pygame.draw.ellipse(
                screen,
                (25, 30, 65),
                (cx - 55, cy + 5, 110, 48)
            )

            eye_y = cy - 18

            for eye_x in (cx - 22, cx + 22):
                pygame.draw.ellipse(
                    screen, (100, 190, 255),
                    (eye_x - 10, eye_y - 6, 20, 13)
                )

                pygame.draw.circle(
                    screen, (245, 255, 255),
                    (eye_x, eye_y), 5
                )

            core_radius = 17 + round(math.sin(t * 5) * 3)

            pygame.draw.circle(
                screen, (70, 140, 255), (cx, cy + 18),
                core_radius + 9
            )

            pygame.draw.circle(
                screen, (180, 225, 255), (cx, cy + 18),
                core_radius
            )

            pygame.draw.circle(
                screen, (255, 255, 255), (cx, cy + 18), 7
            )

            for i in range(6):
                angle = t * 2 + i * math.pi / 3

                start_x = cx + math.cos(angle) * 55
                start_y = cy + math.sin(angle) * 42

                middle_x = cx + math.cos(angle + 0.2) * 72
                middle_y = cy + math.sin(angle + 0.2) * 58

                end_x = cx + math.cos(angle + 0.35) * 83
                end_y = cy + math.sin(angle + 0.35) * 65

                points = [
                    (round(start_x), round(start_y)),
                    (round(middle_x), round(middle_y)),
                    (round(end_x), round(end_y))
                ]

                pygame.draw.lines(
                    screen, (75, 155, 255), False, points, 6
                )

                pygame.draw.lines(
                    screen, (220, 245, 255), False, points, 2
                )

            if self.state == "recover":
                pygame.draw.circle(
                    screen, (150, 210, 255),
                    (cx, cy + 18), 32, 4
                )

                pygame.draw.circle(
                    screen, (235, 250, 255),
                    (cx, cy + 18), 39, 2
                )
            
            if self.state == "lightning_warning":
                marker_x = round(self.lightning_x - camera.x)
                marker_y = round(self.lightning_floor_y - camera.y)

                pulse = 1 + abs(math.sin(t * 8)) * 0.5
                marker_width = round(42 * pulse)

                marker_rect = pygame.Rect(
                    marker_x - marker_width,
                    marker_y - 7,
                    marker_width * 2,
                    14
                )

                pygame.draw.ellipse(
                    screen,
                    (255, 255, 80),
                    marker_rect,
                    3
                )

                pygame.draw.line(
                    screen,
                    (255, 245, 150),
                    (marker_x, marker_y - 100),
                    (marker_x, marker_y - 15),
                    2
                )

            if self.state == "lightning_strike":
                marker_x = round(self.lightning_x - camera.x)
                marker_y = round(self.lightning_floor_y - camera.y)

                lightning_points = [
                    (marker_x, marker_y - 180),
                    (marker_x - 18, marker_y - 140),
                    (marker_x + 12, marker_y - 112),
                    (marker_x - 15, marker_y - 75),
                    (marker_x + 5, marker_y - 42),
                    (marker_x, marker_y)
                ]

                pygame.draw.lines(
                    screen,
                    (90, 160, 255),
                    False,
                    lightning_points,
                    12
                )
                
                pygame.draw.lines(
                    screen,
                    (245, 250, 255),
                    False,
                    lightning_points,
                    5
                )
            
            if self.state == "lightning_hazard":
                hazard = self.lightning_rect.move(
                    -camera.x, -camera.y
                )

                hazard_surface = pygame.Surface(
                    hazard.size, pygame.SRCALPHA
                )

                hazard_surface.fill((65, 145, 255, 65))
                screen.blit(hazard_surface, hazard.topleft)

                pygame.draw.rect(
                    screen, 
                    (100, 190, 255),
                    hazard, 2
                )

                for i in range(4):
                    x  = hazard.left + 10 + i * 18

                    pygame.draw.line(
                        screen,
                        (210, 240, 255),
                        (x, hazard.bottom - 5),
                        (x + 8, hazard.top + 5),
                        2
                    )

    def draw_blades(self, screen, camera):
        for blade in self.blades:
            x = round(blade["x"] - camera.x)
            y = round(blade["y"] - camera.y)

            angle = math.radians(blade["angle"])

            length = 22
            width = 7

            dx = math.cos(angle) * length
            dy = math.sin(angle) * length

            px = math.sin(angle) * width
            py = math.cos(angle) * width

            points = [
                (round(x + dx), round(y + dy)),
                (round(x - dx + px), round(y - dy + py)),
                (round(x - dx - px), round(y - dy - py))
            ]

            pygame.draw.polygon(
                screen,
                (110, 220, 245),
                points
            )

            pygame.draw.circle(
                screen,
                (230, 250, 255),
                (round(x), round(y)),
                5
            )

    def draw_shockwaves(self, screen, camera):
        for wave in self.shockwaves:
            center_x = round(wave["x"] - camera.x)
            top_y = round(wave["y"] - camera.y)
            height = self.data["shockwave_height"]

            center_y = top_y + height // 2
            phase = wave["phase"]

            band_offsets = [-30, -15, 0, 15, 30]

            for index, offset in enumerate(band_offsets):
                points = []

                for step in range(25):
                    progress = step / 24
                    y = top_y + progress * height

                    wave_curve = math.sin(
                        progress * math.pi * 3 + phase
                    ) * 9

                    x = center_x + offset + wave_curve

                    points.append((round(x), round(y)))

                pygame.draw.lines(
                    screen,
                    (35, 105, 155),
                    False,
                    points,
                    8
                )

                pygame.draw.lines(
                    screen,
                    (75, 185, 235),
                    False,
                    points,
                    4
                )

                if index in (0, 2, 4):
                    pygame.draw.lines(
                        screen,
                        (185, 240, 255),
                        False,
                        points,
                        2
                    )

            pygame.draw.line(
                screen,
                (130, 220, 255),
                (center_x - 35, center_y),
                (center_x + 35, center_y),
                2
            )

            for particle in range(7):
                progress = particle / 6
                y = round(top_y + progress * height)

                x = round(
                    center_x + math.sin(progress * math.pi * 3 + phase) * 9
                )

                pygame.draw.circle(
                    screen,
                    (190, 240, 255),
                    (x, y),
                    3
                )
    def start_rotation_attack(self):
        self.state = "rotation_warning"
        self.state_timer = self.data["rotation_warning"]

        self.rotation_angle = 0
        self.rotation_hit_player = False
        self.blades.clear()

    def draw_slipstream(self, screen, camera):
        boss_rect = camera.apply(self.rect)
        center = boss_rect.center

        pygame.draw.circle(
            screen,
            (35, 65, 85),
            center, 
            76
        )

        pygame.draw.circle(
            screen,
            (105, 155, 175),
            center,
            68,
            8
        )

        pygame.draw.circle(
            screen,
            (55, 105, 130),
            center,
            48
        )

        for i in range(6):
            angle = math.radians(
                self.rotation_angle + i * 60
            )

            start_x = center[0] + math.cos(angle) * 12
            start_y = center[1] + math.sin(angle) * 12

            end_x = center[0] + math.cos(angle + 0.5) * 43
            end_y = center[1] + math.sin(angle + 0.5) * 43

            pygame.draw.line(
                screen,
                (120, 205, 255),
                (int(start_x), int(start_y)),
                (int(end_x), int(end_y)),
                10
            )

        pygame.draw.circle(
            screen,
            (30, 65, 85),
            center,
            17
        )

        pygame.draw.circle(
            screen,
            (175, 225, 235),
            center,
            8
        )

        for i in range(4):
            angle = math.radians(i * 90 + 45)

            light_x = center[0] + math.cos(angle) * 58
            light_y = center[1] + math.sin(angle) * 58

            light_color = (255, 185, 65)

            if self.state in ("rush", "rotation"):
                light_color = (255, 75, 65)

            pygame.draw.circle(
                screen,
                light_color,
                (int(light_x), int(light_y)),
                5
            )

    
    def draw(self, screen, camera):
            if self.boss_id == "boss_4":
                self.draw_updraft(screen, camera)
                return

            if self.boss_id == "boss_5":
                self.draw_slipstream(screen, camera)
                self.draw_shockwaves(screen, camera)
                self.draw_blades(screen, camera)

                if self.state in ("rotation_warning", "rotation"):
                    self.draw_rotation_effect(screen, camera)

                return
                
            screen_rect = camera.apply(self.rect)

            color = self.data["color"]

            if self.hit_flash_timer > 0:
                color = (255, 255, 255)

            if self.boss_id == "boss_6":
                self.draw_tempest(screen, camera)
                return

            pygame.draw.ellipse(
                screen,
                color,
                screen_rect
            )

            pygame.draw.ellipse(
                screen,
                (30, 30, 30),
                screen_rect,
                4
            )

        