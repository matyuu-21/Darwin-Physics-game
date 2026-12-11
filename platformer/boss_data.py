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

        "gravity_first": 4,
        "gravity_every": 5,
        "gravity_warning": 1,
        "gravity_planets": ["MOON", "JUPITER"],

        "idle_time": 1.6,
        "recover_time": 1.2,
        "recover_damage_mult": 2,

        "lunge_speed": 500,
        "lunge_warning": 0.8,
        "lunge_max_distance": 450,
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
        "wind_duration": 1.6,
        "wind_force": 1500,

        "updraft_warning": 0.8,
        "updraft_duration": 1.5,
        "updraft_width": 160,
        "updraft_force": 2600 #try 1600
    },

    "boss_5": {
        "base": "boss_2",
        "label": "The Faultline",
        "intro": "The ground beneath you is no longer stable.",
        "defeat": "The cracks... have stopped spreading.",

        "health": 26,
        "color": (170, 130, 90),
        "walk_speed": 115,
        "slash_speed": 680,
        "slash_count": 4
    },

    "boss_6": {
        "base": "boss_3",
        "label": "The Tempest",
        "intro": "The storm has swallowed the city. Can you withstand it?",
        "defeat": "At last... the sky grows quiet.",

        "health": 32,
        "color": (80, 100, 160),
        "walk_speed": 120,
        "hover_amp": 85,
        "hover_speed": 3.8,
        "lunge_speed": 650,
        "lunge_max_distance": 520
    }

}