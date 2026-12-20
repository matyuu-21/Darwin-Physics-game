
from scene import Scene
import pygame
import settings


class GameplayScene(Scene):
    def __init__(self, game):
        self.game = game

        #pipe
        self.pipe_entry_requested = False
        self.pipe_entering = False
        self.pipe_entry_timer = 0
        self.active_pipe = None
        self.used_pipes = set()

        self.defeat_active = False
        self.defeat_timer = 0
        
    def handle_events(self, events):
        if not self.game.game_state.is_playing():
            return

        if (self.game.boss_room is not None
            and self.game.boss_room.is_intro()):
            return
        
        for event in events:
            self.game.player.handle_event(event)

            if (
                event.type == pygame.KEYDOWN
                and event.key == pygame.K_DOWN
            ):
                self.pipe_entry_requested = True

            if (
                event.type == pygame.KEYDOWN
                and event.key == settings.shoot_key
            ):
                self.game.projectile_manager.fire(
                    self.game.player, manual=True
                )

    def begin_defeat(self):
        if self.defeat_active:
            return

        self.defeat_active = True
        self.defeat_timer = 0

        self.game.player.jump_buffer_timer = 0
        self.game.player.wind_speed_limit = None
    
    def update(self, dt):
        game = self.game

        if not game.game_state.is_playing():
            return

        if self.defeat_active:
            self.defeat_timer += dt

            player = game.player

            gravity = settings.earth_gravity * player.gravity_scale
            player.vel.y += gravity * dt
            player.vel.y = min(player.vel.y, settings.max_fall)

            player.pos.x += player.vel.x * dt
            player.pos.y += player.vel.y * dt

            player.rect.topleft = (
                round(player.pos.x),
                round(player.pos.y)
            )

            if self.defeat_timer >= 1:
                game.fade.start(
                    lambda: game.change_scene("game_over")
                )

            return

        if game.in_bonus_room:
            game.bonus_room_timer -= dt

            if game.bonus_room_timer <= 0:
                game.exit_bonus_room()
                return
            
        if self.pipe_entering:
            player = game.player
            self.pipe_entry_timer += dt

            player.vel.x = 0
            player.vel.y = 0

            player.pos.y += 180 * dt
            player.rect.y = round(player.pos.y)

            if player.rect.top >= self.active_pipe.bottom:
                self.pipe_entering = False

                if game.in_bonus_room:
                    self.active_pipe = None
                    game.exit_bonus_room()
                    return

                game.bonus_return_position = (
                    self.active_pipe.centerx - player.rect.width // 2,
                    self.active_pipe.top -player.rect.height
                )

                self.active_pipe = None
                game.enter_bonus_room()
            
            return

        if (
            game.boss_room is not None
            and game.boss_room.is_intro()
        ):
            game.player.vel.update(0, 0)
            game.player.jump_buffer_timer = 0

            self.pipe_entry_requested = False

            game.boss_room.update(
                dt, game.player, game.tilemap, game.projectile_manager, game.camera, game.session
            )

            return
        
        game.session.elapsed_time += dt

        wind_force = 0

        if game.effect is not None and not game.in_bonus_room:
            game.effect.update(dt, game)

            wind_force = getattr(
                game.effect,
                "current_wind_force",
                0
            )

        game.player.update(
            dt,
            pygame.key.get_pressed(),
            game.tilemap,
            game.block_manager.blocks,
            wind_force
        )

        if game.blackout_effect is not None and not game.in_bonus_room:
            game.blackout_effect.update(dt, game)

        if self.pipe_entry_requested:
            self.pipe_entry_requested = False

            if game.player.on_ground:
                for pipe_rect in game.tilemap.pipe_rects:
                    pipe_id = (pipe_rect.x, pipe_rect.y)

                    if pipe_id in self.used_pipes:
                        continue

                    standing_on_pipe = (
                        abs(game.player.rect.bottom - pipe_rect.top) <=2
                        and game.player.rect.left < pipe_rect.right
                        and game.player.rect.right > pipe_rect.left
                    )

                    if standing_on_pipe:
                        self.used_pipes.add(pipe_id)
                        
                        self.pipe_entering = True
                        self.pipe_entry_timer = 0
                        self.active_pipe = pipe_rect

                        game.player.vel.x = 0
                        game.player.vel.y = 0

                        game.player.rect.centerx = pipe_rect.centerx
                        game.player.pos.x = float(game.player.rect.x)
                        break

        game.block_manager.update(dt)
        game.powerup_manager.update(dt)

        collected_powerups = game.powerup_manager.collect(game.player)

        for powerup_type in collected_powerups:
            if powerup_type == "H":
                if game.player.lives < settings.max_lives:
                    game.player.lives += 1
                    game.session.extra_life_notice_timer = 1.5

            elif powerup_type == "S":
                game.player.shield_active = True

            elif powerup_type == "J":
                game.player.super_jump_timer = settings.super_jump_time

            elif powerup_type == "D": 
                game.session.double_score_timer = settings.double_score_time

            elif powerup_type == "R":
                game.player.rainbow_timer = settings.rainbow_time

        game.block_manager.hit_block(
            game.player, game.session, game.powerup_manager
        )

        game.enemy_manager.update(
            dt, game.tilemap, game.player
        )

        for enemy in game.enemy_manager.enemies:
            if enemy.state != "walking":
                continue

            if not game.player.rect.colliderect(enemy.rect):
                continue

            if game.player.rainbow_timer > 0:
                enemy.squash()
                game.session.add_score(settings.stomp_score)
                continue

            stomped = (
                game.player.vel.y > 0
                and game.player.prev_bottom
                <= enemy.rect.top + settings.stomp_forgiveness
            )

            if stomped:
                enemy.squash()
                game.session.add_score(settings.stomp_score)

                keys = pygame.key.get_pressed()
                jump_held = (
                    keys[pygame.K_SPACE]
                    or keys[pygame.K_UP]
                )

                if jump_held:
                    game.player.vel.y = -settings.stomp_bounce_held
                else:
                    game.player.vel.y = -settings.stomp_bounce

                game.player.on_ground = False
            else:
                game.player.take_hit(enemy.rect.centerx)

        for enemy in game.enemy_manager.enemies:
            if enemy.state != "walking":
                continue

            damage = game.projectile_manager.check_hit(
                enemy.rect
            )

            if damage > 0:
                enemy.squash()
                game.session.add_score(
                    settings.shot_kill_score
                )

        game.checkpoint_manager.update(game.player)

        if game.player.fell_out:
            game.player.fell_out = False

            if game.player.lives > 1:
                game.player.lives -= 1

                game.player.respawn(
                    game.checkpoint_manager.repsawn_point()
                )

                game.player.invincible_timer = settings.invincible_time

            else:
                game.player.lives = 0
                self.begin_defeat()
                return

        if game.player.rainbow_timer <= 0:
            for hazard_rect in game.tilemap.hazard_rects:
                if game.player.rect.colliderect(hazard_rect):
                    game.player.take_hit(hazard_rect.centerx)
        
        game.coin_manager.update(dt)

        collected = game.coin_manager.collect(game.player)

        if collected > 0:
            for _ in range(collected):
                game.session.add_coin()

        game.projectile_manager.update(dt, game.tilemap)

        if game.boss_room is not None:
            game.boss_room.update(
                dt,
                game.player,
                game.tilemap,
                game.projectile_manager,
                game.camera,
                game.session
            )

        if game.player.lives <= 0:
            game.change_scene("game_over")
            return

        for goal_rect in game.tilemap.goal_rects:
            if game.tilemap.is_goal_locked(goal_rect):
                continue

            if game.player.rect.colliderect(goal_rect):
                game.stage_manager.unlock_next_stage()
                game.level_complete_scene.calculate_rank()
                game.save_manager.save_game(game.stage_manager)

                game.change_scene("level_complete")
                return

        game.camera.update(game.player, dt)
        
    def draw(self, screen):
        game = self.game

        if game.effect is not None and not game.in_bonus_room:
            game.effect.draw_back(screen, game.camera)

        game.tilemap.draw(screen, game.camera)
        
        game.block_manager.draw(screen, game.camera)
        game.powerup_manager.draw(screen, game.camera)
        game.checkpoint_manager.draw(screen, game.camera)
        game.coin_manager.draw(screen, game.camera)
        game.enemy_manager.draw(screen, game.camera)

        if game.boss_room is not None:
            game.boss_room.draw(screen, game.camera)

        game.projectile_manager.draw(screen, game.camera)
        game.player.draw(screen, game.camera)

        if game.effect is not None and not game.in_bonus_room:
            game.effect.draw_front(screen, game.camera)

        if game.blackout_effect is not None and not game.in_bonus_room:
            game.blackout_effect.draw_front(screen, game.camera)

        if self.pipe_entering and self.active_pipe is not None:
            pipe_screen = game.camera.apply(self.active_pipe)

            covered_height = game.player.rect.bottom - self.active_pipe.top
            covered_height = max(0, covered_height)

            cover_rect = pygame.Rect(
                pipe_screen.x,
                pipe_screen.y,
                pipe_screen.width,
                covered_height
            )

            pygame.draw.rect(
                screen, (30, 160, 60), cover_rect
            )

            rim_rect = pygame.Rect(
                pipe_screen.x - 6,
                pipe_screen.y,
                pipe_screen.width + 12,
                16
            )

            pygame.draw.rect(screen, (20, 110, 40), rim_rect)
            pygame.draw.rect(screen, (15, 70, 30), rim_rect, 3)

        game.tilemap.draw_foreground_tiles(screen, game.camera)

        if game.boss_room is not None:
            game.boss_room.draw_ui(screen)