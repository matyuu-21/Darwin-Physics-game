class StageManager:
    def __init__(self):
        self.stages = [
            {   
                "id": "classroom_1",
                "name": "classroom 1",
                "level_file": "classrooms/classroom_1.txt",
                "boss_id": "boss_1",
                "par_time": 120, #stage timers like mario
                "area": "classrooms",
                "effect": None,
                "intro_line": "place holder for intro line till i get something fire"
            },
            {
                "id": "classroom_2",
                "name": "classroom 2",
                "level_file": "classrooms/classroom_2.txt",
                "boss_id": "boss_2",
                "par_time": 150,
                "area": "classrooms",
                "effect": None,
                "unlock_after": "classroom_1",
                "intro_line": "placeholder aswell"
            },
            {
                "id": "classroom_3",
                "name": "classroom 3",
                "level_file": "classrooms/classroom_3.txt",
                "boss_id": "boss_3",
                "par_time": 180,
                "area": "classrooms",
                "effect": None,
                "unlock_after": "classroom_2",
                "intro_line": "placeholder 3"
            },
            {
                "id": "outside_1",
                "name": "Schoolyard",
                "level_file": "outside/outside_1.txt",
                "boss_id": "boss_4",
                "par_time": 180,
                "area": "outside",
                "effect": "draft", #like tamer winds
                "unlock_after": "classroom_3",
                "intro_line": "placeholder 4"
            },
            {
                "id": "outside_2",
                "name": "Highway",
                "level_file": "outside/outside_2.txt",
                "boss_id": "boss_5",
                "par_time": 210,
                "area": "outside",
                "effect": "wind",
                "unlock_after": "outside_1",
                "intro_line": "placeholder 5"
            },
            {
                "id": "outside_3",
                "name": "City",
                "level_file": "outside/outside_3.txt",
                "boss_id": "boss_6",
                "par_time": 240,
                "area": "outside",
                "effect": "storm",
                "blackout": True,
                "unlock_after": "outside_2",
                "intro_line": "placeholder"

            }
        ]

        self.unlocked_stages = [0] #0 only for real tho
        self.completed_stages = []
        self.best_ranks = {}
        self.current_stage = 0

    def get_current_stage(self):
        return self.stages[self.current_stage]

    def next_stage_id(self):
        next_index = self.current_stage + 1

        if next_index >= len(self.stages):
            return None

        return self.stages[next_index]["id"]
    
    def get_stage(self, index):
        if 0 <= index < len(self.stages):
            return self.stages[index]

        return None

    def is_unlocked(self, stage_id):
        if isinstance(stage_id, int):
            return stage_id in self.unlocked_stages

        for index, stage in enumerate(self.stages):
            if stage["id"] == stage_id:
                return index in self.unlocked_stages

        return False
    
    def select_stage(self, index):
        if self.is_unlocked(index):
            self.current_stage = index
            return True
        return False

    def unlock_next_stage(self):

        if self.current_stage < 0 or self.current_stage >= len(self.stages):
            return False

        completed_id = self.stages[self.current_stage]["id"]

        if self.current_stage not in self.completed_stages:
            self.completed_stages.append(self.current_stage)

        for index, stage in enumerate(self.stages):
            if stage.get("unlock_after") == completed_id:
                if index not in self.unlocked_stages:
                    self.unlocked_stages.append(index)

        return True

    def is_completed(self, index):
        return index in self.completed_stages

    def update_best_rank(self, stage_id, new_rank):
        rank_values = {
            "S": 4,
            "A": 3,
            "B": 2,
            "C": 1
        }

        current_rank = self.best_ranks.get(stage_id)

        if current_rank is None:
            self.best_ranks[stage_id] = new_rank
            return True

        if rank_values[new_rank] > rank_values[current_rank]:
            self.best_ranks[stage_id] = new_rank
            return True
        return False