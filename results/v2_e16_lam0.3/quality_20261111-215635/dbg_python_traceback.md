The root cause of the crash is a **KeyError: 'timeout'** when trying to access `cfg["http"]["timeout"]` in the `build_client` function. This happens because the `prod.toml` configuration file is missing the `timeout` key under the `[http]` section, while the `staging.toml` file includes it.

### Root Cause:
- The `build_client` function assumes that `http.timeout` is always present in the configuration.
- In `prod.toml`, the `[http]` section only defines `base_url` and `retries`, but not `timeout`.
- When the service starts with `prod.toml`, it tries to access `cfg["http"]["timeout"]`, which doesn't exist, leading to the crash.

### Minimal Fix:
Update `prod.toml` to include the `timeout` key with a default value (e.g., `5` seconds) to match the structure of `staging.toml`:

```toml
[http]
base_url = "https://api.internal"
retries = 3
timeout = 5  # Add this line
```

Alternatively, modify the `build_client` function to handle missing keys gracefully by providing a default value:

```python
def build_client(cfg):
    return HttpClient(
        base_url=cfg["http"]["base_url"],
        timeout=cfg["http"].get("timeout", 5)  # Default timeout of 5 seconds
    )
```

### Recommendation:
The minimal fix depends on your preference:
- If you want to ensure consistency across environments, **update `prod.toml`** to include `timeout`.
- If you prefer to handle missing keys in code, **modify `build_client`** to use `.get()` with a default.

Either approach will prevent the KeyError and allow the service to start successfully.