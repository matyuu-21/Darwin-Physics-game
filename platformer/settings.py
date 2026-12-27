import pygame

screen_width = 1280
screen_height = 900

fps = 60
fade_time = 0.50
stage_intro_time = 2

tile = 64 #tile pixels

player_width = 52
player_height = tile
grown_player_height = tile * 2

use_player_sprites = True

#movements per pixel per second
max_run = 380
ground_accel = 2600
ground_friction = 3000
air_accel = 1800
turn_boost = 1.5

jump_height_tiles = 3.5
time_to_apex = 0.40

#gravity 
earth_gravity = 2 * (jump_height_tiles * tile) / time_to_apex ** 2
jump_speed = earth_gravity * time_to_apex

fall_mult = 1.3 #multiplier
jump_cut = 0.45
max_fall = 1500 #max downward speed

powerup_rise_time = 0.35
super_jump_time = 8
super_jump_mult = 1.5

double_score_time = 10

rainbow_time = 8
rainbow_speed_mult = 1.35

bonus_room_time = 20
bonus_room_fade_time = 0.5

coyote_time = 0.10 #jump time after a ledge
jump_buffer = 0.12 #remembering jump press

PLANETS = {
    "EARTH": 1,
    "MOON": 0.5,
    "JUPITER": 1.5
}

gravity_jump_mode = "same_speed"

camera_smooth = 8
camera_pan_speed = 500
camera_look_ahead = 100
camera_dead_zone = 80

coin_score = 10
stomp_score = 100
shot_kill_score = 50
block_bump_height = 12
block_bump_time = 0.12

#other enemy stats
enemy_width = 52
enemy_height = 52
enemy_speed = 90
enemy_active_margin = 400
stomp_bounce = 650
stomp_bounce_held = 900
stomp_forgiveness = 16
boss_stomp_damage = 2
boss_stomp_bounce = 900
enemy_squash_time = 0.25

starting_lives = 3
max_lives = 5
invincible_time = 1.5

hit_knockback_x = 380
hit_knockback_y = -520

shoot_always = False
shoot_key = pygame.K_f
shot_speed = 720
shot_cooldown = 0.25
shot_lifetime = 1.2
max_shots = 3
shot_width = 24
shot_height = 12
shot_damage = 5 #1 for normal 5 for testing

checkpoint_color = (0, 200, 255)
checkpoint_width = 40
checkpoint_height = 64

#door stuff
goal_width = 48
goal_height = 80
goal_color = (40, 190, 100)
goal_frame_color = (25, 90, 55)

#boss arena
boss_room_columns = 20
boss_trigger_tiles = 2
boss_intro_time = 2.2
boss_entrance_time = 2
boss_gate_color = (120, 30, 40)
boss_score = 500
boss_hit_flash = 0.12
boss_defeat_time = 1.5

# Debug boss testing
debug_keys = False

#rankings
rank_s_coin_ratio = 0.90
rank_a_time_ratio = 1.25
rank_a_coin_ratio = 0.75
rank_b_time_ratio = 1.50
rank_b_coin_ratio = 0.50