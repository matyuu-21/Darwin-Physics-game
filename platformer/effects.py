import pygame, random, settings

class Effect:
    def __init__(self, effect_type):
        self.effect_type = effect_type

        self.particles = []

        self.gust_timer = random.uniform(3, 6)
        self.gust_warning_timer = 0
        self.gust_duration_timer = 0

        self.gust_direction = 1
        self.gust_force = 0

        self.warning_duration = 1
        self.gust_duration = 1.5

        self.particle_timer = 0

        self.quake_timer = random.uniform(8, 14)
        self.quake_warning_timer = 0
        self.quake_duration_timer = 0

        self.quake_warning_duration = 1
        self.quake_duration = 2
        self.quake_active = False

        self.blackout_timer = random.uniform(10, 18)
        self.blackout_duration = 4
        self.blackout_active = False
        self.blackout_fade = 0
        self.blackout_fading_out = False

        self.debris = []
        self.debris_timer = 0
        self.debris_spawn_rate = 0.35

        self.debris_warning_timer = 0
        self.debris_warning_x = 0
        self.debris_warning_duration = 0.7

        self.current_wind_force = 0
        #storm stuff for b6
        self.storm_progress = 0
        self.storm_flash_timer = 0
        self.storm_flash_alpha = 0
        self.storm_lightning_timer = random.uniform(5, 9)
        self.storm_bolt_timer = 0
        self.storm_lightning_x = 0

        self.config = {
            "draft": {
                "force": 650,
                "particle_rate": 0.12,
                "particle_speed": 100,
                "warning_duration": 1.0,
                "gust_duration": 2.0,
                "interval_min": 4,
                "interval_max": 6
            },
            "wind": {
                "force": 1500,
                "particle_rate": 0.06,
                "particle_speed": 240,
                "warning_duration": 0.8,
                "gust_duration": 2.8,
                "interval_min": 3.5,
                "interval_max": 5
            },
            "storm": {
                "force": 1900,
                "particle_rate": 0.02,
                "particle_speed": 650,
                "warning_duration": 0.65,
                "gust_duration": 3.2,
                "interval_min": 3,
                "interval_max": 4.5
            }
        }

    def update(self, dt, game):
        if self.effect_type == "quake":
            self.update_earthquakes(dt, game)
            return

        if self.effect_type == "blackout":
            self.update_blackout(dt)
            return

        if self.effect_type not in self.config:
            return

        config = self.config[self.effect_type]

        if self.effect_type == "storm":
            level_width = max(1, game.tilemap.width_px)

            self.storm_progress = (
                game.player.rect.centerx / level_width
            )

            self.storm_progress = max(
                0, min(1, self.storm_progress)
            )

            self.update_storm_lightning(dt)

        self.current_wind_force = 0
        self.gust_timer -= dt

        # Start a new gust.
        if (
            self.gust_timer <= 0
            and self.gust_warning_timer <= 0
            and self.gust_duration_timer <= 0
        ):
            self.gust_direction = random.choice([-1, 1])
            self.gust_force = config["force"]

            if self.effect_type == "storm":
                self.gust_force *= (
                    0.55 + self.storm_progress * 0.45
                )

            self.gust_warning_timer = config["warning_duration"]

            self.gust_timer = random.uniform(
                config["interval_min"],
                config["interval_max"]
            )

        # Warning before the gust.
        if self.gust_warning_timer > 0:
            self.gust_warning_timer -= dt

            if self.gust_warning_timer <= 0:
                self.gust_warning_timer = 0
                self.gust_duration_timer = config["gust_duration"]

        # Apply wind during the gust.
        elif self.gust_duration_timer > 0:
            self.gust_duration_timer -= dt

            self.current_wind_force = (
                self.gust_direction * self.gust_force
            )

        # Create particles.
        self.particle_timer -= dt

        if self.particle_timer <= 0:
            particle_rate = config["particle_rate"]

            if self.effect_type == "storm":
                particle_rate *= (
                    1 - self.storm_progress * 0.65
                )

            self.particle_timer = config["particle_rate"]
            self.create_particle(config)

        # Move and remove particles.
        for particle in self.particles[:]:
            particle["x"] += particle["vx"] * dt
            particle["y"] += particle["vy"] * dt

            if (
                particle["x"] < -60
                or particle["x"] > settings.screen_width + 60
                or particle["y"] < -60
                or particle["y"] > settings.screen_height + 60
            ):
                self.particles.remove(particle)
            
    def update_earthquakes(self, dt, game):
        self.quake_timer -= dt

        if (
            self.quake_timer <= 0
            and self.quake_warning_timer <= 0
            and not self.quake_active
        ):
            self.quake_warning_timer = self.quake_warning_duration
            self.quake_timer = random.uniform(8, 14)

        if self.quake_warning_timer > 0:
            self.quake_warning_timer -= dt
            game.camera.shake(0.08, 2)

            if self.quake_warning_timer <= 0:
                self.quake_warning_timer = 0
                self.quake_active = True
                self.quake_duration_timer = self.quake_duration

        elif self.quake_active:
            self.quake_duration_timer -= dt
            game.camera.shake(0.08, 7)

            self.debris_timer -= dt

            if (
                self.debris_timer <= 0
                and self.debris_warning_timer <= 0
            ):
                self.debris_warning_x = random.randint(
                    40, settings.screen_width - 40
                )
                self.debris_warning_timer = self.debris_warning_duration
                self.debris_timer = self.debris_spawn_rate

            if self.debris_warning_timer > 0:
                self.debris_warning_timer -= dt

                if self.debris_warning_timer <= 0:
                    self.debris_warning_timer = 0
                    self.debris_timer = self.debris_spawn_rate
                    self.create_debris(game)
            self.update_debris(dt, game)

            if self.quake_duration_timer <= 0:
                self.quake_duration_timer = 0
                self.quake_active = False
                self.debris.clear()

    def update_blackout(self, dt):
        if not self.blackout_active:
            self.blackout_timer -= dt

            if self.blackout_timer <= 0:
                self.blackout_active = True
                self.blackout_fading_out = False
                self.blackout_fade = 0
                self.blackout_duration = 4

        elif not self.blackout_fading_out:

            # Fade in.
            if self.blackout_fade < 210:
                self.blackout_fade = min(
                    210,
                    self.blackout_fade + 300 * dt
                )

            # Only start the four-second timer when fully dark.
            else:
                self.blackout_duration -= dt

                if self.blackout_duration <= 0:
                    self.blackout_fading_out = True

        else:
            # Fade out.
            self.blackout_fade = max(
                0,
                self.blackout_fade - 300 * dt
            )

            if self.blackout_fade <= 0:
                self.blackout_active = False
                self.blackout_fading_out = False
                self.blackout_duration = 4
                self.blackout_timer = random.uniform(10, 18)
            
    def create_debris(self, game):
        camera = game.camera

        x = camera.x + random.randint(0, settings.screen_width)
        y = camera.y - random.randint(30, 100)

        size = random.randint(18, 32)

        debris = {
            "rect": pygame.Rect(x, y, size, size),
            "vel_y": random.randint(250, 450)
        }

        self.debris.append(debris)

    def update_debris(self, dt, game):
        for debris in self.debris[:]:
            rect = debris["rect"]

            debris["vel_y"] += 700 * dt
            rect.y += round(debris["vel_y"] * dt)

            if game.tilemap.get_solid_tiles(rect):
                self.debris.remove(debris)
                continue

            if rect.colliderect(game.player.rect):
                game.player.take_hit(rect.centerx)
                self.debris.remove(debris)

    def update_storm_lightning(self, dt):
        self.storm_lightning_timer -= dt

        if self.storm_lightning_timer <= 0:
            self.storm_lightning_x = random.randint(
                100, settings.screen_width - 100
            )

            self.storm_bolt_timer = 0.22

            self.storm_flash_timer = 0.18

            self.storm_flash_alpha = random.randint(
                65, 130
            )

            self.storm_lightning_timer = random.uniform(
                5 - self.storm_progress * 2,
                9 - self.storm_progress * 3
            )

        if self.storm_bolt_timer > 0:
            self.storm_bolt_timer -= dt

        if self.storm_flash_timer > 0:
            self.storm_flash_timer -= dt

            self.storm_flash_alpha = max(
                0, self.storm_flash_alpha - 900 * dt
            )
    
    def create_particle(self, config):
        x = random.randint(0, settings.screen_width)
        y = random.randint(0, settings.screen_height)

        if self.effect_type == "storm":
            rain_speed = config["particle_speed"] * (
                0.65 + self.storm_progress * 0.65
            )

            wind_speed = 180 + self.storm_progress * 260

            rain = {
                "x": x,
                "y": random.randint(-80, 0),
                "vx": self.gust_direction * wind_speed,
                "vy": rain_speed,
                "type": "rain"
            }

            wind = {
                "x": random.randint(-100, settings.screen_width),
                "y": random.randint(0, settings.screen_height),
                "vx": self.gust_direction * (
                    300 + self.storm_progress * 450
                ),
                "vy": random.randint(-25, 25),
                "type": "wind"
            }

            self.particles.append(rain)
            self.particles.append(wind)
            return

        elif self.effect_type == "wind":
            particle = {
                "x": x,
                "y": y,
                "vx": self.gust_direction * config["particle_speed"],
                "vy": random.randint(-15, 15),
                "type": "wind"
            }

        else:
            particle = {
            "x": x,
            "y": y,
            "vx": self.gust_direction * config["particle_speed"],
            "vy": random.randint(-35, 35),
            "type": "leaf"
        }

        self.particles.append(particle)

    def draw_back(self, screen, camera):
        game = getattr(self, "game", None)

        if game is not None:
             for puddle in getattr(game.tilemap, "puddle_rects", []):
                puddle_screen = camera.apply(puddle)

                pygame.draw.rect(
                    screen, (55, 125, 180), puddle_screen
                )

        if (
            self.effect_type == "storm"
            and self.storm_bolt_timer > 0
        ):
            x = self.storm_lightning_x

            points = [
                (x, 0),
                (x - 18, 65),
                (x + 12, 115),
                (x - 25, 185),
                (x + 8, 245),
                (x, 320)
            ]

            pygame.draw.lines(
                screen, 
                (100, 175, 255),
                False, points, 8
            )

            pygame.draw.lines(
                screen, (235, 250, 255),
                False, points, 3
            )

        if self.effect_type != "storm":  
            for particle in self.particles:
                x = int(particle["x"])
                y = int(particle["y"])

                if particle["type"] == "wind":
                    pygame.draw.line(
                        screen,
                        (210, 225, 235),
                        (x, y),
                        (x - self.gust_direction * 30, y),
                        3
                    )

                else:
                    pygame.draw.ellipse(
                        screen,
                        (190, 170, 90),
                        (x, y, 12, 7)
                    )

        for debris in self.debris:
            screen_rect = camera.apply(debris["rect"])

            pygame.draw.rect(
                screen, (120, 110, 100), screen_rect
            )

        if self.debris_warning_timer > 0:
            pygame.draw.polygon(
                screen,
                (255, 70, 50),
                [
                    (self.debris_warning_x, settings.screen_height - 90),
                    (self.debris_warning_x - 12, settings.screen_height - 65),
                    (self.debris_warning_x + 12, settings.screen_height - 65)
                ]
            )

        if self.quake_warning_timer > 0 or self.quake_active:
            font = pygame.font.Font(None, 42)

            warning = font.render(
                "EARTHQUAKE WARNING!", True, (255, 70, 50)
            )

            warning_rect = warning.get_rect(center=(screen.get_width() // 2, 70))

            screen.blit(warning, warning_rect)


        if self.gust_warning_timer > 0:
            arrow = "<---" if self.gust_direction < 0 else "--->"

            font = pygame.font.Font(None, 42)
            warning = font.render(
                f"WIND {arrow}",
                True, (255, 25, 255)
            )

            warning_rect = warning.get_rect(
                center=(screen.get_width() // 2, 70)
            )
            screen.blit(warning, warning_rect)

    def draw_front(self, screen, camera):
        if self.effect_type == "storm":

            darkness_alpha = round(25 + self.storm_progress * 65)

            darkness = pygame.Surface(
                screen.get_size(),
                pygame.SRCALPHA
            )

            darkness.fill((12, 20, 42, darkness_alpha))
            screen.blit(darkness, (0, 0))

            for particle in self.particles:
                x = round(particle["x"])
                y = round(particle["y"])

                if particle["type"] == "rain":
                    rain_length = 18 + round(
                        self.storm_progress * 12
                    )

                    pygame.draw.line(
                        screen, 
                        (155, 195, 235),
                        (x, y),
                        (x - 12, y + rain_length), 2
                    )

                elif particle["type"] == "wind":
                    streak_length = 45 + round(
                        self.storm_progress * 65
                    )

                    start = (x, y)
                    end = (
                        x - self.gust_direction * streak_length,
                        y - 5
                    )

                    pygame.draw.line(
                        screen,
                        (155, 205, 245),
                        start, end, 2
                    )

                    pygame.draw.line(
                        screen,
                        (220, 240, 255),
                        (x, y),
                        (
                            x - self.gust_direction * 20,
                            y - 2
                        ),
                        1
                    )

            if self.gust_duration_timer > 0:
                gust_alpha = min(
                    255,
                    round(100 + self.storm_progress * 120)
                )

                gust_surface = pygame.Surface(
                    screen.get_size(),
                    pygame.SRCALPHA
                )

                for i in range(9):
                    y = 100 + i * 85
                    offset = (i * 73) % 100

                    start_x = -100 + offset
                    end_x = settings.screen_width + 100

                    if self.gust_direction < 0:
                        start_x = settings.screen_width + 100 - offset
                        end_x = -100

                    pygame.draw.line(
                        gust_surface,
                        (145, 205, 255, gust_alpha),
                        (start_x, y),
                        (end_x, y - 25), 3
                    )

                screen.blit(gust_surface, (0, 0))

            if self.storm_bolt_timer > 0:
                x = self.storm_lightning_x

                points = [
                    (x, 0),
                    (x - 18, 65),
                    (x + 12, 115),
                    (x - 25, 185),
                    (x + 8, 245),
                    (x, 320)
                ]

                pygame.draw.lines(
                    screen, 
                    (90, 150, 255),
                    False, points, 12
                )

                pygame.draw.lines(
                    screen,
                    (235, 250, 255),
                    False, points, 4
                )

            if self.storm_flash_alpha > 0:
                flash = pygame.Surface(
                    screen.get_size(),
                    pygame.SRCALPHA
                )

                flash.fill((
                    185,
                    215, 
                    255,
                    int(self.storm_flash_alpha)
                ))

                screen.blit(flash, (0, 0))

        if not self.blackout_active:
            return

        game = getattr(self, "game", None)

        if game is None:
            return

        darkness = pygame.Surface(
            screen.get_size(),
            pygame.SRCALPHA
        )

        darkness.fill((0, 0, 0, int(self.blackout_fade)))

        player_screen = camera.apply(game.player.rect)

        pygame.draw.circle(
            darkness, (0, 0, 0, 0),
            player_screen.center,
            150
        )

        screen.blit(darkness, (0, 0))

    def clear(self):
        self.particles.clear()
        self.debris.clear()

        self.gust_warning_timer = 0
        self.gust_duration_timer = 0
        self.gust_force = 0

        self.quake_warning_timer = 0
        self.quake_duration_timer = 0
        self.quake_active = False
        self.debris_timer = 0
        self.debris_warning_timer = 0

        self.blackout_active = False
        self.blackout_fade = 0
        self.blackout_fading_out = False
