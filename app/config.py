import os


class Settings:
    port: int = int(os.getenv("PORT", "8000"))
    api_keys: set[str] = set(
        k.strip() for k in os.getenv("API_KEYS", "").split(",") if k.strip()
    )
    rate_limit_capacity: int = int(os.getenv("RATE_LIMIT_CAPACITY", "20"))
    rate_limit_refill: float = float(os.getenv("RATE_LIMIT_REFILL_PER_SEC", "2"))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")
    cors_origins: list[str] = [
        o.strip() for o in os.getenv("CORS_ORIGINS", "").split(",") if o.strip()
    ]


settings = Settings()
