The root cause of the crash is a **KeyError: 'timeout'**, which occurs because the `build_client()` function is trying to access `cfg["http"]["timeout"]`, but the `prod.toml` file does **not** define the `timeout` key under the `[http]` section.

### Root Cause:
- The `prod.toml` file is missing the `timeout` key under the `[http]` section.
- The `build_client()` function assumes that `timeout` is always present in the configuration.
- When the service starts, it tries to access `cfg["http"]["timeout"]` but finds it missing, leading to a `KeyError`.

---

### Minimal Fix:

To fix this issue, you need to **add the `timeout` key** to the `prod.toml` file. Since the `staging.toml` has a `timeout = 5`, you can use the same value for `prod.toml` as a default.

**Update `prod.toml` to:**

```toml
[http]
base_url = "https://api.internal"
timeout = 5
retries = 3
```

---

### Optional: Make the Configuration More Robust

If you want to make the configuration more robust, you can modify the `build_client()` function to handle missing keys gracefully, for example:

```python
def build_client(cfg):
    http_config = cfg.get("http", {})
    return HttpClient(
        base_url=http_config.get("base_url"),
        timeout=http_config.get("timeout", 5),  # default timeout of 5 seconds
        retries=http_config.get("retries", 3)
    )
```

This way, even if `timeout` is missing, it will default to 5 seconds, and the service will not crash.

---

### ✅ Summary:
- **Root Cause:** Missing `timeout` key in `prod.toml`.
- **Minimal Fix:** Add `timeout = 5` to `prod.toml`.
- **Optional Enhancement:** Add default values in `build_client()` to avoid KeyError.