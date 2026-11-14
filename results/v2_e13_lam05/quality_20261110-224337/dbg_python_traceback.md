The root cause of the crash is a **KeyError: 'timeout'** that occurs when the application tries to access `cfg["http"]["timeout"]` in the `build_client` function. 

### Root Cause Analysis:
1. The `build_client` function expects the `http` section in the TOML configuration file to contain both `base_url` and `timeout` keys.
2. However, the `prod.toml` file only defines `base_url` and `retries`, but **missing the `timeout` key**.
3. When the application starts and tries to load the `prod.toml` configuration, it fails with a KeyError because it can't find the `timeout` key.

### Minimal Fix:
The fix is to add the missing `timeout` key to the `prod.toml` file. Since the `staging.toml` has `timeout = 5`, we can use the same value for consistency.

**Fixed prod.toml:**
```toml
[http]
base_url = "https://api.internal"
timeout = 5
retries = 3
```

### Summary:
- **Root Cause:** Missing `timeout` key in `prod.toml`
- **Fix:** Add `timeout = 5` to `prod.toml`
- **Impact:** Application will start successfully without crashing