### Root Cause
The service crashes because the `build_client` function in `settings.py` expects a `timeout` key within the `cfg["http"]` dictionary, but the `prod.toml` configuration file is missing it.

This is a classic **configuration drift** issue:
- **Staging** has `timeout = 5`, so it works.
- **Prod** defines `retries = 3` but omits `timeout`, causing the `KeyError` when the code tries to access it.

### Minimal Fix
The most robust minimal fix is to make the `timeout` parameter **optional** in the code. This ensures that if `timeout` is missing in the config, the client defaults to a reasonable value (e.g., 5 seconds) instead of crashing.

**File:** `/srv/app/settings.py` (Line 42)

```python
# Change from:
# return HttpClient(base_url=cfg["http"]["base_url"], timeout=cfg["http"]["timeout"])

# To:
return HttpClient(
    base_url=cfg["http"]["base_url"], 
    timeout=cfg["http"].get("timeout", 5)  # Defaults to 5 if missing
)
```

*Note: If you prefer to keep the config strict, you could alternatively add `timeout = 5` directly to `prod.toml`, but the code fix above is safer against future config changes.*