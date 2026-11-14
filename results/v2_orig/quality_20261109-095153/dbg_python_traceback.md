The root cause of the crash is a **KeyError: 'timeout'** when the `build_client()` function tries to access `cfg["http"]["timeout"]`. This happens because the `prod.toml` file **does not define the `timeout` key** under the `[http]` section, but the code expects it to be present.

### Root Cause:
- The `prod.toml` file is missing the `timeout` key under the `[http]` section.
- The `build_client()` function assumes that `cfg["http"]["timeout"]` exists, but it doesn't in the `prod` environment.

---

### Minimal Fix:

To fix this issue, you can **add the `timeout` key** to the `prod.toml` file, or **make the code more resilient** by checking if the key exists before accessing it.

#### Option 1: Add `timeout` to `prod.toml`

```toml
[http]
base_url = "https://api.internal"
timeout = 10  # default value
retries = 3
```

This is the simplest and most maintainable fix.

---

#### Option 2: Make the code more robust (if you want to support multiple environments dynamically)

Update the `build_client()` function in `settings.py` to handle missing keys gracefully:

```python
from settings import load_settings

def build_client(cfg):
    return HttpClient(
        base_url=cfg["http"]["base_url"],
        timeout=cfg["http"].get("timeout", 10),  # default timeout of 10 seconds
        retries=cfg["http"].get("retries", 3)    # default retries of 3
    )
```

This way, even if `timeout` is missing, it will default to 10 seconds, and the app will not crash.

---

### ✅ Recommended Fix:
**Add `timeout = 10` to `prod.toml`**, as it's the most straightforward and maintainable solution.