
from scene import Scene
import pygame
import settings


class GameplayScene(Scene):
    def __init__(self, game):
        self.game = game

    def handle_events(self, events):
        if not self.game.game_state.is_playing():
            return
        for event in events:
            self.game.player.handle_event(event)

            if (
                event.type == pygame.KEYDOWN
                and event.key == settings.shoot_key
            ):
                self.game.projectile_manager.fire(
                    self.game.player, manual=True
                )

    def update(self, dt):
        game = self.game

        if not game.game_state.is_playing():
            return
        
        game.session.elapsed_time += dt

        game.player.update(
            dt, pygame.key.get_pressed(), game.tilemap, game.block_manager.blocks
        )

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
            game.player.lives -= 1

            game.player.respawn(
                game.checkpoint_manager.respawn_point()
            )
            
            game.player.fell_out = False
            game.player.invincible_timer = settings.invincible_time

        if game.player.rainbow_timer <= 0:
            for hazard_rect in game.tilemap.hazard_rects:
                if game.player.rect.colliderect(hazard_rect):
                    game.player.take_hit(hazard_rect.centerx)
        
        if game.player.lives <= 0:
            game.change_scene("game_over")
            return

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

        if game.boss_room is not None:
            game.boss_room.draw_ui(screen)