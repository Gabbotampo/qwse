### ✅ Root Cause

The service crashes at startup due to a `KeyError: 'timeout'` when trying to access `cfg["http"]["timeout"]` in the `build_client` function.

**Why?**

- The `prod.toml` file **does not define** the `timeout` key under the `[http]` section.
- The `build_client` function assumes that `timeout` is always present in the configuration.
- When the service starts with the `prod.toml` configuration, it tries to access `cfg["http"]["timeout"]`, which does not exist, leading to the `KeyError`.

---

### ✅ Minimal Fix

To fix this issue, you need to ensure that the `timeout` key is defined in the `prod.toml` file, or modify the `build_client` function to handle missing keys gracefully.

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

#### ✅ Option 2 (Alternative): Add a default value in `build_client`

If you want to keep `prod.toml` as is and allow for optional `timeout`, you can modify the `build_client` function to use a default value:

```python
def build_client(cfg):
    return HttpClient(
        base_url=cfg["http"]["base_url"],
        timeout=cfg["http"].get("timeout", 10)  # default timeout of 10
    )
```

✅ This is also a valid fix and allows for flexibility in configuration.

---

### ✅ Recommendation

**Best Practice:** Add `timeout = 10` to `prod.toml` to ensure the configuration is complete and consistent with `staging.toml`.

✅ **Minimal Fix:**

```toml
[http]
base_url = "https://api.internal"
timeout = 10
retries = 3
```