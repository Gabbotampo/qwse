### ✅ Root Cause

The service crashes at startup due to a `KeyError: 'timeout'` when trying to access `cfg["http"]["timeout"]` in the `build_client` function.

**Why?**

- The `prod.toml` file **does not define** the `timeout` key under the `[http]` section.
- The `build_client` function assumes that `cfg["http"]["timeout"]` always exists.
- When the service starts with the `prod.toml` configuration, it tries to access `cfg["http"]["timeout"]`, which is missing, causing the crash.

---

### ✅ Minimal Fix

To fix this issue, you need to **ensure that the `timeout` key is defined in the `prod.toml` file**, or **make the code more robust** by checking for the key before accessing it.

#### ✅ Option 1: Add `timeout` to `prod.toml`

**Fix:**

Update `prod.toml` to include the `timeout` key:

```toml
[http]
base_url = "https://api.internal"
timeout = 10  # default timeout value
retries = 3
```

✅ This is the **minimal fix** — it ensures the configuration is complete and avoids the KeyError.

---

#### ✅ Option 2: Add a default value in code (if you want to support optional config)

If you want to make the code more robust and allow for optional `timeout` values, you can modify the `build_client` function to use a default:

```python
def build_client(cfg):
    return HttpClient(
        base_url=cfg["http"]["base_url"],
        timeout=cfg["http"].get("timeout", 10)  # default timeout of 10 seconds
    )
```

✅ This is a **good practice** for handling optional configuration keys.

---

### ✅ Summary

- **Root Cause:** Missing `timeout` key in `prod.toml`.
- **Minimal Fix:** Add `timeout = 10` to `prod.toml`.
- **Bonus:** Use `.get("timeout", 10)` in code to avoid KeyError in the future.