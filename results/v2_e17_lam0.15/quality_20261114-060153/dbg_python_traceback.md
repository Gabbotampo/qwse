The root cause of the crash is a **KeyError: 'timeout'** when trying to access `cfg["http"]["timeout"]` in the `build_client` function. This happens because the `prod.toml` file does **not** define a `timeout` key under the `[http]` section, while the `staging.toml` does.

### Root Cause:
- The `prod.toml` file is missing the `timeout` configuration.
- The `build_client` function assumes that `http.timeout` is always present in the configuration.

### Minimal Fix:
To fix this issue, you can modify the `build_client` function to handle the case where `timeout` is not present in the configuration. One simple way is to use the `get` method of dictionaries, which allows you to provide a default value if the key is missing.

### Proposed Fix:
Update the `build_client` function in `settings.py` as follows:

```python
def build_client(cfg):
    return HttpClient(
        base_url=cfg["http"]["base_url"],
        timeout=cfg["http"].get("timeout", 10)  # Default timeout of 10 seconds
    )
```

### Explanation:
- `cfg["http"].get("timeout", 10)` will return `10` if `timeout` is not present in the `http` section.
- This prevents the `KeyError` and ensures the service starts even if `timeout` is missing in the configuration file.

This fix is minimal, backward-compatible, and ensures the service starts without crashing.