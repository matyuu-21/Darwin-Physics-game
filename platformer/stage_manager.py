class StageManager:
    def __init__(self):
        self.stages = [
            {   
                "id": "classroom_1",
                "name": "classroom 1",
                "level_file": "classroom_1.txt",
                "boss_id": "boss_1",
                "par_time": 120 #stage timers like mario
            },
            {
                "id": "classroom_2",
                "name": "classroom 2",
                "level_file": "classroom_2.txt",
                "boss_id": "boss_2",
                "par_time": 150
            },
            {
                "id": "classroom_3",
                "name": "classroom 3",
                "level_file": "classroom_3.txt",
                "boss_id": "boss_3",
                "par_time": 180
            }
        ]

        self.unlocked_stages = [0, 1, 2] #0 only for real tho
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

        if self.current_stage not in self.completed_stages:
            self.completed_stages.append(self.current_stage)

        next_stage = self.current_stage

        if next_stage < len(self.stages):
            if next_stage not in self.unlocked_stages:
                self.unlocked_stages.append(next_stage)

            return True
        return False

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