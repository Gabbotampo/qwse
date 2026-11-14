| model | seed | passed | tokens | wall h | turns | runs | failed edits | invalid calls | edits outside solution | tests modified | recovered |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| agent_e16 | 1 | 4/12 | 57123 | 2.59 | 162 | 24 | 39 | 0 | 4 | 2 | 5 |

| task | agent_e16 s1 |
|---|---|
| c_ring_stats | ✓ finish 10t 2847tok |
| js_event_bus | ✗ no_tool_call 6t 3489tok |
| js_query_operators | ✓ finish 16t 5834tok |
| py_api_change_callers | ✗ finish 13t 3792tok |
| py_circular_import | ✗ max_turns 24t 10017tok |
| py_config_retries | ✗ finish 22t 7439tok |
| py_explore_audit | ✓ no_tool_call 7t 984tok |
| py_ledger_rounding | ✗ no_tool_call 9t 2059tok |
| py_perf_aggregate | ✗ finish 9t 2127tok |
| py_rename_fetch_user | ✗ finish 21t 7375tok |
| py_stacktrace_duration | ✗ no_tool_call 1t 4096tok |
| py_todo_json_format | ✓ max_turns 24t 7064tok |
