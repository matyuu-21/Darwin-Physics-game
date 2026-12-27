import pygame, settings, math, random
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

        #b3
        self.boss3_phase = 1
        self.boss3_attack_index = 0

        self.hover_timer = 0
        self.hover_base_y = self.rect.y

        self.lunge_target_x = 0
        self.lunge_distance = 0
        self.lunge_hit = False

        self.wave_x = 0
        self.wave_y = 0
        self.wave_direction = 1
        self.wave_active = False
        self.wave_hit = False

        self.wave_pulses_remaining = 0
        self.wave_gap_timer = 0

        #b3p2
        self.asymptote_zones = []
        self.asymptote_timer = 0
        self.asymptote_hit = False

        self.combined_attack_active = False

        self.slash_timer = 0
        self.slash_count = 0
        self.slash_projectiles = []
        self.slash_points = []
        self.slash_progress = 0
        self.slash_hit = False
        self.slash_gap_timer = 0

        #b4
        self.attack_direction = 1
        self.attack_timer = 0

        self.hover_base_x = self.rect.x
        self.hover_base_y = self.rect.y
        self.hover_timer = 0

        self.updraft_columns = []
        self.updraft_cycle = 0

        self.wind_blade_rect = pygame.Rect(0, 0, 100, 38)
        self.wind_blade_hit = False

        #b5
        self.rotation_angle = 0

        self.rush_speed = 0
        self.rush_direction = 1
        self.rush_hit_player = False

        self.shockwaves = []
        self.deceleration_direction = 1
        self.blades = []

        self.defeat_sink_y = None
        self.defeat_sink_speed = 100
        self.defeat_floor_y = None

        #boss 6
        self.lightning_x = 0
        self.lightning_floor_y = 0
        self.lightning_hit_player = False
        self.lightning_rect = pygame.Rect(0, 0, 0, 0)

        self.tempest_target_x = self.rect.x
        self.tempest_target_y = self.rect.y
        self.tempest_move_timer = 0

        self.chain_remaining = 0

        self.thunder_wave_rect = pygame.Rect(0, 0, 0, 0)
        self.thunder_wave_hit = False

        self.thunder_wave_segments = []
        self.tempest_effect_timer = 0

        self.surge_direction = 1

        self.wind_timer = 0
        self.wind_cooldown = 0
        self.wind_direction = 1

        self.charged_clouds = []
        self.cloud_spawn_timer = 0

        self.tempest_final_phase = False
        self.apocalypse_active = False

        self.tempest_defeat_elapsed = 0

    def start_entrance(self):
        if self.state == "dormant":
            self.state = "entering"
            self.state_timer = settings.boss_entrance_time

    def update_entrance(self, dt):
        self.state_timer -= dt

        if self.state_timer <= 0:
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

    def start_slash(self, player):
        if self.state != "slash_gap":
            self.slash_count = 0

        self.slash_progress = 0
        self.slash_hit = False
        self.slash_projectiles = []

        start_x = self.rect.centerx
        start_y = self.rect.centery

        end_x = player.rect.centerx
        end_y = player.rect.centery

        self.slash_points = []

        for i in range(21):
            t = i / 20

            x = start_x + (end_x - start_x) * t

            y = (
                start_y + (end_y - start_y) * t
                - 100 * 4 * t * (1 - t)
            )

            self.slash_points.append((x, y))

        self.state = "slash_warning"
        self.state_timer = self.data["slash_warning"]
    
    def update(self, dt, player, tilemap, projectile_manager=None):
        self.hit_flash_timer = max(
            0, self.hit_flash_timer - dt
        )

        if self.state == "entering":
            self.update_entrance(dt)
            return
        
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

            if self.boss_id == "boss_6":
                self.tempest_defeat_elapsed  += dt

            if self.state_timer <= 0:
                self.finished = True

            return

        if self.boss_id == "boss_4":
            self.update_updraft(dt, player, projectile_manager, tilemap)
            return

        if self.boss_id == "boss_6":
            self.update_tempest(dt, player, tilemap)
            return

        if self.state == "idle":

            if self.base_boss_id == "boss_3":
                self.move_boss3(dt, player)
                self.state_timer -= dt

                if self.state_timer <= 0:
                    attacks = [
                        "wave_warning",
                        "asymptote_warning",
                        "lunge_warning"
                    ]

                    attack = attacks[self.boss3_attack_index]

                    self.boss3_attack_index += 1

                    if self.boss3_attack_index >= len(attacks):
                        self.boss3_attack_index = 0

                    self.state = attack

                    if attack == "wave_warning":
                        self.state_timer = self.data["wave_warning"]

                        self.combined_attack_active = (
                            self.boss3_phase == 2
                        )

                        if self.combined_attack_active:
                            self.asymptote_zones = []
                            self.asymptote_hit = False

                            zone_count = self.data["asymptote_count"]
                            zone_width = self.data["asymptote_width"]

                            room_width = self.room_right - self.room_left

                            for i in range(zone_count):
                                zone_x = self.room_left + (
                                    room_width * (i + 1) / (zone_count + 1)
                                )

                                zone = pygame.Rect(
                                    round(zone_x - zone_width / 2),
                                    0, zone_width, tilemap.height_px
                                )

                                self.asymptote_zones.append(zone)

                    elif attack == "asymptote_warning":
                        self.state_timer = self.data["asymptote_warning"]

                        self.asymptote_zones = []
                        self.asymptote_hit = False

                        zone_count = self.data["asymptote_count"]
                        zone_width = self.data["asymptote_width"]
                        room_width = self.room_right  - self.room_left

                        for i in range(zone_count):
                            zone_x = self.room_left + (
                                room_width * (i + 1)/ (zone_count + 1)
                            )                            

                            zone = pygame.Rect(
                                round(zone_x - zone_width / 2),
                                0, zone_width, tilemap.height_px
                            )

                            self.asymptote_zones.append(zone)

                    elif attack == "lunge_warning":
                        self.state_timer = self.data["lunge_warning"]
                        self.lunge_target_x = player.rect.centerx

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

        if self.state == "phase_shift":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "recover"
                self.state_timer = self.data["recover_time"]

            return

        if (
            self.combined_attack_active
            and self.state in ("wave", "wave_gap")
            and not self.asymptote_hit
        ):
            for zone in self.asymptote_zones:
                if zone.colliderect(player.rect):
                    player.take_hit(zone.centerx)
                    self.asymptote_hit = True
                    break

        if self.state == "wave_warning":
            self.state_timer -= dt

            if self.state_timer <= 0:
                if self.boss3_phase == 2:
                    self.wave_pulses_remaining = 2
                else:
                    self.wave_pulses_remaining = 1
                    
                self.wave_active = True
                self.wave_hit = False

                self.wave_direction = (
                    1 if player.rect.centerx > self.rect.centerx else -1
                )

                self.wave_x = self.rect.centerx
                self.wave_y = self.rect.bottom - self.data["wave_height"]

                self.state = "wave"

            return

        if self.state == "wave_gap":
            self.wave_gap_timer -= dt

            if self.wave_gap_timer <= 0:
                self.wave_x = self.rect.centerx
                self.wave_y = self.rect.bottom - self.data["wave_height"]

                self.wave_hit = False
                self.wave_active = True

                self.state = "wave"

            return

        if self.state == "wave":
            wave_speed = self.data["wave_speed"]

            if self.boss3_phase == 2:
                wave_speed *= 1.25

            self.wave_x += self.wave_direction * wave_speed * dt

            wave_rect = pygame.Rect(
                round(self.wave_x - self.data["wave_width"] / 2),
                round(self.wave_y),
                self.data["wave_width"],
                self.data["wave_height"] * (1.4 if self.boss3_phase == 2 else 1)
            )

            if wave_rect.colliderect(player.rect) and not self.wave_hit:
                player.take_hit(self.wave_x)
                self.wave_hit = True

            wave_left = self.wave_x - self.data["wave_width"] / 2
            wave_right = self.wave_x + self.data["wave_width"] / 2

            if (
                wave_right < self.room_left
                or wave_left > self.room_right
            ):  
                self.wave_active = False
                self.wave_pulses_remaining -= 1

                if self.wave_pulses_remaining > 0:
                    self.wave_gap_timer = self.data["wave_gap"]
                    self.state = "wave_gap"
                else:
                    self.combined_attack_active = False
                    self.asymptote_zones = []
                    
                    self.state = "recover"
                    self.state_timer = self.data["recover_time"]

            return

        if self.state == "asymptote_warning":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "asymptote"
                self.asymptote_timer = self.data["asymptote_duration"]

            return

        if self.state == "asymptote":
            self.asymptote_timer -= dt

            if not self.asymptote_hit:
                for zone in self.asymptote_zones:
                    if zone.colliderect(player.rect):
                        player.take_hit(zone.centerx)
                        self.asymptote_hit = True
                        break

            if self.asymptote_timer <= 0:
                self.asymptote_zones = []
                self.state = "recover"
                self.state_timer = self.data["recover_time"]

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

    def get_weak_point_rect(self):
        weak_point = pygame.Rect(0, 0, 72, 52)
        
        weak_point.center = (
            self.rect.centerx,
            self.rect.bottom - 34
        )
        
        return weak_point
    
    def get_boss6_core_rect(self):
        core = pygame.Rect(0, 0, 48, 48)
        
        core.center = (
            self.rect.centerx,
            self.rect.centery + 18
        )
        
        return core
    
    def get_boss5_core_rect(self):
        core = pygame.Rect(0, 0, 50, 50)
        core.center = self.rect.center
        return core
    
    def get_boss4_core_rect(self):
        core = pygame.Rect(0, 0, 44, 44)
        core.center = self.rect.center
        return core
    
    def take_damage(self, amount):
        if self.state in ("dormant", "entering", "dead") or amount <= 0:
            return

        if self.boss_id == "boss_4" and self.state != "recover":
            return
        
        if self.boss_id == "boss_5" and self.state != "stunned":
            return
        
        if self.boss_id == "boss_6" and self.state != "recover":
            return
        
        if self.base_boss_id == "boss_3" and self.state != "recover":
            return

        damage = amount

        if self.state in ("recover", "stunned"):
            damage *= self.data["recover_damage_mult"]

        self.health = max(0, self.health - damage)
        self.hit_flash_timer = settings.boss_hit_flash

        if (
            self.base_boss_id == "boss_3"
            and self.boss3_phase == 1
            and self.health <= self.data["phase_two_health"]
        ):
            self.boss3_phase  = 2

            self.data["hover_amp"] = self.data["phase_two_hover_amp"]
            self.data["hover_speed"] = self.data["phase_two_hover_speed"]

            self.state = "phase_shift"
            self.state_timer = self.data["phase_shift_warning"]

            self.wave_active = False
            self.wave_pulses_remaining = 0
            self.wave_gap_timer = 0
            self.wave_hit = False
            self.asymptote_zones = []
            self.combined_attack_active = False

        if self.health <= 0:
            self.state = "dead"
            self.state_timer = settings.boss_defeat_time

            self.defeat_sink_y = self.pos.y + 150
            self.defeat_sink_speed = 180

            if self.boss_id == "boss_5":
                self.pos.y = float(self.rect.y)
                self.defeat_sink_y = self.pos.y + 150
                self.defeat_sink_speed = 180
            elif self.boss_id == "boss_6":
                self.tempest_defeat_elapsed = 0

                self.charged_clouds.clear()
                self.chain_remaining = 0
                self.wind_timer = 0
                self.wind_cooldown = 999
                self.apocalypse_active = False
    
    def hurts_player(self):
        if self.boss_id == "boss_4":
            return self.state != "recover"

        if self.base_boss_id == "boss_3":
            return self.state in ("idle", "lunge")

        if "slash_speed" in self.data:
            return self.state == "idle"

        return self.state in ("idle", "telegraph", "charge")
    
    def update_updraft(self, dt, player, projectile_manager=None, tilemap=None):
        player.wind_speed_limit = (
            850 if self.state == "wind_blast" else None
        )

        if self.state == "dead":
            if self.defeat_sink_y is None:
                self.defeat_sink_y = self.pos.y + 150

            if self.defeat_floor_y is None:
                probe_rect = pygame.Rect(
                    self.rect.left,
                    self.rect.bottom,
                    self.rect.width,
                    settings.tile * 8
                )

                floor_tiles = [
                    tile for tile in tilemap.get_solid_tiles(probe_rect)
                    if tile.top >= self.rect.bottom
                    and tile.left < self.rect.right
                    and tile.right > self.rect.left
                ]

                if floor_tiles:
                    self.defeat_floor_y = min(
                        tile.top for tile in floor_tiles
                    )

            self.pos.y += self.defeat_sink_speed * dt
            self.rect.y = round(self.pos.y)

            if self.pos.y >= self.defeat_sink_y:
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

                self.wind_blade_y = player.rect.centery

                blade_x = (
                    self.room_left
                    if self.attack_direction > 0
                    else self.room_right - self.wind_blade_rect.width
                )

                self.wind_blade_rect.topleft = (
                    blade_x,
                    round(self.wind_blade_y - self.wind_blade_rect.height / 2)
                )

                self.wind_blade_hit = False
                self.state = "wind_blade_warning"
                self.state_timer = self.data["wind_blade_warning"]

            return

        if self.state == "wind_blade_warning":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "wind_blade"

            return

        if self.state == "wind_blade":
            self.wind_blade_rect.x += round(
                self.attack_direction
                * self.data["wind_blade_speed"] * dt
            )

            if (
                not self.wind_blade_hit
                and self.wind_blade_rect.colliderect(player.rect)
            ):
                player.take_hit(self.rect.centerx)
                self.wind_blade_hit = True

            if (
                self.wind_blade_rect.right < self.room_left
                or self.wind_blade_rect.left > self.room_right
            ):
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

    def spawn_charged_cloud(self, tilemap):
        cloud_x = random.randint(
            self.room_left + 60,
            self.room_right - 60
        )

        cloud_y = random.randint(
            100, max(100, tilemap.height_px - 180)
        )

        cloud = {
            "rect": pygame.Rect(cloud_x, cloud_y, 110, 65),
            "timer": 2.8,
            "warning": 0.9,
            "hit": False
        }

        self.charged_clouds.append(cloud)

    def update_charged_clouds(self, dt, player):
        for cloud in self.charged_clouds[:]:
            cloud["timer"] -= dt

            if cloud["timer"] <= 0:
                self.charged_clouds.remove(cloud)
                continue

            if cloud["warning"] > 0:
                cloud["warning"] -= dt
                continue

            if (
                not cloud["hit"]
                and cloud["rect"].colliderect(player.rect)
            ):
                player.take_hit(self.rect.centerx)
                cloud["hit"] = True

    def draw_updraft(self, screen, camera):
        screen_rect = camera.apply(self.rect)
        center = screen_rect.center

        screen_height = screen.get_height()

        left = round(self.room_left - camera.x)
        right = round(self.room_right - camera.x)
        room_width = max(1, right - left)

        t = self.hover_timer

        if self.state == "dead":
            duration = max(0.01, settings.boss_defeat_time)
            progress = 1 - (self.state_timer / duration)
            progress = max(0, min(1, progress))

            effect = pygame.Surface(
                screen.get_size(),
                pygame.SRCALPHA
            )

            alpha = round(255 * (1 - progress))
            collapse = max(0, 1 - progress)

            for i in range(30):
                angle = (
                    i * math.pi * 2 / 30
                    + progress * math.pi * 8
                )

                distance = 125 * collapse

                x = center[0] + math.cos(angle) * distance
                y = center[1] + math.sin(angle) * distance * 0.65

                size = max(1, round(6 * collapse))

                pygame.draw.circle(
                    effect,
                    (100, 240, 170, alpha),
                    (round(x), round(y)), size
                )

            for i in range(3):
                ring_progress = min(
                    1, progress + i * 0.12
                )

                radius = max(
                    2, round(110 * (1 - ring_progress))
                )

                ring_alpha = round(
                    220 * (1 - ring_progress)
                )

                pygame.draw.ellipse(
                    effect,
                    (100, 255, 195, ring_alpha),
                    (
                        center[0] - radius,
                        center[1] - radius // 2,
                        radius * 2,
                        radius
                    ),
                    3
                )

            core_radius = max(
                1, round(30 * collapse)
            )

            pygame.draw.circle(
                effect,
                (45, 180, 125, alpha),
                center,
                core_radius + 8
            )

            pygame.draw.circle(
                effect,
                (190, 255, 210, alpha),
                center,
                core_radius
            )

            if progress > 0.88:
                burst_progress = (progress - 0.88) / 0.12

                burst_radius = round(
                    burst_progress * 135
                )

                burst_alpha = round(
                    220 * (1 - burst_progress)
                )

                pygame.draw.ellipse(
                    effect,
                    (170, 255, 210, burst_alpha),
                    (
                        center[0] - burst_radius,
                        center[1] - burst_radius // 2,
                        burst_radius * 2,
                        burst_radius
                    ),
                    4
                )

            screen.blit(effect, (0, 0))
            return

        if self.state in ("wind_warning", "wind_blast"):
            warning = self.state == "wind_warning"

            if warning:
                wind_color = (180, 225, 170)
                bright_color = (240, 255, 205)
                line_width = 2
            else:
                wind_color = (75, 220, 190)
                bright_color = (190, 255, 205)
                line_width = 4

            pulse = 0.5 + abs(math.sin(t * 8)) * 0.5

            for i in range(7):
                y = center[1] - 65 + i * 21

                pygame.draw.line(
                    screen,
                    wind_color,
                    (left, y),
                    (right, y),
                    line_width
                )

                if not warning:
                    pygame.draw.line(
                        screen,
                        bright_color,
                        (left, y + 5),
                        (right, y + 5),
                        1
                    )

            streak_count = 18 if not warning else 10

            for i in range(streak_count):

                y = 85 + i * 43

                travel = (
                    t * (650 if not warning else 230)
                    + i * 127
                ) % (room_width + 180)

                if self.attack_direction > 0:
                    x = left - 90 + travel
                else:
                    x = right + 90 - travel

                length = 45 + (i % 4) * 22
                end_x = x + self.attack_direction * length

                pygame.draw.line(
                    screen,
                    wind_color,
                    (round(x), y),
                    (round(end_x), y - 8),
                    3
                )

                pygame.draw.line(
                    screen,
                    bright_color,
                    (round(x + self.attack_direction * 8), y -3),
                    (round(end_x - self.attack_direction * 5), y - 11),
                    1
                )

                arrow_x = round(end_x)

                points = [
                    (arrow_x, y - 8),
                    (arrow_x - self.attack_direction * 12, y - 16),
                    (arrow_x - self.attack_direction * 12, y)
                ]

                pygame.draw.lines(
                    screen, bright_color,
                    False, points, 2
                )

            if warning:
                radius = round(85 + pulse * 12)

                pygame.draw.circle(
                    screen, (190, 245, 185),
                    center, radius, 3
                )

            else:
                for i in range(3):
                    radius = round(
                        75 + ((t * 110 + i * 45) % 100)
                    )

                    pygame.draw.circle(
                        screen,
                        (100, 255, 220),
                        center, radius, 2
                    )

        if self.state in ("updraft_warning", "updraft"):
            half_width = self.data["updraft_width"] // 2
            warning = self.state == "updraft_warning"

            for column_x in self.updraft_columns:
                screen_x = round(column_x - camera.x)

                if warning:
                    color = (180, 220, 180)
                    bright_color = (235, 255, 190)
                else:
                    color = (65, 220, 165)
                    bright_color = (195, 255, 235)

                column_rect = pygame.Rect(
                    screen_x - half_width,
                    0, 
                    self.data["updraft_width"],
                    screen_height
                )

                column_surface = pygame.Surface(
                    column_rect.size,
                    pygame.SRCALPHA
                )

                alpha = 28 if not warning else 12

                pygame.draw.rect(
                    column_surface,
                    (75, 240, 180, alpha),
                    column_surface.get_rect()
                )

                screen.blit(
                    column_surface,
                    column_rect.topleft
                )

                pygame.draw.rect(
                    screen,
                    color,
                    column_rect,
                    3
                )

                stream_count = 7

                for i in range(stream_count):
                    x = screen_x - half_width + 18 + i * 25

                    travel = (t * 260 + i * 83) % (
                        screen_height + 100
                    )

                    y = screen_height - travel

                    if warning:
                        y = screen_height - (i * 100)

                    if -60 <= y <= screen_height + 30:
                        pygame.draw.line(
                            screen,
                            bright_color,
                            (x, round(y)),
                            (x + 8, round(y - 38)),
                            3
                        )

                        pygame.draw.line(
                            screen,
                            (240, 255, 255),
                            (x + 3, round(y - 10)),
                            (x + 9, round(y - 30)),
                            1
                        )

                pulse = 0.5 + abs(math.sin(t * 9) * 0.5)

                ground_y = screen_height - 35

                pygame.draw.ellipse(
                    screen,
                    bright_color,
                    (
                        screen_x - round(half_width * pulse),
                        ground_y - 8,
                        round(self.data["updraft_width"] * pulse),
                        16
                    ),
                    3
                )

                if not warning:
                    for i in range(3):
                        offset = (t * 130 + i * 35) % 100

                        pygame.draw.circle(
                            screen,
                            bright_color,
                        (
                            screen_x + round(math.sin(t * 5 + i) * 35),
                            screen_height - round(offset)
                        ),
                        4
                        )

        if self.state in ("wind_blade_warning", "wind_blade"):
            warning = self.state == "wind_blade_warning"

            blade_y = round(
                self.wind_blade_rect.centery - camera.y
            )

            if warning:
                for x in range(left, right, 70):
                    pygame.draw.line(
                        screen,
                        (255, 225, 130),
                        (x, blade_y),
                        (min(x + 35, right), blade_y), 4
                    )
            else:
                blade_rect = camera.apply(self.wind_blade_rect)

                points = [
                    (blade_rect.left, blade_rect.centery),
                    (blade_rect.centerx, blade_rect.top),
                    (blade_rect.right, blade_rect.centery),
                    (blade_rect.centerx, blade_rect.bottom)
                ]

                pygame.draw.polygon(
                    screen, (85, 235, 205), points
                )

                pygame.draw.polygon(
                    screen, (220, 255, 245), points, 3
                )

                pygame.draw.line(
                    screen,
                    (255, 255, 255),
                    blade_rect.midleft,
                    blade_rect.midright, 3
                )

        boss_color = self.data["color"]
        body_color = boss_color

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
            screen, body_color, center, radius
        )

        pygame.draw.circle(
            screen, (25, 85, 65), center, radius, 4
        )

        shade_rect = pygame.Rect(
            center[0] - 35, 
            center[1] + 5,
            70, 30
        )

        pygame.draw.ellipse(screen, (45, 135, 95), shade_rect)

        pygame.draw.ellipse(
            screen,
            (175, 245, 190),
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
                    18, 12
                ),
                math.pi,
                math.pi * 2,
                2,
            )

        eye_y = center[1] - 9
        eye_spacing = 15

        for eye_offset in (-eye_spacing, eye_spacing):
            eye_x = center[0] + eye_offset

            pygame.draw.circle(
                screen,
                (245, 255, 245),
                (eye_x, eye_y),
                9
            )

            pygame.draw.circle(
                screen, 
                (20, 45, 35),
                (
                    eye_x + self.facing * 3,
                    eye_y
                ),
                4
            )

        if self.state == "recover":
            core_rect = camera.apply(self.get_boss4_core_rect())
            core_center = core_rect.center
            
            pulse = abs(math.sin(self.hover_timer * 9))
            radius = round(18 + pulse * 5)
            
            pygame.draw.circle(
                screen,
                (255, 235, 120),
                core_center,
                34, 4
            )
            
            pygame.draw.circle(
                screen,
                (255, 210, 90),
                core_center,
                radius
            )
            
            pygame.draw.circle(
                screen,
                (255, 255, 255),
                core_center,
                9
            )
            
            font = pygame.font.Font(None, 24)
            label = font.render(
                "WIND CORE EXPOSED",
                True,
                (255, 235, 140)
            )
            
            screen.blit(
                label,
                (
                    core_center[0] - label.get_width() // 2,
                    core_rect.top - 28
                )
            )

    def draw_rotation_effect(self, screen, camera):
        center = camera.apply(self.rect).center
        time = self.rotation_angle

        if self.state == "rotation_warning":
            progress = 1 - (
                self.state_timer / self.data["rotation_warning"]
            )
            progress = max(0, min(1, progress))

            radius = round(self.data["sweep_radius"] * (0.65 + progress + 0.35))
            pulse = round(5 + math.sin(time * 0.08) * 4)

            pygame.draw.circle(
                screen, (255, 155, 65), center, radius, 3
            )

            pygame.draw.circle(
                screen, (255, 220, 130),
                center, max(5, radius - pulse), 2
            )

            for i in range(8):
                angle = math.radians(i * 45 + time * 0.2)
                inner = radius - 12
                outer = radius + 8

                start = (
                    round(center[0] + math.cos(angle) * inner),
                    round(center[1] + math.sin(angle) * inner)
                )

                end = (
                    round(center[0] + math.cos(angle) * outer),
                    round(center[1] + math.sin(angle) * outer)
                )

                pygame.draw.line(
                    screen, (255, 205, 105), start, end, 3
                )

        blade_length = 105

        for i in range(4):
            angle = math.radians(time + i * 90)

            end_x = center[0] + math.cos(angle) * blade_length
            end_y = center[1] + math.sin(angle) * blade_length

            mid_x = center[0] + math.cos(angle + 0.18) * 48
            mid_y = center[1] + math.sin(angle + 0.18) * 48

            pygame.draw.line(
                screen, (35, 85, 115),
                center,
                (round(end_x), round(end_y)),
                22
            )

            pygame.draw.line(
                screen, (100, 210, 235),
                center, (round(mid_x), round(mid_y)),
                12
            )

            pygame.draw.line(
                screen, (190, 240, 250),
                (round(mid_x), round(mid_y)),
                (round(end_x), round(end_y)),
                5
            )

        for i in range(2):
            ring_angle = math.radians(time * (0.7 if i == 0 else -0.9))
            ring_width = 82 + i * 22
            ring_height = 28 + i * 12

            ring = pygame.Rect(
                center[0] - ring_width,
                center[1] - ring_height,
                ring_width * 2,
                ring_height * 2
            )

            pygame.draw.ellipse(
                screen,
                (65, 166, 195),
                ring, 3
            )

            for side in range(4):
                angle = ring_angle + side * math.pi / 2
                x = center[0] + math.cos(angle) * ring_width
                y = center[1] + math.sin(angle) * ring_height

                pygame.draw.circle(
                    screen,
                    (190, 245, 255),
                    (round(x), round(y)),
                    5
                )

        pygame.draw.circle(
            screen, (30, 65, 85), center, 28
        )

        pygame.draw.circle(
            screen, (175, 225, 240), center, 15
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

            if self.defeat_floor_y is None:
                probe_rect = pygame.Rect(
                    self.rect.left,
                    self.rect.bottom,
                    self.rect.width,
                    settings.tile * 8
                )

                floor_tiles = [
                    tile for tile in tilemap.get_solid_tiles(probe_rect)
                    if tile.top >= self.rect.bottom
                    and tile.left < self.rect.right
                    and tile.right > self.rect.left
                ]

                if floor_tiles:
                    self.defeat_floor_y = min(
                        tile.top for tile in floor_tiles
                    )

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
                player.take_hit(wave["x"])
                wave["hit_player"] = True

            if (
                wave["x"] < self.room_left
                or wave["x"] > self.room_right
            ):
                self.shockwaves.remove(wave)

        if self.state == "stunned":
            self.state_timer -= dt
            
            if self.state_timer <= 0:
                self.state = "idle"
                self.state_timer = self.data["idle_time"]
            
            return
        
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

            if hit_wall:
                self.state = "stunned"
                self.state_timer = self.data["stun_time"]
                self.rush_speed = 0
                self.blades.clear()
            
            elif self.state_timer <= 0:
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
        self.tempest_effect_timer += dt
        self.hover_timer += dt
        self.tempest_move_timer -= dt

        if (
            not self.tempest_final_phase
            and self.health <= self.max_health * 0.4
        ):
            self.tempest_final_phase = True

            self.state = "idle"
            self.state_timer = 0.4

            self.charged_clouds.clear()

            self.wind_cooldown = 0

        if self.tempest_move_timer <= 0:
            self.tempest_target_x = random.randint(
                self.room_left + 30,
                self.room_right - self.rect.width - 30
            )

            min_y = 60
            max_y = max(
                min_y, 
                tilemap.height_px - self.rect.height - 100
            )

            self.tempest_target_y = random.randint(min_y, max_y)

            if self.tempest_final_phase:
                self.tempest_move_timer = random.uniform(0.4, 0.8)
            else:
                self.tempest_move_timer = random.uniform(0.8, 1.4)

        move_multiplier = 1.7 if self.tempest_final_phase else 1

        move_speed = min(
            1, 2.5 * move_multiplier * dt
        )

        self.rect.x += round(
            (self.tempest_target_x - self.rect.x) * move_speed
        )

        self.rect.y += round(
            (self.tempest_target_y - self.rect.y) * move_speed
        )

        self.rect.left = max(self.room_left, self.rect.left)
        self.rect.right = min(self.room_right, self.rect.right)

        self.pos.update(self.rect.topleft)

        self.facing = (
            -1 if player.rect.centerx < self.rect.centerx else 1
        )

        self.update_charged_clouds(dt, player)

        self.cloud_spawn_timer -= dt

        if self.cloud_spawn_timer <= 0:
            if len(self.charged_clouds) < 3:
                self.spawn_charged_cloud(tilemap)

            self.cloud_spawn_timer = random.uniform(2.5, 3.5)

        self.wind_cooldown -= dt

        if self.wind_timer > 0:
            self.wind_timer -= dt

            wind_force = 340 if self.tempest_final_phase else 220

            player.vel.x += self.wind_direction * wind_force * dt

            player.vel.x = max(
                -settings.max_run,
                min(settings.max_run, player.vel.x)
            )

        elif self.wind_cooldown <= 0:
            self.wind_direction = random.choice([-1, 1])
            self.wind_timer = random.uniform(0.8, 1.3)

            if self.tempest_final_phase:
                self.wind_cooldown = random.uniform(0.8, 1.5)
            else:
                self.wind_cooldown = random.uniform(1.5, 2.5)

        if self.state == "idle":
            self.state_timer -= dt

            if self.state_timer <= 0:

                if self.tempest_final_phase:
                    attack = random.choice([
                        "lightning",
                        "chain",
                        "pulse",
                        "surge",
                        "clouds",
                        "apocalypse"
                    ])
                else:
                    attack = random.choice([
                        "lightning",
                        "chain",
                        "pulse",
                        "surge",
                        "clouds"
                    ])

                if attack == "lightning":
                    self.chain_remaining = 0
                    self.start_tempest_lightning(player, tilemap)

                elif attack == "chain":
                    self.chain_remaining = 2
                    self.start_tempest_lightning(player, tilemap)

                elif attack == "pulse":
                    self.state = "thunder_warning"
                    self.state_timer = 0.9

                    self.thunder_wave_rect = pygame.Rect(
                        self.room_left,
                        player.rect.bottom - 35,
                        0, 35
                    )

                    self.thunder_wave_segments = []
                    self.thunder_wave_hit = False

                elif attack == "surge":
                    self.state = "surge_warning"
                    self.state_timer = 0.8

                    self.surge_direction = random.choice([-1, 1])

                elif attack == "clouds":
                    self.spawn_charged_cloud(tilemap)

                    self.state = "recover"
                    self.state_timer = self.data["recover_time"]

                elif attack == "apocalypse":
                    self.chain_remaining = 4
                    self.apocalypse_active = True

                    self.surge_direction = random.choice([-1, 1])

                    self.start_tempest_lightning(player, tilemap)

            return

        if self.state == "lightning_warning":

            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "lightning_hazard"
                self.state_timer = self.data["lightning_hazard_time"]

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

                if self.chain_remaining > 0:
                    self.chain_remaining -= 1
                    self.start_tempest_lightning(player, tilemap)

                elif self.apocalypse_active:
                    self.state = "surge_warning"
                    self.state_timer = 1.2

                else:
                    self.state = "recover"
                    self.state_timer = self.data["recover_time"]
            return

        if self.state == "thunder_warning":

            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "thunder_pulse"
                self.state_timer = 1

            return

        if self.state == "thunder_pulse":
            room_width = self.room_right - self.room_left

            self.thunder_wave_rect.width += (room_width + 100) * dt
            self.thunder_wave_segments = self.get_thunder_wave_segments()

            if not self.thunder_wave_hit:
                for segment in self.thunder_wave_segments:
                    if segment.colliderect(player.rect):
                        player.take_hit(self.rect.centerx)
                        self.thunder_wave_hit = True
                        break

            self.state_timer -= dt

            if self.state_timer <= 0:
                self.thunder_wave_segments.clear()

                if self.apocalypse_active:
                    self.apocalypse_active = False

                self.state = "recover"
                self.state_timer = self.data["recover_time"]

            return

        if self.state == "surge_warning":

            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "storm_surge"
                self.state_timer = 1.4

            return

        if self.state == "storm_surge":
            if player.rect.left < self.room_right and player.rect.right > self.room_left:

                player.vel.x += self.surge_direction * 350 * dt

                player.vel.x = max(
                    -settings.max_run,
                    min(settings.max_run, player.vel.x)
                )

            self.state_timer -= dt

            if self.state_timer <= 0:
                if self.apocalypse_active:
                    self.apocalypse_active = False
                
                self.state = "recover"
                self.state_timer = self.data["recover_time"]

            return

        if self.state == "recover":
            self.state_timer -= dt

            if self.state_timer <= 0:
                self.state = "idle"
                self.state_timer = random.uniform(
                    0.6,
                    self.data["idle_time"]
                )

            return

    def get_thunder_wave_segments(self):
        segments = []

        segment_width = 72
        gap_width = 84
        spacing = segment_width + gap_width

        wave_front = self.room_left + self.thunder_wave_rect.width

        x = self.room_left

        while x < wave_front and x < self.room_right:
            segment = pygame.Rect(
                round(x),
                self.thunder_wave_rect.y,
                segment_width,
                self.thunder_wave_rect.height
            )

            segments.append(segment)
            x += spacing

        return segments

    def start_tempest_lightning(self, player, tilemap):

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
        self.state_timer = self.data["lightning_warning"]

    def draw_tempest(self, screen, camera):
        screen_rect = camera.apply(self.rect)
        center = screen_rect.center

        cx, cy = center
        t = self.hover_timer

        body_color = (48, 48, 95)

        if self.hit_flash_timer > 0:
            body_color = (230, 245, 255)
        
        aura_radius = 78 + round(math.sin(t * 3) * 4)

        if self.tempest_final_phase:
            aura_color = (180, 65, 110)
        else:
            aura_color = (65, 95, 170)

        pygame.draw.circle(
            screen, aura_color, center, aura_radius, 3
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

        if self.tempest_final_phase:
            for i in range(4):
                angle = t * 4 + i * math.pi / 2

                x = cx + round(math.cos(angle) * 95)
                y = cy + round(math.sin(angle) * 75)

                pygame.draw.circle(
                    screen, 
                    (255, 100, 150),
                    (x, y),
                    5
                )

        if self.state == "recover":
                core_x = cx
                core_y = cy + 18
                
                pulse = abs(math.sin(t * 9))
                radius = round(27 + pulse * 6)
                
                pygame.draw.circle(
                    screen, (80, 160, 255),
                    (core_x, core_y), radius + 12, 3
                )
                
                pygame.draw.circle(
                    screen, (180, 225, 255),
                    (core_x, core_y), radius, 4
                )
                
                pygame.draw.circle(
                    screen, (255, 255, 255),
                    (core_x, core_y), 9
                )
                
                font = pygame.font.Font(None, 24)
                label = font.render(
                    "STORM CORE EXPOSED",
                    True, (190, 230, 255)
                )
                
                screen.blit(
                    label,
                    (
                        core_x - label.get_width() // 2,
                        core_y - 55
                    )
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

        if self.state == "lightning_hazard":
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

        if self.state == "thunder_warning":
            warning_rect = camera.apply(
                pygame.Rect(
                    self.room_left,
                    self.thunder_wave_rect.y,
                    self.room_right - self.room_left,
                    35
                )
            )

            pygame.draw.rect(
                screen, (255, 190, 60), warning_rect, 3
            )


        if self.state == "surge_warning":
            font = pygame.font.Font(None, 42)

            if self.apocalypse_active:
                warning_text = "APOCALYPSE!"
            else:
                warning_text = "STORM_SURGE!"

            warning = font.render(
                warning_text,
                True,
                (255, 220, 90)
            )

            screen.blit(
                warning,
                (
                    settings.screen_width // 2 - warning.get_width() // 2,
                    220
                )
            )

        if self.state == "storm_surge":
            for i in range(5):
                y = 300 + i * 55

                if self.surge_direction == 1:
                    start_x = 80
                    end_x = 220
                else:
                    start_x = settings.screen_width - 80
                    end_x = settings.screen_width - 220

                pygame.draw.line(
                    screen,
                    (120, 190, 255),
                    (start_x, y),
                    (end_x, y),
                    4
                )

        for cloud in self.charged_clouds:
            cloud_rect = camera.apply(cloud["rect"])

            if cloud["warning"] > 0:
                cloud_color = (150, 150, 180)
            else:
                cloud_color = (75, 150, 255)

            pygame.draw.ellipse(
                screen, 
                cloud_color,
                cloud_rect,
                2
            )

            if cloud["warning"] <= 0:
                center_x, center_y = cloud_rect.center

                pygame.draw.lines(
                    screen,
                    (245, 255, 255),
                    False,
                    [
                        (center_x, center_y - 18),
                        (center_x - 9, center_y),
                        (center_x + 5, center_y + 3),
                        (center_x - 3, center_y + 19)
                    ],
                    3
                )

        self.draw_tempest_effects(screen, camera)

    def draw_tempest_effects(self, screen, camera):
        t = self.tempest_effect_timer 

        room_left = round(self.room_left - camera.x)
        room_right = round(self.room_right - camera.x)
        room_width = max(1, room_right- room_left)

        screen_width = screen.get_width()
        screen_height = screen.get_height()

        rain_color = (105, 145, 205)

        if self.tempest_final_phase:
            rain_color = (155, 125, 210)

        rain_count = 65 if self.tempest_final_phase else 35

        for i in range(rain_count):
            x = (i * 83 + int(t * 260)) % (screen_width + 80) - 40
            y = (i * 137 + int(t * 620)) % (screen_height + 80) - 40

            pygame.draw.line(
                screen,
                rain_color,
                (x, y),
                (x - 9, y + 20),
                2
            )

        if self.wind_timer > 0:
            wind_color = (130, 205, 255)

            if self.tempest_final_phase:
                wind_color = (210, 145, 255)

            for i in range(17):
                y = 90 + i * 45

                travel = (t * 850 + i * 137) % (room_width + 220)

                if self.wind_direction > 0:
                    x = room_left - 110 + travel
                else:
                    x = room_right + 110 - travel

                length = 65 + (i % 3) * 30
                end_x = x + self.wind_direction * length

                points = [
                    (round(x), y),
                    (
                        round(x + self.wind_direction * 22),
                        y - 7
                    ),
                    (round(end_x), y)
                ]

                pygame.draw.lines(
                    screen,
                    wind_color,
                    False,
                    points, 3
                )

                pygame.draw.line(
                    screen,
                    (225, 245, 255),
                    (round(x), y + 4),
                    (round(end_x), y + 4),
                    1
                )

            for i in range(9):
                y = 130 + i * 75

                travel = (
                    t * 530 + i * 191
                ) % (room_width + 160)

                if self.wind_direction > 0:
                    x = room_left - 80 + travel
                else:
                    x = room_right + 80 - travel

                pygame.draw.line(
                    screen,
                    (185, 220, 255),
                    (round(x), y),
                    (
                        round(x + self.wind_direction * 42),
                        y - 9
                    ),
                    2
                )

        if self.state == "lightning_warning":
            x = round(self.lightning_x - camera.x)
            y = round(self.lightning_floor_y - camera.y)

            pulse = 0.5 + abs(math.sin(t * 14)) * 0.5
            radius = round(25 + pulse * 25)

            pygame.draw.ellipse(
                screen,
                (255, 205, 75),
                (x - radius, y - 9, radius * 2, 18), 3
            )

            pygame.draw.ellipse(
                screen,
                (255, 245, 180),
                (x - radius // 2, y - 4, radius, 8), 2
            )

            for i in range(5):
                offset = math.sin(t * 18 + i * 1.4) * 13

                points = [
                    (round(x + offset), 65),
                    (round(x - offset - 8), 100),
                    (round(x + offset + 7), 135),
                    (x, max(145, y - 15))
                ]

                pygame.draw.lines(
                    screen,
                    (105, 175, 255),
                    False,
                    points, 2
                )

            pygame.draw.circle(
                screen,
                (255, 255, 225),
                (x, y), 7
            )

        if self.state == "lightning_hazard":
            hazard = self.lightning_rect.move(
                -camera.x, -camera.y
            )

            pygame.draw.rect(
                screen,
                (65, 135, 255),
                hazard.inflate(22, 12), 3
            )

            pygame.draw.rect(
                screen,
                (100, 185, 255),
                hazard.inflate(22, 12),
                3
            )

            pygame.draw.rect(
                screen, (100, 185, 255), hazard
            )

            pygame.draw.rect(
                screen, (220, 245, 255), hazard, 2
            )

            for i in range(5):
                x = hazard.left + 8 + i * 15

                points = [
                    (x, hazard.bottom),
                    (x + 7, hazard.bottom - 24),
                    (x - 6, hazard.bottom - 47), 
                    (x + 8, hazard.top + 15)
                ]

                pygame.draw.lines(
                    screen,
                    (90, 165, 255),
                    False, points, 4
                )

                pygame.draw.lines(
                    screen, (240, 250, 255),
                    False, points, 2
                )

        if self.state == "thunder_warning":
            y = round(self.thunder_wave_rect.y - camera.y)

            segment_width = 72
            gap_width = 84
            spacing = segment_width + gap_width

            x = self.room_left

            while x < self.room_right:
                screen_x = round(x - camera.x)

                warning_rect = pygame.Rect(
                    screen_x, 
                    y, segment_width,
                    35,
                )

                pygame.draw.rect(
                    screen,
                    (255, 175, 65),
                    warning_rect, 3
                )

                pygame.draw.line(
                    screen,
                    (255, 235, 165),
                    (screen_x + 8, y + 17),
                    (screen_x + segment_width - 8, y + 17),
                    2
                )

                x += spacing

            gap_x = self.room_left + segment_width

            while gap_x < self.room_right:
                screen_x = round(gap_x - camera.x)

                pygame.draw.line(
                    screen,
                    (100, 220, 255),
                    (screen_x + 12, y + 17),
                    (screen_x + gap_width - 12, y + 17), 3
                )

                gap_x += spacing

        if self.state == "thunder_pulse":
            for segment in self.thunder_wave_segments:
                wave_rect = pygame.Rect(
                    round(segment.x - camera.x),
                    round(segment.y - camera.y),
                    segment.width, segment.height
                )

                pygame.draw.rect(
                    screen, (35, 100, 220),
                    wave_rect.inflate(16, 14),
                    2
                )

                pygame.draw.rect(
                    screen, (75, 165, 255), wave_rect.inflate(7, 7), 3
                )

                pygame.draw.rect(
                    screen, (155, 205, 255), wave_rect
                )

                pygame.draw.rect(
                    screen,
                    (240, 250, 255),
                    wave_rect, 2
                )

                points = []

                for i in range(7):
                    px = wave_rect.left + i * (
                        wave_rect.width / 6
                    )

                    py = wave_rect.center + math.sin(
                        t * 18 + i * 1.7
                    ) * 8 

                    points.append(
                        (round(px), round(py))
                    )

                pygame.draw.lines(
                    screen,
                    (255, 255, 255),
                    False,
                    points, 2
                )

                for i in range(3):
                    spark_x = wave_rect.left + (
                        (t * 90 + i * 29) % max(1, wave_rect.width)
                    )

                    spark_y = wave_rect.top - 5 - i * 4

                    pygame.draw.circle(
                        screen, (220, 245, 255),
                        (round(spark_x), round(spark_y)), 3
                    )

        if self.state in ("surge_warning", "storm_surge"):
            surge_color = (220, 105, 190)

            if self.state == "surge_warning":
                pulse = 0.5 + abs(math.sin(t * 10)) * 0.5

                for i in range(7):
                    y = 230 + i * 65

                    pygame.draw.line(
                        screen, surge_color,
                        (room_left, y),
                        (room_right, y),
                        max(1, round(1 + pulse * 3))
                    )

            else:
                for i in range(19):
                    y = 110 + i * 40

                    travel = (
                        t * 950 + i * 137
                    ) % (room_width + 250)

                    if self.surge_direction > 0:
                        x = room_left - 120 + travel
                    else:
                        x = room_right + 120 - travel

                    length = 100 + (i % 3) * 35
                    end_x = x + self.surge_direction * length

                    points = [
                        (round(x), y),
                        (round(x + self.surge_direction * 25),
                        y - 8),
                        (round(end_x), y)
                    ]

                    pygame.draw.lines(
                        screen, surge_color, False, points, 4
                    )

                    pygame.draw.line(
                        screen, 
                        (235, 245, 255),
                        (round(x), y + 4),
                        (round(end_x), y + 4), 1
                    )

        for cloud in self.charged_clouds:
            cloud_rect = camera.apply(cloud["rect"])
            cx, cy = cloud_rect.center

            cloud_color = (65, 105, 190)
            edge_color = (125, 210, 255)

            if cloud["warning"] > 0:
                cloud_color = (145, 155, 190)
                edge_color = (220, 225, 255)

            pygame.draw.ellipse(
                screen,
                (30, 40, 85),
                cloud_rect.inflate(12, 8)
            )

            pygame.draw.ellipse(
                screen,
                edge_color,
                cloud_rect, 3
            )

            for i in range(4):
                offset_x = -30 + i * 20

                pygame.draw.circle(
                    screen,
                    cloud_color,
                    (cx + offset_x, cy - 10),
                    18
                )

            pygame.draw.ellipse(
                screen, (190, 220, 255),
                (
                    cloud_rect.left + 18, cloud_rect.top + 10,
                    35, 10
                )
            )

            if cloud["warning"] <= 0:
                for i in range(3):
                    start_x = cx - 25 + i * 25
                    offset = math.sin(t * 14 + i) * 7

                    points = [
                        (start_x, cy + 5),
                        (round(start_x + offset), cy + 17),
                        (start_x - 7, cy + 27),
                        (start_x + 4, cy + 40)
                    ]

                    pygame.draw.lines(
                        screen,
                        (90, 180, 255),
                        False, points, 5
                    )

                    pygame.draw.lines(
                        screen,
                        (245, 255, 255),
                        False, points, 2
                    )

        if self.apocalypse_active:
            overlay = pygame.Surface(
                screen.get_size(),
                pygame.SRCALPHA
            )

            pulse = 18 + round(abs(math.sin(t * 5)) * 18)

            overlay.fill((85, 25, 85, pulse))
            screen.blit(overlay, (0, 0))

            border = pygame.Rect(
                room_left, 
                0,
                room_width,
                screen_height
            )

            pygame.draw.rect(
                screen,
                (210, 100, 190),
                border,
                4
            )

    def draw_tempest_defeat(self, screen, camera):

        duration = max(0.01, settings.boss_defeat_time)
        
        progress = self.tempest_defeat_elapsed / duration
        progress = max(0, min(1, progress))
        
        screen_rect = camera.apply(self.rect)
        center_x, center_y = screen_rect.center
        
        overlay = pygame.Surface(
            screen.get_size(),
            pygame.SRCALPHA
        )
        
        collapse = max(0, 1 - progress) ** 1.5
        alpha = round(255 * (1 - progress) ** 1.2)
        
        cloud_parts = [
            (-48, 5, 37),
            (-30, -24, 38),
            (5, -35, 43),
            (42, -20, 38),
            (20, 24, 42),
            (-25, 22, 42)
        ]
        
        rotation = progress * math.pi * 5
        
        for i, (offset_x, offset_y, radius) in enumerate(cloud_parts):
            angle = rotation + i * math.pi / 3
            
            distance = math.sqrt(
                offset_x * offset_x + offset_y * offset_y
            )
            
            original_angle = math.atan2(offset_y, offset_x)
            angle += original_angle
            
            current_distance = distance * collapse
            
            x = center_x + math.cos(angle) * current_distance
            y = center_y + math.sin(angle) * current_distance
            
            current_radius = max(
                1, round(radius * collapse)
            )
            
            pygame.draw.circle(
                overlay,
                (48, 48, 95, alpha),
                (round(x), round(y)),
                current_radius
            )
            
        for i in range(8):
            points = []
            
            start_angle = i * math.pi / 4 + rotation
            outer_radius = 125 * collapse
            
            for step in range(13):
                t = step / 12
                
                angle = start_angle + t * 1.8
                radius = outer_radius * (1 - t * 0.92)
                
                x = center_x + math.cos(angle) * radius
                y = center_y + math.sin(angle) * radius
                
                points.append((round(x), round(y)))
            
            if len(points) > 1:
                pygame.draw.lines(
                    overlay,
                    (135, 195, 255, alpha),
                    False,
                    points,
                    3
                )
                
        ring_radius = max(1, round(115 * collapse))
        
        pygame.draw.circle(
            overlay,
            (75, 145, 255, alpha),
            (center_x, center_y),
            ring_radius,
            3
        )
        
        if progress < 0.88:
            inner_radius = max(1, round(75 * collapse))
            
            pygame.draw.circle(
                overlay,
                (190, 220, 255, alpha),
                (center_x, center_y),
                inner_radius, 2
            )
            
        if progress < 0.65:
            core_radius = 12 + round(progress * 35)
        else:
            core_progress = (progress - 0.65) / 0.35
            core_radius = max(
                1, round(35 * (1 - core_progress))
            )
            
        pygame.draw.circle(
            overlay,
            (55, 135, 235, alpha),
            (center_x, center_y),
            core_radius + 12
        )
        
        pygame.draw.circle(
            overlay,
            (5, 5, 18, alpha),
            (center_x, center_y),
            max(1, core_radius)
        )

        pygame.draw.circle(
            overlay,
            (185, 225, 255, alpha),
            (center_x, center_y),
            max(1, core_radius + 2),
            2
        )

        if progress > 0.78: 
            implosion_progress = (progress - 0.78) / 0.12
            implosion_alpha = round(
                255 * (1 - implosion_progress)
            )

            pygame.draw.circle(
                overlay,
                (0, 0, 0, implosion_alpha),
                (center_x, center_y),
                round(8 + implosion_progress * 18)
            )

        if progress > 0.90:
            shockwave_progress = (progress - 0.90) / 0.10

            shockwave_radius = round(
                shockwave_progress * 145
            )

            shockwave_alpha = round(
                230 * (1 - shockwave_progress)
            )

            pygame.draw.circle(
                overlay,
                (190, 230, 255, shockwave_alpha),
                (center_x, center_y),
                shockwave_radius, 4
            )

            flash_alpha = round(
                180 * (1 - shockwave_progress)
            )

            pygame.draw.circle(
                overlay,
                (220, 245, 255, flash_alpha),
                (center_x, center_y),
                round(5 + shockwave_progress * 35)
            )

        screen.blit(overlay, (0, 0))
            
    def draw_blades(self, screen, camera):
        center = camera.apply(self.rect).center
        time = self.rotation_angle

        blade_length = 88
        blade_width = 18

        for i in range(4):
            angle = math.radians(time + i * 90)

            tip_x = center[0] + math.cos(angle) * blade_length
            tip_y = center[1] + math.sin(angle) * blade_length

            side_angle = angle + math.pi / 2

            base_left = (
                round(center[0] + math.cos(side_angle) * blade_width),
                round(center[1] + math.sin(side_angle) * blade_width)
            )

            base_right = (
                round(center[0] - math.cos(side_angle) * blade_width),
                round(center[1] - math.sin(side_angle) * blade_width)
            )

            tip = (round(tip_x), round(tip_y))

            pygame.draw.polygon(
                screen,
                (35, 75, 100),
                [base_left, base_right, tip]
            )

            edge_x = center[0] + math.cos(angle + 0.12) * blade_length
            edge_y = center[1] + math.sin(angle + 0.12) * blade_length

            pygame.draw.line(
                screen,
                (115, 220, 255),
                center,
                (round(edge_x), round(edge_y)),
                5
            )

        pygame.draw.circle(
            screen, (20, 45, 65), center, 25
        )

        pygame.draw.circle(
            screen, (65, 155, 190), center, 19
        )

        pygame.draw.circle(
            screen, (190, 240, 255), center, 8
        )

    def draw_boss5_core(self, screen, camera):
        core_rect = camera.apply(self.get_boss5_core_rect())
        center = core_rect.center
        
        pulse = abs(math.sin(self.rotation_angle * 0.08))
        radius = round(23 + pulse * 6)

        pygame.draw.circle(
            screen, (255, 190, 85),
            center, 38, 4
        )
        
        pygame.draw.circle(
            screen, (255, 255, 125),
            center, radius
        )
        
        pygame.draw.circle(
            screen, (255, 255, 230),
            center, 9
        )
        
        font = pygame.font.Font(None, 24)
        label = font.render(
            "TURBINE EXPOSED ALERT",
            True, (255, 220, 135)
        )
        
        screen.blit(
            label,
            (
                center[0] - label.get_width() // 2,
                core_rect.top - 30
            )
        )
        
    def draw_rush_effect(self, screen, camera):
        center = camera.apply(self.rect).center
        direction = self.rush_direction

        if self.state == "rush_warning":
            progress = 1 - (
                self.state_timer / self.data["rush_warning"]
            )
            progress = max(0, min(1, progress))

            for i in range(5):
                x = center[0] - direction * (35 + i * 24)
                y = center[1] - 45 + i * 22

                points = [
                    (round(x), round(y)),
                    (round(x + direction * 18), round(y - 12)),
                    (round(x + direction * 18), round(y + 12))
                ]

                pygame.draw.lines(
                    screen, (255, 175, 75),
                    False, points, 3
                )

            pygame.draw.line(
                screen, (255, 220, 125),
                (center[0] - direction * 110, center[1]),
                (center[0] + direction * 110, center[1]),
                2
            )

        elif self.state == "rush":
            speed_ratio = min(
                1, self.rush_speed / self.data["rush_max_speed"]
            )

            for i in range(9):
                offset_y = -65 + i * 16
                length = round(
                    35 + speed_ratio * (
                        65 + math.sin(self.rotation_angle * 0.08 + i) * 20
                    )
                )

                start_x = center[0] - direction * 15
                end_x = start_x - direction * length
                y = center[1] + offset_y

                pygame.draw.line(
                    screen, (45, 120, 160),
                    (start_x, y), (end_x, y), 5
                )

                pygame.draw.line(
                    screen, (150, 225, 245),
                    (start_x, y), (end_x, y), 2
                )

            front_x = center[0] + direction * 78

            pygame.draw.line(
                screen, (210, 245, 255),
                (front_x, center[1] - 55),
                (front_x, center[1] + 55), 4 
            )

    def draw_deceleration_effect(self, screen, camera):
        center = camera.apply(self.rect).center
        direction = self.deceleration_direction

        if self.state == "deceleration_warning":
            progress = 1 - (
                self.state_timer / self.data["deceleration_warning"]
            )

            progress = max(0, min(1, progress))

            radius = round(35 + progress * 75)

            pygame.draw.circle(
                screen, (255, 185, 75),
                center, radius, 3
            )

            for i in range(4):
                x = center[0] - direction * (35 + i * 18)
                y = center[1] - 42 + i * 28

                pygame.draw.line(
                    screen, (255, 205, 115),
                    (round(x), round(y - 10)),
                    (round(x), round(y + 10)),
                    4
                )

            pygame.draw.circle(
                screen, (255, 235, 175),
                center, 8
            )

        elif self.state == "deceleration":
            pulse = 1 + math.sin(self.state_timer * 30) * 0.15
            radius = round(38 * pulse)

            pygame.draw.circle(
                screen, (100, 205, 240),
                center, radius, 3
            )

    def draw_slipstream_wind(self, screen, camera):
        if self.state not in (
            "slipstream_warning", "slipstream"
        ):
            return

        center = camera.apply(self.rect).center
        direction = self.attack_direction

        if self.state == "slipstream_warning":
            color = (255, 205, 115)
            alpha = 150
            line_count = 5
        else:
            color = (115, 210, 245)
            alpha = 255
            line_count = 11

        overlay = pygame.Surface(
            screen.get_size(), pygame.SRCALPHA
        )

        room_left = round(self.room_left - camera.x)
        room_right = round(self.room_right - camera.x)

        for i in range(line_count):
            y = center[1] - 105 + i * 21

            start_x = room_left
            end_x = room_right

            points = []

            for step in range(13):
                progress = step / 12
                x = start_x + (end_x - start_x) * progress

                sway = math.sin(
                    progress * math.pi * 5
                    + self.rotation_angle * 0.04 + i
                ) * 9

                points.append((
                    round(x),
                    round(y + sway)
                ))

            pygame.draw.lines(
                overlay,
                (*color, alpha),
                False, points,
                3 if self.state == "slipstream" else 2
            )

            for arrow in range(5):
                x = start_x + (end_x - start_x) * (arrow + 1) / 6
                x = round(x)
                arrow_y = round(y)

                tip_x = x + direction * 12

                pygame.draw.line(
                    overlay, (*color, alpha),
                    (x, arrow_y - 6),
                    (tip_x, arrow_y),
                    2
                )

                pygame.draw.line(
                    overlay, (*color, alpha),
                    (x, arrow_y + 6), 
                    (tip_x, arrow_y),
                    2
                )

        screen.blit(overlay, (0, 0))

    def draw_shockwaves(self, screen, camera):
        for wave in self.shockwaves:
            x = wave["x"] - camera.x
            y = wave["y"] - camera.y

            progress = wave.get("phase", 0)
            pulse = math.sin(progress * 0.15)

            width = 85 + round(pulse * 10)
            height = 65 + round(pulse * 8)

            center_x = round(x)
            center_y = round(y)

            wave_rect = pygame.Rect(
                center_x - width,
                center_y - height,
                width * 2,
                height * 2
            )

            pygame.draw.ellipse(
                screen,
                (45, 145, 190),
                wave_rect, 4
            )

            inner_rect = wave_rect.inflate(-24, -18)

            pygame.draw.ellipse(
                screen,
                (115, 220, 245),
                inner_rect, 
                3
            )

            for i in range(3):
                offset = (i - 1) * 18
                band_y = center_y + offset

                band_width = width - abs(offset)

                if band_width > 0:
                    pygame.draw.line(
                        screen,
                        (175, 240, 255),
                        (center_x - band_width, band_y),
                        (center_x + band_width, band_y),
                        3
                    )

            for i in range(8):
                    angle = math.radians(
                        i * 45 + progress * 2
                    )

                    particle_x = center_x + math.cos(angle) * width
                    particle_y = center_y + math.sin(angle) * height

                    pygame.draw.circle(
                        screen,
                        (190, 245, 255),
                        (round(particle_x), round(particle_y)),
                        3
                    )

    def start_rotation_attack(self):
        self.state = "rotation_warning"
        self.state_timer = self.data["rotation_warning"]

        self.rotation_angle = 0
        self.blades.clear()

    def draw_slipstream(self, screen, camera):
        if self.state != "dead":
            return

        if self.defeat_sink_y is None:
            return

        start_y = self.defeat_sink_y - 150

        progress = (
            self.pos.y - start_y
        ) / 150

        progress = max(0, min(1, progress))

        boss_rect = camera.apply(self.rect)
        center = boss_rect.center

        effect = pygame.Surface(
            screen.get_size(), pygame.SRCALPHA
        )

        fade = 1 - progress
        alpha = round(255 * fade)

        spin_progress = 1 - (1 - progress) ** 2
        spin_angle = self.rotation_angle + spin_progress * 720

        radius = max(
            2, round(76 * (1 - progress * 0.65))
        )

        for i in range(3):
            ring_progress = min(
                1, progress + i * 0.16
            )

            ring_radius = max(
                2, round(115 * (1 - ring_progress))
            )

            ring_alpha = round(
                190 * (1 - ring_progress)
            )

            pygame.draw.ellipse(
                effect,
                (75, 185, 235, ring_alpha),
                (
                    center[0] - ring_radius,
                    center[1] - ring_radius // 2,
                    ring_radius * 2,
                    ring_radius
                ), 4
            )

        pygame.draw.circle(
            effect,
            (35, 65, 85, alpha),
            center,
            max(2, round(radius * 0.88)), 6
        )

        pygame.draw.circle(
            effect,
            (55, 105, 130, alpha),
            center,
            max(2, round(radius * 0.63))
        )

        blade_length = radius * (0.72 - progress * 0.25)
        blade_alpha = round(alpha * (1 - progress * 0.25))

        for i in range(6):
            angle = math.radians(
                spin_angle + i * 60
            )

            start_x = center[0] + math.cos(angle) * 12
            start_y = center[1] + math.sin(angle) * 12

            end_x = (
                center[0]
                + math.cos(angle + 0.5) * blade_length
            )
            end_y = (
                center[1]
                + math.sin(angle + 0.5) * blade_length
            )

            pygame.draw.line(
                effect,
                (120, 205, 255, blade_alpha),
                (round(start_x), round(start_y)),
                (round(end_x), round(end_y)),
                max(1, round(5 * fade))
            )

        core_radius = max(
            1, round(12 * fade)
        )

        pygame.draw.circle(
            effect,
            (100, 190, 220, alpha),
            center,
            core_radius + 5
        )

        pygame.draw.circle(
            effect,
            (210, 245, 255, alpha),
            center,
            core_radius
        )

        if progress > 0.88:
            burst_progress = (progress - 0.88) / 0.12

            burst_radius = round(
                burst_progress * 100
            )

            burst_alpha = round(
                220 * (1 - burst_progress)
            )

            pygame.draw.circle(
                effect,
                (170, 230, 255, burst_alpha),
                center,
                burst_radius, 4
            )

        screen.blit(effect, (0, 0))

    def draw_slash(self, screen, camera):
        if self.state not in ("slash_warning", "slash"):
            return

        if len(self.slash_points) < 2:
            return

        screen_points = [
            (
                round(x - camera.x),
                round(y - camera.y)
            )
            for x, y in self.slash_points
        ]

        if self.state == "slash_warning":
            color = (255, 190, 80)
            width = 3
        else:
            color= (255, 245, 170)
            width = 7

        pygame.draw.lines(
            screen,
            color,
            False,
            screen_points,
            width
        )

        if self.state == "slash":
            index = min(
                20, int(self.slash_progress * 20)
            )

            slash_x, slash_y = screen_points[index]

            pygame.draw.circle(
                screen, (255, 255, 255), (slash_x, slash_y), 12
            )

            pygame.draw.circle(
                screen, (255, 190, 70), (slash_x, slash_y), 18, 3
            )

    def draw_wave(self, screen, camera):
        if not self.wave_active:
            return

        screen_x = round(
            self.wave_x - camera.x - self.data["wave_width"] / 2
        )

        screen_y = round(self.wave_y - camera.y)

        wave_height = self.data["wave_height"]

        if self.boss3_phase == 2:
            wave_height *= 1.4

        wave_rect = pygame.Rect(
            screen_x, screen_y,
            self.data["wave_width"], round(wave_height)
        )

        pygame.draw.rect(
            screen, (180, 80, 240), wave_rect
        )

        pygame.draw.rect(
            screen, (230, 180, 255), wave_rect, 3
        )

    def draw_asymptote(self, screen, camera):
        if self.combined_attack_active:
            if self.state not in ("wave_warning", "wave", "wave_gap"):
                return

        elif self.state not in (
            "asymptote_warning", "asymptote"
        ):
            return

        for zone in self.asymptote_zones:
            screen_rect = pygame.Rect(
                round(zone.x - camera.x),
                round(zone.y - camera.y),
                zone.width,
                zone.height
            )

            if self.state in ("asymptote_warning", "wave_warning"):
                pygame.draw.rect(
                    screen, (255, 100, 100),
                    screen_rect, 3
                )
            else:
                pygame.draw.rect(
                    screen, (180, 40, 70), screen_rect
                )

                pygame.draw.rect(
                    screen, (255, 150, 170), screen_rect, 3
                )

    def draw_entrance(self, screen, camera):
        progress = 1 - (
            self.state_timer / settings.boss_entrance_time
        )

        progress = max(0, min(1, progress))

        base_rect = camera.apply(self.rect)
        center_x = base_rect.centerx
        center_y = base_rect.centery

        color = self.data["color"]

        if self.boss_id == "boss_1":
            offset_y = int((1 - progress) * 200)
            boss_rect = base_rect.move(0, -offset_y)

            pygame.draw.rect(
                screen, color, boss_rect
            )

            pygame.draw.rect(
                screen, (30, 30, 30), boss_rect, 4
            )

            impact_width = int(180 * progress)
            pygame.draw.line(
                screen, color,
                (center_x - impact_width, base_rect.bottom),
                (center_x + impact_width, base_rect.bottom), 5
            )

        elif self.boss_id == "boss_2":
            offset_y = int((1 - progress) * 180)
            boss_rect = base_rect.move(0, offset_y)

            points = []
            for i in range(17):
                t = i / 16
                x = center_x - 150 + 300 * t
                y= center_y + 100 - 200 * 4 * t * (1 - t)
                points.append((round(x), round(y)))

            pygame.draw.lines(
                screen, color, False, points, 5
            )

            pygame.draw.rect(screen, color, boss_rect)
            pygame.draw.rect(
                screen, (30, 30, 30), boss_rect, 4
            )

        elif self.boss_id == "boss_3":
            offset_y = int(math.sin(progress * math.pi) * 70)
            boss_rect = base_rect.move(0, -offset_y)

            radius = int(40 + progress * 150)

            pygame.draw.circle(
                screen, color, (center_x, center_y), radius, 4
            )

            pygame.draw.circle(
                screen, color, (center_x, center_y), radius // 2, 3
            )

            pygame.draw.rect(screen, color, boss_rect)

            pygame.draw.rect(
                screen, (30, 30, 30), boss_rect, 4
            )

        elif self.boss_id == "boss_4":
            offset_y = int((1 - progress) * 220)
            boss_rect = base_rect.move(0, offset_y)

            for i in range(7):
                x = center_x - 100 + i * 33
                sway = math.sin(progress * 10 + i) * 20

                pygame.draw.line(
                    screen, color, (int(x), base_rect.bottom),
                    (int(x + sway), base_rect.top - 180), 3
                )

            pygame.draw.ellipse(
                screen, color, boss_rect
            )

            pygame.draw.ellipse(
                screen, (30, 30, 30), boss_rect, 4
            )

        elif self.boss_id == "boss_5":
            angle = progress * math.pi * 5
            radius = int(45 + progress * 75)

            for i in range(3): 
                ring_angle = angle + i * math.pi / 3

                offset_x = math.cos(ring_angle) * 35
                offset_y = math.sin(ring_angle) * 35

                ring_rect = pygame.Rect(
                    center_x - radius + offset_x,
                    center_y - radius // 2 + offset_y,
                    radius * 2,
                    radius
                )

                pygame.draw.ellipse(
                    screen, color, ring_rect, 4
                )

            pygame.draw.ellipse(
                screen, color, base_rect
            )

            pygame.draw.ellipse(
                screen, (30, 30, 30), base_rect, 4
            )

        elif self.boss_id == "boss_6":
            flash_size = int(50 + progress * 130)

            pygame.draw.circle(
                screen, color, (center_x, center_y), flash_size, 4
            )

            for i in range(4):
                start_x = center_x - 130 + i * 85

                points = [
                    (start_x, base_rect.top - 180),
                    (start_x - 20, base_rect.top - 100),
                    (start_x + 15, base_rect.top - 60),
                    (start_x, base_rect.centery)
                ]

                pygame.draw.lines(
                    screen, (220, 230, 255), False, points, 4
                )

            self.draw_tempest(screen, camera)

    def draw(self, screen, camera):

        if self.state == "entering":
            self.draw_entrance(screen, camera)
            return

        if self.boss_id == "boss_1" and self.state == "dead":
            self.draw_boss_1_defeat(screen, camera)
            return

        if self.boss_id == "boss_2" and self.state == "dead":
            self.draw_boss_2_defeat(screen, camera)
            return

        if self.boss_id == "boss_3" and self.state == "dead":
            self.draw_boss_3_defeat(screen, camera)
            return
        
        if self.boss_id == "boss_4":
            self.draw_updraft(screen, camera)
            return

        if self.boss_id == "boss_5":
            if self.state == "dead":
                if self.defeat_floor_y is not None:
                    floor_screen_y = round(
                        self.defeat_floor_y - camera.y
                    )

                    old_clip = screen.get_clip()

                    screen.set_clip(
                        pygame.Rect(
                            0, 0, screen.get_width(),
                            max(0, floor_screen_y)
                        )
                    )

                    self.draw_slipstream(screen, camera)

                    screen.set_clip(old_clip)
                else:
                    self.draw_slipstream(screen, camera)

                return

            self.draw_slipstream(screen, camera)
            self.draw_shockwaves(screen, camera)
            self.draw_blades(screen, camera)
            
            if self.state == "stunned":
                self.draw_boss5_core(screen, camera)

            if self.state in ("rotation_warning", "rotation"):
                self.draw_rotation_effect(screen, camera)

            if self.state in ("rush_warning", "rush"):
                self.draw_rush_effect(screen, camera)

            if self.state in (
                "deceleration_warning", "deceleration"
            ):
                self.draw_deceleration_effect(screen, camera)

            self.draw_slipstream_wind(screen, camera)

            return
        
        if self.boss_id == "boss_6":
            if self.state == "dead":
                self.draw_tempest_defeat(screen, camera)
            else:
                self.draw_tempest(screen, camera)

            return

        screen_rect = camera.apply(self.rect)

        color = self.data["color"]

        if self.hit_flash_timer > 0:
            color = (255, 255, 255)

        if self.boss_id in ("boss_1", "boss_2", "boss_3"):
            pygame.draw.rect(
                screen, color, screen_rect
            )

            pygame.draw.rect(
                screen, (30, 30, 30),
                screen_rect, 4
            )

        if self.boss_id == "boss_2":
            self.draw_slash(screen, camera)

        if self.base_boss_id == "boss_3":
            self.draw_wave(screen, camera)
            self.draw_asymptote(screen, camera)

            if self.state == "phase_shift":
                phase_rect = camera.apply(self.rect).inflate(24, 24)

                pygame.draw.rect(
                    screen, (245, 190, 255), phase_rect, 5
                )
            
            if self.state == "recover":
                weak_point = camera.apply(self.get_weak_point_rect())
                center = weak_point.center
                
                pulse = abs(math.sin(self.hover_timer * 8))
                
                radius = round(25 + pulse * 6)
                
                pygame.draw.ellipse(
                    screen,
                    (255, 210, 100),
                    weak_point.inflate(18, 14),
                    4
                )
                
                pygame.draw.circle(
                    screen,
                    (255, 235, 140),
                    center, radius
                )
                
                pygame.draw.circle(
                    screen,(255, 255, 230),
                    center, 12
                )
                
                font = pygame.font.Font(None, 24)
                label = font.render(
                    "CORE EXPOSED",
                    True,
                    (255, 235, 140)
                )
                
                screen.blit(
                    label,
                    (
                        center[0] - label.get_width() // 2,
                        weak_point.top - 30
                    )
                )

    def draw_boss_1_defeat(self, screen, camera):
        duration = max(0.01, settings.boss_defeat_time)

        progress = 1 - (self.state_timer / duration)
        progress = max(0, min(1, progress))

        screen_rect = camera.apply(self.rect)
        center = screen_rect.center

        collapse = 1 - progress
        alpha = round(255 * collapse)

        shake = 0

        if progress < 0.25:
            shake = round(math.sin(progress * 100) * 8)

        scale = max(0.02, collapse)

        width = max(2, round(screen_rect.width * scale))
        height = max(2, round(screen_rect.height * scale))

        boss_image = pygame.Surface(
            screen_rect.size, pygame.SRCALPHA   
        )

        boss_image.fill((20, 20, 20))

        pygame.draw.rect(
            boss_image,
            (0, 0, 0),
            boss_image.get_rect(),
            4
        )

        boss_image = pygame.transform.rotate(
            boss_image,
            progress * 540
        )

        boss_image = pygame.transform.scale(
            boss_image,
            (width, height)
        )

        boss_image.set_alpha(alpha)

        boss_rect = boss_image.get_rect(
            center=(center[0] + shake, center[1])
        )

        screen.blit(boss_image, boss_rect)

        effect = pygame.Surface(
            screen.get_size(), pygame.SRCALPHA
        )

        for i in range(24):
            angle= (
                i * math.pi * 2 / 24
            )

            distance = 115 * collapse

            x = center[0] + math.cos(angle) * distance
            y = center[1] + math.sin(angle) * distance

            particle_size = max(
                1, round(5 * collapse)
            )

            pygame.draw.circle(
                effect,
                (255, 245, 100, alpha),
                (round(x), round(y)),
                particle_size
            )

        for i in range(3):
            ring_progress = min(
                1, progress + i * 0.13
            )

            radius = max(
                2, round(105 * (1 - ring_progress))
            )

            ring_alpha = round(
                220 * (1 - ring_progress)
            )

            pygame.draw.rect(
                effect,
                (255, 220, 90, ring_alpha),
                pygame.Rect(
                    center[0] - radius,
                    center[1] - radius,
                    radius * 2,
                    radius * 2
                ), 3
            )

        beam_length = round(150 * collapse)

        for i in range(4):
            angle = (
                progress * math.pi * 2
                + i * math.pi / 2
            )

            start = (
                round(center[0] + math.cos(angle) * beam_length),
                round(center[1] + math.sin(angle) * beam_length)
            )

            pygame.draw.line(
                effect,
                (255, 240, 125, alpha),
                start,
                center,
                2
            )

        if progress > 0.9:
            flash_progress = (progress - 0.9) / 0.1

            flash_alpha = round(
                230 * (1 - flash_progress)
            )

            flash_radius = round(
                flash_progress * 90
            )

            pygame.draw.circle(
                effect,
                (255, 255, 190, flash_alpha),
                center,
                max(1, flash_radius), 4
            )

        screen.blit(effect, (0, 0))

    def draw_boss_2_defeat(self, screen, camera):
        duration = max(0.01, settings.boss_defeat_time)

        progress = 1 - (self.state_timer / duration)
        progress = max(0, min(1, progress))

        screen_rect = camera.apply(self.rect)
        center_x, center_y = screen_rect.center

        collapse = 1 - progress
        alpha = round(255 * collapse)

        scale_x = max(0.05, 1 - progress * 0.35)
        scale_y = max(0.02, collapse)

        width = max(2,round(screen_rect.width * scale_x))
        height = max(2, round(screen_rect.height * scale_y))

        boss_image = pygame.Surface(
            screen_rect.size, pygame.SRCALPHA
        )

        boss_image.fill(self.data["color"])

        pygame.draw.rect(
            boss_image,
            (30, 30, 30),
            boss_image.get_rect(), 4
        )

        boss_image = pygame.transform.rotate(
            boss_image,
            math.sin(progress * math.pi * 3) * 12
        )

        boss_image = pygame.transform.scale(
            boss_image,
            (width, height)
        )

        boss_image.set_alpha(alpha)

        boss_rect= boss_image.get_rect(
            center=(center_x, center_y)
        )

        screen.blit(boss_image, boss_rect)

        effect = pygame.Surface(
            screen.get_size(), pygame.SRCALPHA
        )

        curve_width = round(280 * collapse)
        curve_height = round(245 * collapse)

        points = []

        for i in range(41):
            t = i / 40

            x = center_x - curve_width // 2 + curve_width * t

            y = (
                center_y
                + curve_height // 2
                - curve_height * 4 * t * (1 - t)
            )

            points.append((round(x), round(y)))

        if len(points) > 1:
            pygame.draw.lines(
                effect,
                (190, 120, 255, alpha),
                False,
                points, 5
            )

            pygame.draw.lines(
                effect,
                (240, 210, 255, alpha),
                False,
                points, 2
            )

        for i in range(3):
            angle = (
                progress * math.pi * 4
                + i * math.pi * 2 / 3
            )

            radius = 105 * collapse

            x = center_x + math.cos(angle) * radius
            y = center_y + math.sin(angle) * radius * 0.55

            pygame.draw.circle(
                effect,
                (205, 145, 255, alpha),
                (round(x), round(y)),
                max(1, round(6 * collapse))
            )

        core_radius = max(1, round(24 * collapse))

        pygame.draw.circle(
            effect,
            (155, 75, 235, alpha),
            (center_x, center_y), 
            core_radius + 7
        )

        pygame.draw.circle(
            effect,
            (240, 210, 255, alpha),
            (center_x, center_y),
            core_radius
        )

        if progress > 0.88:
            burst_progress = (progress - 0.88) / 0.12
            burst_radius = round(115 * burst_progress)
            burst_alpha = round(220 * (1 - burst_progress))

            pygame.draw.circle(
                effect,
                (220, 175, 255, burst_alpha),
                (center_x, center_y),
                burst_radius, 4
            )

        screen.blit(effect, (0, 0))

    def draw_boss_3_defeat(self, screen, camera):
        duration = max(0.01, settings.boss_defeat_time)

        progress = 1 - (self.state_timer / duration)
        progress = max(0, min(1, progress))

        screen_rect = camera.apply(self.rect)
        center_x, center_y = screen_rect.center

        pulse = 1 + math.sin(progress * 30) * 0.06
        scale = max(0.03, (1 - progress) * pulse)

        width = max(2, round(screen_rect.width * scale))
        height = max(2, round(screen_rect.height * scale))

        boss_image = pygame.Surface(
            screen_rect.size,
            pygame.SRCALPHA
        )

        boss_image.fill(self.data["color"])

        pygame.draw.rect(
            boss_image, (30, 30, 30),
            boss_image.get_rect(), 4
        )

        boss_image = pygame.transform.rotate(
            boss_image, progress * 360
        )

        boss_image = pygame.transform.scale(
            boss_image, (width, height)
        )

        boss_image.set_alpha(
            round(225 * (1 - progress))
        )

        boss_rect = boss_image.get_rect(
            center=(center_x, center_y)
        )

        screen.blit(boss_image, boss_rect)

        overlay = pygame.Surface(
            screen.get_size(), pygame.SRCALPHA
        )

        wave_width = round(420 * (1 - progress))
        wave_height = round(90 * (1 - progress))

        points = []

        for i in range(81):
            t = i / 80

            x = (
                center_x - wave_width // 2
                + wave_width * t
            )

            y = (
                center_y
                + math.sin(t * math.pi * 8 + progress * 12)
                * wave_height
            )

            points.append((round(x), round(y)))

        wave_alpha = round(255 * (1 - progress))

        if len(points) > 1:
            pygame.draw.lines(
                overlay, (100, 220, 255, wave_alpha),
                False, points, 5
            )

            pygame.draw.lines(
                overlay, (220, 250, 255, wave_alpha),
                False, points, 2
            )

            asymptote_offset = round(90 * (1 - progress))
            asymptote_height = round(150 * (1 - progress))
            asymptote_alpha = round(200 * (1 - progress))

            for offset in (-asymptote_offset, asymptote_offset):
                x = center_x + offset

                pygame.draw.line(
                    overlay, (255, 100, 180, asymptote_alpha),
                    (x, center_y - asymptote_height),
                    (x, center_y + asymptote_height),
                    3
                )

            ring_radius = round(180 * (1 - progress))

            if ring_radius > 2:
                pygame.draw.circle(
                    overlay, (120, 220, 255, wave_alpha),
                    (center_x, center_y),
                    ring_radius, 3
                )

            if progress > 0.88:
                flash_progress = (progress - 0.88) / 0.12
                flash_alpha = round(
                    math.sin(flash_progress * math.pi) * 180
                )

                pygame.draw.circle(
                    overlay, (230, 250, 255, flash_alpha),
                    (center_x, center_y),
                    max(2, round(35 * (1 - flash_progress))), 0
                )

            screen.blit(overlay, (0, 0))

    def draw_boss_1(self, screen, camera):
        screen_rect = camera.apply(self.rect)

        color = (20, 20, 20)

        if self.hit_flash_timer > 0:
            color = (255, 255, 255)

        pygame.draw.rect(
            screen, color, screen_rect
        )       

        pygame.draw.rect(
            screen, (0, 0, 0), screen_rect, 4
        )