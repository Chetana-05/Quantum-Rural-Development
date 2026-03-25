class Config:
    SECRET_KEY = "change-this-in-production"
    DEBUG = True

    # Objective weights for optimization scoring.
    WEIGHT_PROFIT = 0.55
    WEIGHT_WATER_EFFICIENCY = 0.25
    WEIGHT_RISK_PENALTY = 0.20

    # Search behavior.
    MAX_CANDIDATE_SPLITS = 11  # 0.0 to 1.0 in 0.1 steps
    MAX_SOLUTIONS_RETURNED = 5

    # Weather API configuration.
    WEATHER_API_BASE_URL = "https://api.open-meteo.com/v1/forecast"
    WEATHER_API_TIMEOUT_SECONDS = 15
