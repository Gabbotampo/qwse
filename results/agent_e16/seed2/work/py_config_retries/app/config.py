import os
from dataclasses import dataclass


@dataclass
class Config:
    base_url: str = "http://localhost"
    timeout: float = 5.0
    retries: int = 2


def load_config(env=None) -> Config:
    env = os.environ if env is None else env
    cfg = Config()
    if "APP_BASE_URL" in env:
        cfg.base_url = env["APP_BASE_URL"].rstrip("/")
    if "APP_TIMEOUT" in env:
        try:
            cfg.timeout = float(env["APP_TIMEOUT"])
        except ValueError:
            raise ValueError("APP_TIMEOUT must be a number") from None
        if cfg.timeout <= 0:
            raise ValueError("APP_TIMEOUT must be positive")
    if "APP_RETRIES" in env:
        try:
            cfg.retries = int(env["APP_RETRIES"])
        except ValueError:
            raise ValueError("APP_RETRIES must be an integer") from None
        if cfg.retries < 0:
            raise ValueError("APP_RETRIES must be >= 0")
    return cfg

def describe_config(cfg: Config) -> str:
    lines = []
    lines.append(f"base_url={cfg.base_url}")
    lines.append(f"timeout={cfg.timeout}")
    lines.append(f"retries={cfg.retries}")
    return "\n".join(lines)
