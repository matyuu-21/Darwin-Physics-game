from pathlib import Path

import pygame, settings

from tilemap import Tilemap
from player import Player
from camera import Camera
from coin_manager import CoinManager
from enemy_manager import EnemyManager
from ui import GameUI

from session import Session
from game_state import GameState
from scene_manager import SceneManager

from gameplay_scene import GameplayScene
from menu_scene import MenuScene
from pause_scene import PauseScene
from game_over_scene import GameOverScene
from hud import HUD
from projectile_manager import ProjectileManager
from checkpoint_manager import CheckpointManager
from level_complete_scene import LevelCompleteScene
from boss_room import BossRoom
from stage_manager import StageManager
from stage_select_scene import StageSelectScene
from save_manager import SaveManager
from boss_data import BOSSES
from block_manager import BlockManager
from powerup_manager import PowerUpManager
from effects import Effect

class Fade:
    def __init__(self, screen):
        self.screen = screen

        self.surface = pygame.Surface(screen.get_size())
        self.surface.fill((0, 0, 0))

        self.alpha = 0 
        self.active = False
        self.fading_out = False

        self.timer = 0
        self.callback = None

    def start(self, callback):
        if self.active:
            return

        self.active = True
        self.fading_out = True

        self.alpha = 0
        self.timer = 0
        self.callback = callback

    def update(self, dt):
        if not self.active:
            return

        self.timer += dt

        progress = min(self.timer / settings.fade_time, 1)

        if self.fading_out:
            self.alpha = int(255 * progress)

            if progress >= 1:
                if self.callback:
                    self.callback()

                self.callback = None
                self.fading_out = False
                self.timer = 0
        else:
            self.alpha = int(255 * (1 - progress))

            if progress >= 1:
                self.alpha = 0
                self.active = False

    def draw(self, screen):
        if not self.active:
            return

        self.surface.set_alpha(self.alpha)
        screen.blit(self.surface, (0, 0))
 
class Game:
    def __init__(self):
        pygame.init()

        self.screen = pygame.display.set_mode(
            (settings.screen_width, settings.screen_height)
        )
        pygame.display.set_caption("DARWIN'S PLATFORMER")

        self.clock = pygame.time.Clock()
        self.fade = Fade(self.screen)

        self.in_bonus_room = False
        self.saved_world = None
        self.bonus_room_timer = 0 
        self.bonus_return_position = None

        self.stage_intro_active = False
        self.stage_intro_timer = 0

        self.running = True
        self.show_debug = False

        self.base_path = Path(__file__).resolve().parent

        self.background_color = (110, 190, 235)
        self.ui = GameUI()
        self.hud = HUD()

        self.session = Session()
        self.game_state = GameState()
        self.scene_manager = SceneManager()
        self.stage_manager = StageManager()
        self.save_manager = SaveManager()
        self.save_manager.load_game(self.stage_manager)

        self.stage_manager.unlocked_stages = list(range(len(self.stage_manager.stages))) # for testing

        self.menu_scene = MenuScene(self)
        self.gameplay_scene = GameplayScene(self)
        self.pause_scene = PauseScene(self)
        self.game_over_scene = GameOverScene(self)
        self.level_complete_scene = LevelCompleteScene(self)

        self.scene_manager.add_scene("menu", self.menu_scene)
        self.scene_manager.add_scene("gameplay", self.gameplay_scene)
        self.scene_manager.add_scene("pause", self.pause_scene)
        self.scene_manager.add_scene("game_over", self.game_over_scene)
        self.scene_manager.add_scene("level_complete", self.level_complete_scene)
        self.scene_manager.add_scene("stage_select", StageSelectScene(self))

        self.restart_level()

        self.change_scene("menu")
        self.game_state.change_state("menu")

    def restart_level(self):
        self.tilemap = Tilemap()

        stage = self.stage_manager.get_current_stage()
        level_file = stage["level_file"]
        self.boss_id = stage["boss_id"]

        effect_type = stage.get("effect")

        if effect_type is None:
            self.effect = None
        else:
            self.effect = Effect(effect_type)
            self.effect.game = self

        if stage.get("blackout", False):
            self.blackout_effect = Effect("blackout")
            self.blackout_effect.game = self
        else:
            self.blackout_effect = None

        self.level_path = (
            self.base_path / "levels" / level_file
        )

        self.tilemap.load(self.level_path)

        self.block_manager = BlockManager(self.tilemap)
        self.powerup_manager = PowerUpManager()

        self.player = Player(self.tilemap.spawn_point)
        self.coin_manager = CoinManager(self.tilemap)
        self.enemy_manager = EnemyManager(self.tilemap)
        self.checkpoint_manager = CheckpointManager(self.tilemap)
        self.projectile_manager = ProjectileManager()

        self.camera = Camera(
            self.tilemap.width_px,
            self.tilemap.height_px
        )

        self.boss_room = None

        if self.tilemap.boss_room_col is not None:
            self.boss_room = BossRoom(
                self.boss_id,
                self.tilemap
            )

        self.session.score = 0
        self.session.coins = 0
        self.session.double_score_timer = 0
        self.session.elapsed_time = 0
        self.session.extra_life_notice_timer = 0

        self.game_state.change_state("playing")

    
    def retry_boss(self):
        # Restore Darwin's lives.
        self.player.lives = settings.max_lives

        # Respawn at the most recently activated checkpoint.
        self.player.respawn(
            self.checkpoint_manager.respawn_point()
        )

        self.player.fell_out = False
        self.player.invincible_timer = settings.invincible_time

        # Reset the boss and reopen the entrance.
        self.boss_room.reset()

        # Return the camera to normal player following.
        self.camera.unlock()

        # Remove any projectiles from the previous attempt.
        self.projectile_manager.clear()

        # Return to gameplay.
        self.change_scene("gameplay")

    
    def debug_teleport_to_boss(self):
        if self.boss_room is None:
            return

        # Reset the boss room before testing again.
        self.boss_room.reset()

        self.camera.unlock()
        self.projectile_manager.clear()

        self.player.lives = settings.max_lives

        # Find the floor immediately before the boss room.
        floor_col = self.tilemap.boss_room_col - 1
        floor_row = None

        for row in range(self.tilemap.height):
            if self.tilemap.is_solid(floor_col, row):
                floor_row = row
                break

        if floor_row is None:
            print("Debug error: no floor found before boss room.")
            return

        # Place Darwin three tiles before the entrance.
        spawn_x = (
            self.tilemap.boss_room_left - 3 * settings.tile
        )

        spawn_y = (
            floor_row * settings.tile
            - settings.player_height
        )

        self.player.respawn((spawn_x, spawn_y))
        self.player.fell_out = False
        self.player.invincible_timer = 0

    def debug_next_level(self):
        # Cycle through the boss test levels.
        next_stage = (
            self.stage_manager.current_stage + 1
        ) % len(self.stage_manager.stages)

        self.stage_manager.current_stage = next_stage
        
        self.restart_level()
        self.change_scene("gameplay")

    def start_stage(self, stage_id):
        for index, stage in enumerate(self.stage_manager.stages):
            if stage["id"] == stage_id:

                if not self.stage_manager.is_unlocked(stage_id):
                    return

                self.fade.start(
                    lambda: self.load_stage(index)
                )
                return

    def load_stage(self, index):
        self.stage_manager.current_stage = index

        self.restart_level()
        self.change_scene("gameplay")

        self.stage_intro_active = True
        self.stage_intro_timer = settings.stage_intro_time

    def enter_bonus_room(self):
        if self.in_bonus_room:
            return

        self.fade.start(self.load_bonus_room)

    def load_bonus_room(self):
        self.saved_world = {
            "tilemap": self.tilemap,
            "block_manager": self.block_manager,
            "powerup_manager": self.powerup_manager,
            "coin_manager": self.coin_manager,
            "enemy_manager": self.enemy_manager,
            "checkpoint_manager": self.checkpoint_manager,
            "projectile_manager": self.projectile_manager,
            "camera": self.camera,
            "boss_room": self.boss_room,
            "player_Lives": self.player.lives
        }

        self.tilemap = Tilemap()

        bonus_path = self.base_path / "levels" / "bonus_room.txt"
        self.tilemap.load(bonus_path)

        self.block_manager = BlockManager(self.tilemap)
        self.powerup_manager = PowerUpManager()
        self.coin_manager = CoinManager(self.tilemap)
        self.enemy_manager = EnemyManager(self.tilemap)
        self.checkpoint_manager = CheckpointManager(self.tilemap)
        self.projectile_manager = ProjectileManager()

        self.camera = Camera(
            self.tilemap.width_px,
            self.tilemap.height_px
        )

        self.boss_room = None

        self.player.respawn(self.tilemap.spawn_point)
        self.player.lives = self.saved_world["player_Lives"]
        self.player.fell_out = False
        self.player.invincible_timer = 0

        self.in_bonus_room = True
        self.bonus_room_timer = settings.bonus_room_time

    def exit_bonus_room(self):
        if not self.in_bonus_room or self.saved_world is None:
            return

        self.fade.start(self.restore_original_world)

    def restore_original_world(self):
        world = self.saved_world

        self.tilemap = world["tilemap"]
        self.block_manager = world["block_manager"]
        self.powerup_manager = world["powerup_manager"]
        self.coin_manager = world["coin_manager"]
        self.enemy_manager = world["enemy_manager"]
        self.checkpoint_manager = world["checkpoint_manager"]
        self.projectile_manager = world["projectile_manager"]
        self.camera = world["camera"]
        self.boss_room = world["boss_room"]

        return_position = self.bonus_return_position

        if return_position is None:
            return_position = self.tilemap.spawn_point

        self.player.respawn(return_position)
        self.player.fell_out = False
        self.player.invincible_timer = settings.invincible_time

        self.player.vel.y = -180
        self.player.on_ground = False

        self.in_bonus_room = False
        self.bonus_room_timer = 0
        self.bonus_return_position = None
        self.saved_world = None


    def change_scene(self, scene_name):
        self.scene_manager.change_scene(scene_name)

        if scene_name == "gameplay":
            self.game_state.change_state("playing")
        elif scene_name == "menu":
            self.game_state.change_state("menu")
        elif scene_name == "pause":
            self.game_state.change_state("paused")
        elif scene_name == "game_over":
            self.game_state.change_state("game_over")
        elif scene_name == "level_complete":
            self.game_state.change_state("level_complete")

    def handle_events(self):
        events = pygame.event.get()

        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
            if self.fade.active:
                return

            if self.stage_intro_active:
                if event.type == pygame.KEYDOWN:
                    if event.key in (
                        pygame.K_RETURN, pygame.K_SPACE
                    ):
                        self.stage_intro_active = False

                return
            
            elif event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    if self.game_state.is_playing():
                        self.change_scene("pause")

                    elif self.game_state.is_paused():
                        self.change_scene("gameplay")

                    else:
                        self.running = False

                elif event.key == pygame.K_F3:
                    self.show_debug = not self.show_debug

                elif (
                    event.key == pygame.K_F5
                    and settings.debug_keys
                    and self.game_state.is_playing()
                ):
                    self.debug_teleport_to_boss()

                elif (
                    event.key == pygame.K_F6
                    and settings.debug_keys
                    and self.game_state.is_playing()
                ):
                    self.debug_next_level()

                elif event.key == pygame.K_r:
                    if self.game_state.is_playing():

                        # Do not allow a normal respawn during a boss fight.
                        boss_active = (
                            self.boss_room is not None
                            and self.boss_room.is_started()
                        )

                        if not boss_active:
                            self.player.respawn(
                                self.tilemap.spawn_point
                            )

                            self.player.fell_out = False

        # ESC is handled above, so don't send it to the active scene.
        scene_events = [
            event for event in events
            if not (
                event.type == pygame.KEYDOWN
                and event.key == pygame.K_ESCAPE
            )
        ]

        self.scene_manager.handle_events(scene_events)

    def update(self, dt):
        dt = min(dt, 1 / 30)

        if self.fade.active:
            self.fade.update(dt)
            return

        if self.stage_intro_active:
            self.stage_intro_timer -= dt

            if self.stage_intro_timer <= 0:
                self.stage_intro_active = False

            return
        self.session.update(dt)
        self.scene_manager.update(dt)

    def draw_text(self, text, x, y, color=(255, 255, 255)):
        image = self.font.render(text, True, color)
        self.screen.blit(image, (x, y))

    def draw_debug(self):
        debug_lines = [
            f"FPS: {self.clock.get_fps():.1f}",
            f"Position: X {self.player.pos.x:.1f} Y {self.player.pos.y:.1f}",
            f"Velocity: X {self.player.vel.x:.1f} Y {self.player.vel.y:.1f}",
            f"On ground: {self.player.on_ground}",
            f"Coyote timer: {self.player.coyote_timer:.3f}",
            f"Jump buffer: {self.player.jump_buffer_timer:.3f}",
            f"Planet: {self.player.planet_name}"
        ]

        background = pygame.Surface((380, 190))
        background.set_alpha(180)
        background.fill((20, 20, 20))

        self.screen.blit(background, (10, 100))

        for index, line in enumerate(debug_lines):
            image = self.debug_font.render(
                line, True, (255, 255, 255)
            )
            self.screen.blit(
                image, (20, 110 + index * 24)
            )

    def draw_stage_intro(self):
        stage = self.stage_manager.get_current_stage()

        boss = BOSSES.get(self.boss_id, {})
        boss_label = boss.get("label", "Unknown boss")

        gravity = self.player.gravity_scale
        planet = self.player.planet_name

        overlay = pygame.Surface(
            (settings.screen_width, settings.screen_height)
        )
        overlay.set_alpha(190)
        overlay.fill((10, 15, 30))

        self.screen.blit(overlay, (0, 0))

        title_font = pygame.font.Font(None, 76)
        info_font = pygame.font.Font(None, 42)
        small_font = pygame.font.Font(None, 30)

        title = title_font.render(
            stage["name"].upper(),
            True, (255, 255 ,255)
        )

        boss_text = info_font.render(
            boss_label, True, (255, 190, 180)
        )

        gravity_text = info_font.render(
            f"{gravity:.1f}x GRAVITY - {planet}",
            True, (120, 210, 255)
        )

        skip_text = small_font.render(
            "ENTER / SPACE - SKIP",
            True, (190, 190, 190)
        )

        center_x = settings.screen_width // 2
        center_y = settings.screen_height // 2

        self.screen.blit(
            title, title.get_rect(center=(center_x, center_y - 110))
        )

        self.screen.blit(
            boss_text,
            boss_text.get_rect(center=(center_x, center_y))
        )

        self.screen.blit(
            gravity_text,
            gravity_text.get_rect(center=(center_x, center_y + 65))
        )

        self.screen.blit(
            skip_text,
            skip_text.get_rect(center=(center_x, center_y + 160))
        )


    def draw(self):
        self.screen.fill(self.background_color)

        self.scene_manager.draw(self.screen)

        if self.game_state.is_playing():

            self.hud.draw_gameplay(self.screen,self)

            if self.show_debug:
                self.hud.draw_debug(self.screen,self)

        if self.stage_intro_active:
            self.draw_stage_intro()
            
        self.fade.draw(self.screen)

        pygame.display.flip()

    def draw_foreground_tiles(self, screen, camera):
        tile_size = settings.tile

        for row in range(self.height):
            for col in range(self.width):
                if self.tiles[row][col] != "#":
                    continue

                tile_rect = pygame.Rect(
                    col * tile_size,
                    row * tile_size,
                    tile_size,
                    tile_size
                )

                if self.gate_closed and col == self.boss_room_col:
                    tile_color = settings.boss_get_color
                    frame_color = (60, 15, 25)
                else:
                    tile_color = (145, 95, 55)
                    frame_color  = (85, 50, 30)

                pygame.draw.rect(
                    screen, tile_color, camera.apply(tile_rect)
                )

                pygame.draw.rect(
                    screen, frame_color, camera.apply(tile_rect), 2
                )
    
    def run(self):

        while self.running:
            dt = self.clock.tick(settings.fps) / 1000

            self.handle_events()
            self.update(dt)
            self.draw()



if __name__ == "__main__":
    game = Game()
    game.run()
    pygame.quit()