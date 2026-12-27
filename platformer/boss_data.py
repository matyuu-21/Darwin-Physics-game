BOSSES = {
    "boss_1": {
        "label": "f(x) = mx + b",
        "intro": "A straight line... and nowhere left to run.",
        "defeat": "Even a straight line must eventually end..",

        "health": 12,
        "width": 120,
        "height": 160,
        "color": (200, 70, 70),

        "walk_speed": 90,
        "charge_speed": 650,

        "idle_time": 1.6,
        "telegraph_time": 0.8,
        "recover_time": 1.2,

        "recover_damage_mult": 2
    },

    "boss_2": {
        "label": "f(x) = ax^2 + bx + c",
        "intro": "Every curve has its turning point. Yours is approaching",
        "defeat": "So... this is where the curve reaches its endpoint..",

        "health": 16,
        "width": 140,
        "height": 180,
        "color": (100, 160, 220),

        "slash_speed": 520,
        "slash_gravity": 1400,
        "slash_warning": 0.6,
        "slash_count": 3,
        "slash_gap": 0.8,

        "idle_time": 1.6,
        "recover_time": 1.2,
        "recover_damage_mult": 2,
        "walk_speed": 90
    },

    "boss_3": {
        "label": "f(x) = Asin(Bx)",
        "intro": "Can you keep your footing when the world itself beings to sway?",
        "defeat": "The world... has finally stopped moving.",
        
        "health": 20,
        "width": 130,
        "height": 170,
        "color": (180, 100, 220),
        "walk_speed": 90,

        "hover_amp": 70,
        "hover_speed": 3,
        "stop_distance": 320,

        "phase_two_health": 10,
        "phase_two_hover_amp": 100,
        "phase_two_hover_speed": 4.5,

        "wave_warning": 1,
        "wave_speed": 420,
        "wave_height": 90,
        "wave_width": 36,
        "wave_gap": 0.35,

        "asymptote_warning": 1.2,
        "asymptote_duration": 0.8,
        "asymptote_count": 3,
        "asymptote_width": 75,

        "phase_shift_warning": 0.9,

        "lunge_speed": 500,
        "lunge_warning": 0.8,
        "lunge_max_distance": 450,

        "idle_time": 1.6,
        "recover_time": 1.2,
        "recover_damage_mult": 2
    },

        "boss_4": {
        "label": "THE UPDRAFT",
        "intro": "Bends the air around you to its will", #placeholder
        "defeat": "placeholder",

        "health": 24,
        "width": 120,
        "height": 130,
        "color": (100, 200, 150),

        "idle_time": 1.5,
        "recover_time": 1.8,
        "recover_damage_mult": 2,

        "hover_amp": 45,
        "hover_speed": 2.5,
        "hover_drift": 65,

        "wind_warning": 0.9,
        "wind_duration": 2,
        "wind_force": 2600,

        "updraft_warning": 0.8,
        "updraft_duration": 1.7,
        "updraft_width": 190,
        "updraft_force": 5200,

        "wind_blade_warning": 0.75,
        "wind_blade_speed": 760
    },

    "boss_5": {
        "label": "THE SLIPSTREAM",
        "intro": "Momentum is everything, you should try keeping up.",
        "defeat": "The turbine finally loses its momentum",

        "health": 28,
        "width": 150,
        "height": 150,
        "color": (75, 155, 195),

        "hover_amp": 20,
        "hover_speed": 2,
        "hover_drift": 25,

        "idle_time": 0.65,
        "recover_time": 1.2,
        "recover_damage_mult": 2,

        "slipstream_warning": 1,
        "slipstream_duration": 2,
        "slipstream_force": 1100,

        "rotation_warning": 0.8,
        "rotation_duration": 1.8,
        "rotation_damage": 1,

        "rush_warning": 0.8,
        "rush_speed": 900,
        "rush_acceleration": 1800,
        "rush_max_speed": 1300,

        "deceleration_warning": 0.6,
        "shockwave_speed": 650,
        "shockwave_height": 90,
        "shockwave_damage": 1,
        "sweep_radius": 125,
        
        "stun_time": 2
    },

    "boss_6": {
        "label": "THE TEMPEST", #tuff doe right
        "intro": "I AMM THE STORM THAT IS APPROACHINGGGGG",
        "defeat": "placeholder i forgot what vergil said rn",

        "health": 32,
        "width": 180,
        "height": 150,
        "color": (105, 125, 190),

        "hover_amp": 35,
        "hover_speed": 2.5,
        "hover_drift": 70,

        "idle_time": 0.9,
        "recover_time": 1.2,
        "recover_damage_mult": 2,

        "lightning_warning": 0.8,
        "lightning_hazard_time": 0.6
    }

}