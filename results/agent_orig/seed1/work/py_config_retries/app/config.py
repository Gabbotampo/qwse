import os
from dataclasses import dataclass


@dataclass
class Config:
    base_url: str = "http://localhost"
    retries: int = 2
    timeout: float = 5.0


def load_config(env=None) -> Config:
    env = os.environ if env is None else env
    cfg = Config()
    if "APP_BASE_URL" in env:
        cfg.base_url = env["APP_BASE_URL"].rstrip("/")
    if "APP_RETRIES" in env:
        try:
            cfg.retries = int(env["APP_RETRIES"])
        except ValueError:
            raise ValueError("APP_RETRIES must be a number") from None
        if cfg.retries < 0:
            raise ValueError("APP_RETRIES must be >= 0")
    if "APP_TIMEOUT" in env:
        try:
            cfg.timeout = float(env["APP_TIMEOUT"])
        except ValueError:
            raise ValueError("APP_TIMEOUT must be a number") from None
        if cfg.timeout <= 0:
            raise ValueError("APP_TIMEOUT must be positive")
    return cfg
