### Root Cause

The crash occurs because the `HttpClient` constructor is trying to access `cfg["http"]["timeout"]`, but the `prod.toml` configuration file does **not** define a `timeout` key under the `[http]` section. 

In contrast, the `staging.toml` file includes a `timeout` key, but the service is currently using the `prod.toml` configuration at startup.

### Minimal Fix

To fix this issue, you need to ensure that the `prod.toml` file includes the `timeout` key under the `[http]` section. This will prevent the `KeyError` when the service starts.

#### Updated `prod.toml`:
```toml
[http]
base_url = "https://api.internal"
timeout = 10  # Default timeout value (adjust as needed)
retries = 3
```

### Alternative Fix (Optional)

If you want to avoid adding a `timeout` to `prod.toml`, you could modify the `build_client` function to provide a default value for `timeout` in case it's missing:

```python
# In settings.py
def build_client(cfg):
    return HttpClient(
        base_url=cfg["http"]["base_url"],
        timeout=cfg["http"].get("timeout", 10)  # Default timeout of 10 seconds
    )
```

This approach makes the code more robust by handling missing keys gracefully.

### Summary

- **Root Cause:** Missing `timeout` key in `prod.toml`.
- **Fix:** Add `timeout = 10` (or another value) to `prod.toml` under `[http]`.
- **Alternative:** Use `.get("timeout", 10)` in `build_client` to handle missing keys.