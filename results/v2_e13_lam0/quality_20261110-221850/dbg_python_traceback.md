The root cause of the crash is a **`KeyError: 'timeout'`** that occurs when the `build_client` function tries to access `cfg["http"]["timeout"]`, but the `timeout` key is missing in the configuration.

### Root Cause Analysis:

- The `prod.toml` file does **not** define the `timeout` key under the `[http]` section.
- The `build_client` function assumes that `timeout` is always present in the configuration.
- When the service starts with the `prod.toml` configuration, it tries to access `cfg["http"]["timeout"]`, which doesn't exist, leading to a `KeyError`.

### Minimal Fix:

To fix this issue, you need to ensure that the `timeout` key is present in the `[http]` section of the `prod.toml` file. You can do this by adding a default value for `timeout` in the `prod.toml` file.

#### ✅ Fix: Update `prod.toml` to include `timeout`

```toml
[http]
base_url = "https://api.internal"
retries = 3
timeout = 10  # Add a default timeout value
```

### Optional: Improve Robustness

If you want to make the configuration more robust, you can modify the `build_client` function to use a default value for `timeout` in case it's missing:

```python
def build_client(cfg):
    return HttpClient(
        base_url=cfg["http"]["base_url"],
        timeout=cfg["http"].get("timeout", 10)  # Default timeout of 10 seconds
    )
```

This way, even if `timeout` is missing, the client will still start with a default value.

---

### Summary:

- **Root Cause:** Missing `timeout` key in `prod.toml`.
- **Fix:** Add `timeout = 10` to `prod.toml`.
- **Optional Enhancement:** Use a default value in the `build_client` function to avoid KeyError in other environments.