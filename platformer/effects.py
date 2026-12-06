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

        self.config = {
            "draft": {
                "force": 140,
                "particle_rate": 0.12,
                "particle_speed": 100
            },
            "wind": {
                "force": 420,
                "particle_rate": 0.08,
                "particle_speed": 180
            },
            "storm": {
                "force": 300,
                "particle_rate": 0.025,
                "particle_speed": 650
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

        self.gust_timer -= dt

        if (
            self.gust_timer <= 0
            and self.gust_warning_timer <= 0
            and self.gust_duration_timer <= 0
        ):
            self.gust_direction = random.choice([-1, 1])
            self.gust_force = config["force"]
            self.gust_warning_timer = self.warning_duration
            self.gust_timer = random.uniform(3, 6)

        if self.gust_warning_timer > 0:
            self.gust_warning_timer -= dt

            if self.gust_warning_timer <= 0:
                self.gust_duration_timer = 0
                self.gust_duration_timer = self.gust_duration

        elif self.gust_duration_timer > 0:
            self.gust_duration_timer -= dt

            player = game.player
            player.vel.x += (
                self.gust_direction * self.gust_force * dt
            )

            max_speed = getattr(settings, "max_run", 380)

            player.vel.x = max(-max_speed, min(max_speed, player.vel.x))

        self.particle_timer -= dt

        if self.particle_timer <= 0:
                self.particle_timer = config["particle_rate"]

                self.create_particle(config)

        for particle in self.particles:
                particle["x"] += particle["vx"] * dt
                particle["y"] += particle["vy"] * dt

        self.particles = [
                particle for particle in self.particles
                if particle["y"] < settings.screen_height + 50
                and particle["x"] > -100
                and particle["x"] < settings.screen_width + 100
            ]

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

    
    def create_particle(self, config):
        x = random.randint(0, settings.screen_width)
        y = random.randint(-50, -10)

        if self.effect_type == "storm":
            particle = {
                   "x": x,
                   "y": y,
                   "vx": -100,
                   "vy": config["particle_speed"],
                   "type": "rain"
              }
        else:
            particle = {
                "x": x,
                "y": y,
                "vx": -config["particle_speed"],
                "vy": random.randint(-20, 20),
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
        for particle in self.particles:
            x = int(particle["x"])
            y = int(particle["y"])

            if particle["type"] == "rain":
                pygame.draw.line(
                    screen,
                    (130, 190, 230),
                    (x, y),
                    (x - 5, y + 15), 2
                )
            else:
                pygame.draw.ellipse(
                    screen, (190, 170, 90),
                    (x, y, 9, 5)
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

        # Make the area around Darwin transparent.
        pygame.draw.circle(
            darkness,
            (0, 0, 0, 0),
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
