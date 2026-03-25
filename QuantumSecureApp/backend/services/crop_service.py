import json
from pathlib import Path
from typing import List, Dict


def load_crop_profiles() -> List[Dict]:
    data_path = Path(__file__).resolve().parents[2] / "data" / "crop_profiles.json"
    with data_path.open("r", encoding="utf-8") as f:
        return json.load(f)
