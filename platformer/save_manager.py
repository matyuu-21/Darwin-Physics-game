import json
from pathlib import Path

class SaveManager:
    def __init__(self):
        self.save_path = Path(__file__).parent / "save_data.json"

    def save_game(self, stage_manager):
        data = {
            "unlocked_stages": stage_manager.unlocked_stages,
            "completed_stages": stage_manager.completed_stages,
            "current_stage": stage_manager.current_stage,
            "best_ranks": stage_manager.best_ranks
        }

        with open(self.save_path, "w") as file:
            json.dump(data, file, indent=4)

    def load_game(self, stage_manager):
        if not self.save_path.exists():
            return
        with open(self.save_path, "r") as file:
            data = json.load(file)

        stage_manager.unlocked_stages = data.get(
            "unlocked_stages", [0]
        )

        stage_manager.completed_stages = data.get(
            "completed_stages", []
        )

        stage_manager.current_stage = data.get(
            "current_stage", 0
        )

        stage_manager.best_ranks = data.get(
            "best_ranks", {}
        )
