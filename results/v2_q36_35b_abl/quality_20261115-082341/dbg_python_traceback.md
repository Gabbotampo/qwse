### Root Cause

The service crashes because the `build_client` function in `settings.py` expects a `timeout` key within the `http` section of the configuration dictionary (`cfg["http"]["timeout"`), but the `prod.toml` file **does not contain a `timeout` key**.

When `load_settings("prod.toml")` parses `prod.toml`, it returns a dictionary where `cfg["http"]` is `{"base_url": "https://api.internal", "retries": 3}`. Accessing `cfg["http"]["timeout"]` raises a `KeyError` because the key is missing.

Note that `staging.toml` works because it explicitly includes `timeout = 5`.

### Minimal Fix

Add the `timeout` key to `prod.toml`. This is the minimal change that aligns `prod.toml` with the expectations of `build_client`.

**Updated `prod.toml`:**
```toml
[http]
base_url = "https://api.internal"
timeout = 5  # Added this line
retries = 3
```

### Alternative Minimal Fix (Code-side)

If you prefer not to modify the config file, you can make `build_client` robust to missing `timeout` by using `.get()` with a default value:

```python
# In settings.py, line 42
return HttpClient(
    base_url=cfg["http"]["base_url"],
    timeout=cfg["http"].get("timeout", 5)  # Default to 5 if missing
)
```

However, **adding `timeout` to `prod.toml`** is the most explicit and minimal fix, as it ensures the configuration is complete and self-documenting.