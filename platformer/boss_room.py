import pygame, settings, math
from boss import Boss

class BossRoom:
    def __init__(self, boss_id, tilemap):
        self.boss_id = boss_id
        self.tilemap = tilemap
        self.original_planet = None

        # Create the boss at the X marker in the level.
        self.boss = Boss(
            boss_id,
            tilemap.boss_spawn,
            tilemap
        )

        # Room states: waiting, intro, fight, cleared
        self.state = "waiting"
        self.state_timer = 0

        self.intro_alpha = 0
        self.intro_elapsed = 0
        self.intro_tag_font = pygame.font.Font(None, 26)

        self.intro_font = pygame.font.Font(None, 42)
        self.intro_small_font = pygame.font.Font(None, 30)

        # Message shown after defeating the boss.
        self.popup_timer = 0
        self.popup_text = ""
        self.defeat_line = ""

    def update(
        self,
        dt,
        player,
        tilemap,
        projectile_manager,
        camera,
        session
    ):
        self.popup_timer = max(0, self.popup_timer - dt)

        # Keep the dormant boss facing the player.
        if self.state == "waiting":
            self.boss.update(dt, player, tilemap, projectile_manager)

            trigger_x = (
                tilemap.boss_room_left
                + settings.boss_trigger_tiles * settings.tile
            )

            if player.rect.centerx > trigger_x:
                self.original_planet = player.planet_name
                self.state = "intro"
                self.state_timer = settings.boss_intro_time
                self.intro_alpha = 0
                self.intro_elapsed = 0

                # Close the entrance behind the player.
                tilemap.close_gate()

                # Lock the camera around the boss room.
                room_center = (
                    tilemap.boss_room_left
                    + settings.boss_room_columns * settings.tile / 2
                )

                camera_target = room_center - settings.screen_width / 2
                camera.lock_to(camera_target)

                projectile_manager.clear()

            return

        if self.state == "intro":
            camera.update_pan(dt)
            self.boss.update(dt, player, tilemap, projectile_manager)

            self.state_timer -= dt
            self.intro_elapsed += dt
            self.intro_alpha = min(255, self.intro_alpha + 600 * dt)

            if self.state_timer <= 0:
                self.boss.start_entrance()
                self.state = "entrance"

            return

        if self.state == "entrance":
            camera.update_pan(dt)
            self.boss.update(dt, player, tilemap, projectile_manager)

            if self.boss.state != "entering":
                self.state = "fight"

            return

        if self.state == "fight":
            self.boss.update(dt, player, tilemap, projectile_manager)

            if self.boss.base_boss_id == "boss_3":
                if self.boss.state == "recover":
                    target_rect = self.boss.get_weak_point_rect()
                else:
                    target_rect = self.boss.rect
                
                damage = projectile_manager.check_hit(target_rect)
                
                if damage > 0:
                    self.boss.take_damage(damage)
            
            elif self.boss.boss_id == "boss_4":
                if self.boss.state == "recover":
                    target_rect = self.boss.get_boss4_core_rect()
                else:
                    target_rect = self.boss.rect
                
                damage = projectile_manager.check_hit(target_rect)
                
                if damage > 0:
                    self.boss.take_damage(damage)
            
            elif self.boss.boss_id == "boss_5":
                if self.boss.state == "stunned":
                    target_rect = self.boss.get_boss5_core_rect()
                else:
                    target_rect = self.boss.rect
                
                damage = projectile_manager.check_hit(target_rect)
                
                if damage > 0:
                    self.boss.take_damage(damage)
            
            elif self.boss.boss_id == "boss_6":
                if self.boss.state == "recover":
                    target_rect = self.boss.get_boss6_core_rect()
                else:
                    target_rect = self.boss.rect
                    
                damage = projectile_manager.check_hit(target_rect)
                
                if damage > 0:
                    self.boss.take_dmaage(damage)
                    
            else:
                damage = projectile_manager.check_hit(self.boss.rect)
                
                if damage > 0:
                    self.boss.take_damage(damage)
            
            # The boss only hurts Darwin during dangerous states.
            boss_stomped = (
                self.boss.boss_id in ("boss_1", "boss_2")
                and self.boss.state not in (
                    "dormant", "entering", "dead"
                )
                and player.vel.y > 0
                and player.prev_bottom <= (
                    self.boss.rect.top + settings.stomp_forgiveness
                ) and player.rect.colliderect(self.boss.rect)
            )
            
            if boss_stomped:
                player.rect.bottom = self.boss.rect.top
                player.pos.y = float(player.rect.y)
                
                player.vel.y = -settings.boss_stomp_bounce
                player.on_ground = False
                
                self.boss.take_damage(settings.boss_stomp_damage)
            
            elif (
                self.boss.hurts_player()
                and player.rect.colliderect(self.boss.rect)
            ):
                player.take_hit(self.boss.rect.centerx)

            # Wait for the boss's defeat animation to finish.
            if self.boss.finished:
                self.state = "cleared"

                if self.original_planet is not None:
                    player.set_planet(self.original_planet)

                tilemap.open_gate()
                tilemap.boss_room_cleared = True

                session.add_score(settings.boss_score)

                self.popup_text = "BOSS DEFEATED"
                self.defeat_line = self.boss.data["defeat"]
                self.popup_timer = 3.5

            return

        if self.state == "cleared":
            return

    def draw(self, screen, camera):
        if self.state == "intro":
            self.draw_intro_backdrop(screen, camera)

        if self.state in ("entrance", "fight", "cleared"):
            self.boss.draw(screen, camera)

        self.draw_intro(screen)

        # Show the victory message near the top of the screen.
        if self.popup_timer > 0:
            font = pygame.font.Font(None, 56)
            image = font.render(
                self.popup_text,
                True,
                (255, 230, 100)
            )

            screen.blit(
                image,
                (
                    settings.screen_width // 2 - image.get_width() // 2,
                    100
                )
            )

            dialogue_font = pygame.font.Font(None, 32)

            dialogue_image = dialogue_font.render(
                self.defeat_line, True, (230, 230, 210)
            )

            screen.blit(dialogue_image,
                        (
                            settings.screen_width // 2 - dialogue_image.get_width() // 2, 155
                        ))

    def draw_intro_backdrop(self, screen, camera):
        boss_screen_rect = camera.apply(self.boss.rect)
        center = boss_screen_rect.center

        accent = self.boss.data["color"]

        overlay = pygame.Surface(
            (settings.screen_width, settings.screen_height),
            pygame.SRCALPHA
        )

        alpha = int(min(85, self.intro_alpha * 0.35))

        pygame.draw.circle(
            overlay, (*accent, alpha // 3), center, 100
        )

        pulse = (self.intro_elapsed % 1.2) / 1.2

        radius = 90 + int(pulse * 130)
        ring_alpha = int(alpha * (1 - pulse))

        pygame.draw.circle(
            overlay, (*accent, ring_alpha), center, radius, 5
        )

        screen.blit(overlay, (0, 0))

    def draw_intro(self, screen):
        if self.state != "intro":
            return

        panel_width = 760
        panel_height = 230

        panel_x = (settings.screen_width - panel_width) // 2
        panel_y = (settings.screen_height - panel_height) // 2

        panel = pygame.Surface(
            (panel_width, panel_height),
            pygame.SRCALPHA
        )

        alpha = int(self.intro_alpha)
        accent = self.boss.data["color"]

        pygame.draw.rect(
            panel, (25, 35, 32, alpha), (0, 0, panel_width, panel_height)
        )

        pygame.draw.rect(
            panel, (*accent, alpha), (0, 0, panel_width, panel_height), 4
        )

        pygame.draw.rect(
            panel, (*accent, alpha), (0, 0, panel_width, 8)
        )

        tag = self.intro_tag_font.render(
            "BOSS ENCOUNTER", True, accent
        )

        tag.set_alpha(alpha)

        panel.blit(
            tag,
            (
                panel_width // 2 - tag.get_width() // 2, 32
            )
        )

        label = self.intro_font.render(
            self.boss.data["label"], True, (245, 245, 235)
        )

        label.set_alpha(alpha)

        panel.blit(
            label,
            (
                panel_width // 2 - label.get_width() // 2, 85 
            )
        )

        intro = self.intro_small_font.render(
            self.boss.data["intro"],
            True, (220, 220, 210)
        )

        intro.set_alpha(alpha)

        intro_x = (panel_width - intro.get_width()) // 2
        intro_y = 165

        panel.blit(intro, (intro_x, intro_y))

        screen.blit(panel, (panel_x, panel_y))
    
    def draw_ui(self, screen):
        # Only show the health bar while the fight is starting
        # or while the boss is still alive.
        if self.state not in ("intro", "entrance", "fight"):
            return

        bar_width = 500
        bar_height = 24

        bar_x = (settings.screen_width - bar_width) // 2
        bar_y = 35

        # Dark background.
        background_rect = pygame.Rect(
            bar_x,
            bar_y,
            bar_width,
            bar_height
        )

        pygame.draw.rect(
            screen,
            (35, 35, 35),
            background_rect
        )

        # Red health fill.
        health_ratio = self.boss.health / self.boss.max_health
        fill_width = int(bar_width * health_ratio)

        fill_rect = pygame.Rect(
            bar_x,
            bar_y,
            fill_width,
            bar_height
        )

        pygame.draw.rect(
            screen,
            (210, 45, 55),
            fill_rect
        )

        # White outline.
        pygame.draw.rect(
            screen,
            (255, 255, 255),
            background_rect,
            3
        )

        # Boss label.
        font = pygame.font.Font(None, 32)
        label = font.render(
            self.boss.data["label"],
            True,
            (255, 255, 255)
        )

        screen.blit(
            label,
            (
                settings.screen_width // 2 - label.get_width() // 2,
                bar_y + 30
            )
        )

    def reset(self):
        # Recreate the boss with full health.
        self.boss = Boss(
            self.boss_id,
            self.tilemap.boss_spawn,
            self.tilemap
        )

        self.state = "waiting"
        self.state_timer = 0

        self.popup_timer = 0
        self.popup_text = ""
        self.defeat_line = ""

        # Reopen the entrance for another attempt.
        self.tilemap.open_gate()
        self.tilemap.boss_room_cleared = False

        self.original_planet = None

    def is_started(self):
        return self.state in ("intro", "fight")

    def is_intro(self):
        return self.state in ("intro", "entrance")

    def is_cleared(self):
        return self.state == "cleared"
