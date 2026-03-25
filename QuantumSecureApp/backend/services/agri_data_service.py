import math
from functools import lru_cache
from pathlib import Path
from typing import Dict, Optional

import pandas as pd


DATASET_PATH = Path(__file__).resolve().parents[2] / "data" / "agri_historical_data.csv"
SUPPORTED_CROPS = ["Rice", "Wheat", "Millet", "Pulses"]


_REQUIRED_COLUMNS = {
    "soil_type",
    "rainfall_mm",
    "water_availability",
    "land_size_acres",
    "crop",
}


def _safe_std(series: pd.Series) -> float:
    value = float(series.std(ddof=0))
    if value <= 1e-6:
        return 1.0
    return value


def _normal_pdf_similarity(value: float, mean: float, std_dev: float) -> float:
    z = (value - mean) / std_dev
    return math.exp(-0.5 * z * z)


def _normalize_categorical(value: str) -> str:
    return str(value or "").strip().title()


def _normalize_water(value: str) -> str:
    return str(value or "").strip().lower()


def load_agri_dataset(dataset_path: Optional[Path] = None) -> pd.DataFrame:
    path = dataset_path or DATASET_PATH
    if not path.exists():
        raise FileNotFoundError("Agricultural dataset not found at {}".format(path))

    frame = pd.read_csv(path)
    missing = _REQUIRED_COLUMNS - set(frame.columns)
    if missing:
        raise ValueError("Dataset is missing required columns: {}".format(sorted(missing)))

    frame = frame.copy()
    frame["soil_type"] = frame["soil_type"].map(_normalize_categorical)
    frame["water_availability"] = frame["water_availability"].map(_normalize_water)
    frame["crop"] = frame["crop"].map(lambda value: str(value).strip().title())

    frame["rainfall_mm"] = frame["rainfall_mm"].astype(float)
    frame["land_size_acres"] = frame["land_size_acres"].astype(float)

    frame = frame[frame["crop"].isin(SUPPORTED_CROPS)]
    if frame.empty:
        raise ValueError("Dataset has no rows for supported crops: {}".format(SUPPORTED_CROPS))

    return frame


def train_crop_suitability_model(dataset: pd.DataFrame) -> Dict:
    total_rows = float(len(dataset))
    model = {
        "total_rows": int(total_rows),
        "crops": {},
    }

    for crop_name, group in dataset.groupby("crop"):
        soil_freq = group["soil_type"].value_counts(normalize=True).to_dict()
        water_freq = group["water_availability"].value_counts(normalize=True).to_dict()

        model["crops"][crop_name] = {
            "prior": len(group) / total_rows,
            "rainfall_mean": float(group["rainfall_mm"].mean()),
            "rainfall_std": _safe_std(group["rainfall_mm"]),
            "land_mean": float(group["land_size_acres"].mean()),
            "land_std": _safe_std(group["land_size_acres"]),
            "soil_freq": soil_freq,
            "water_freq": water_freq,
        }

    return model


def score_crop_from_trained_model(
    trained_model: Dict,
    crop_name: str,
    soil_type: str,
    rainfall_mm: float,
    water_availability: str,
    land_size_acres: float,
) -> float:
    crop_stats = trained_model.get("crops", {}).get(crop_name)
    if not crop_stats:
        return 0.0

    normalized_soil = _normalize_categorical(soil_type)
    normalized_water = _normalize_water(water_availability)

    soil_score = float(crop_stats["soil_freq"].get(normalized_soil, 0.05))
    water_score = float(crop_stats["water_freq"].get(normalized_water, 0.05))

    rainfall_score = _normal_pdf_similarity(
        rainfall_mm,
        crop_stats["rainfall_mean"],
        crop_stats["rainfall_std"],
    )
    land_score = _normal_pdf_similarity(
        land_size_acres,
        crop_stats["land_mean"],
        crop_stats["land_std"],
    )

    weighted_score = (
        0.25 * soil_score
        + 0.20 * water_score
        + 0.35 * rainfall_score
        + 0.20 * land_score
    )
    return max(0.0, min(1.0, weighted_score))


@lru_cache(maxsize=1)
def get_trained_suitability_model() -> Optional[Dict]:
    try:
        dataset = load_agri_dataset()
        return train_crop_suitability_model(dataset)
    except Exception:
        return None


def get_model_summary() -> Dict:
    model = get_trained_suitability_model()
    if not model:
        return {"enabled": False, "reason": "dataset unavailable or invalid"}

    return {
        "enabled": True,
        "total_rows": model["total_rows"],
        "trained_crops": sorted(model.get("crops", {}).keys()),
        "dataset_path": str(DATASET_PATH),
    }
