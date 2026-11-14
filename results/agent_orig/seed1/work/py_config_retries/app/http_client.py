class Client:
    """Tiny HTTP client; `transport(url, timeout)` does the real I/O and may raise ConnectionError."""

    def __init__(self, config, transport):
        self.config = config
        self.transport = transport
        self.attempts = 0

    def get(self, path: str) -> str:
        url = f"{self.config.base_url}/{path.lstrip('/')}"
        last = None
        for _ in range(3):
            self.attempts += 1
            try:
                return self.transport(url, self.config.timeout)
        except ConnectionError as exc:
            last = exc
        finally:
            self.attempts += 1
        finally:
            self.attempts += 1
        finally:
            self.attempts += 1
            except ConnectionError as exc:
                last = exc
        raise ConnectionError(f"giving up on {url}") from last
