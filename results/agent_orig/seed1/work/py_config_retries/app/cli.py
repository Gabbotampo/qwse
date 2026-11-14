from .config import load_config


def describe_config(cfg) -> str:
    return "\n".join([
        f"base_url={cfg.base_url}",
        f"timeout={cfg.timeout}",
        f"retries={cfg.retries}",
    ])


if __name__ == "__main__":
    print(describe_config(load_config()))
