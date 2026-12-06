import pygame, random, settings

class Effect:
    def __init__(self, effect_type):
        self.effect_Type = effect_type

        self.particles = []

        self.gust_timer = random.uniform(3, 6)
        self.gust_warning_timer = 0
        self.gust_duration_timer = 0

        self.gust_direction = 1
        self.gust_force = 0

        self.warning_duration = 1
        self.gust_duration = 1.5

        self.particle_timer = 0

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
        if self.effect_type not in self.config:
            return
        config = self.config[self.effect_type]

        self.gust_timer -= dt

        if self.gust_timer <= 0:
            self.gust_direction = random.choice([-1, 1])
            self.gust_force = config["force"]

            self.gust_warning_timer = self.warning_duration
            self.gust_duration_timer = 0

            self.gust_timer = random.uniform(5, 9)

        if self.gust_warning_timer > 0:
            self.gust_duration_timer -= dt

            if self.gust_warning_timer <= 0:
                self.gust_duration_timer = self.gust_duration

        elif self.gust_duration_timer > 0:
                self.gust_duration_timer -= dt

                player = game.player
                player.vel.x += (
                    self.gust_direction * self.gust_force * dt
                )

                max_speed = getattr(settings, "max_run", 380)

                player.vel.x = max(
                    -max_speed, min(max_speed, player.vel.x)
                )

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
                and self.particle["x"] > -100
                and particle["x"] < settings.screen_width + 100
            ]

    def create_particle(self, config):
        x = random.randint(0, settings.screen_width)
        y - random.randint(-50, -10)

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
        pass

    def clear(self):
        self.particles.clear()
        self.gust_warning_timer = 0
        self.gust_duration_timer = 0    

