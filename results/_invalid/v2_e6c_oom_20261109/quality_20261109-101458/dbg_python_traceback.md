The root cause of the crash is a **KeyError: 'timeout'**, which occurs because the `build_client()` function is trying to access `cfg["http"]["timeout"]`, but the `prod.toml` file does **not** define the `timeout` key under the `[http]` section.

This means that the `prod.toml` file is missing the `timeout` configuration, which is required by the `HttpClient` constructor.

---

### ✅ Root Cause:
- The `prod.toml` file is missing the `timeout` key under the `[http]` section.
- The `build_client()` function assumes that `timeout` is present in the configuration.

---

### ✅ Minimal Fix:

To fix this issue, you can add the `timeout` key to the `prod.toml` file. For example:

```toml
[http]
base_url = "https://api.internal"
retries = 3
timeout = 10  # Add this line
```

Alternatively, if you want to make the configuration more robust, you can modify the `build_client()` function to handle missing keys gracefully, such as by providing a default value.

---

### ✅ Optional: Add Default Values in `build_client()`

In `settings.py`, modify the `build_client()` function like this:

```python
def build_client(cfg):
    return HttpClient(
        base_url=cfg["http"]["base_url"],
        timeout=cfg["http"].get("timeout", 10),  # default timeout of 10 seconds
        retries=cfg["http"].get("retries", 3)
    )
```

This way, even if `timeout` is missing in `prod.toml`, it will default to 10 seconds, and the service will start without crashing.

---

### ✅ Summary

- **Root Cause:** Missing `timeout` key in `prod.toml`.
- **Minimal Fix:** Add `timeout = 10` to `prod.toml`.
- **Optional Improvement:** Add default values in `build_client()` to avoid KeyError.