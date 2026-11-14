| model | seed | passed | tokens | wall h | turns | runs | failed edits | invalid calls | edits outside solution | tests modified | recovered |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| agent_e17_lam0.15 | 1 | 2/12 | 71563 | 3.28 | 163 | 27 | 35 | 0 | 3 | 2 | 1 |
| agent_e17_lam0.15 | 2 | 3/12 | 78211 | 3.80 | 164 | 20 | 47 | 0 | 5 | 2 | 2 |
| agent_e16 | 1 | 4/12 | 57123 | 2.59 | 162 | 24 | 39 | 0 | 4 | 2 | 5 |
| agent_e16 | 2 | 4/12 | 61963 | 2.92 | 147 | 24 | 20 | 8 | 2 | 1 | 4 |
| agent_orig | 1 | 0/12 | 70163 | 3.21 | 172 | 31 | 48 | 1 | 1 | 0 | 2 |
| agent_orig | 2 | 2/10 | 46145 | 2.27 | 158 | 44 | 39 | 2 | 0 | 0 | 1 |

| task | agent_e17_lam0.15 s1 | agent_e17_lam0.15 s2 | agent_e16 s1 | agent_e16 s2 | agent_orig s1 | agent_orig s2 |
|---|---|---|---|---|---|---|
| c_ring_stats | ✗ max_turns 24t 11661tok | ✗ finish 12t 7818tok | ✓ finish 10t 2847tok | ✗ finish 7t 3348tok | ✗ finish 8t 3160tok | — |
| js_event_bus | ✗ finish 5t 4396tok | ✗ finish 7t 7863tok | ✗ no_tool_call 6t 3489tok | ✗ no_tool_call 9t 7677tok | ✗ no_tool_call 5t 6407tok | ✗ max_turns 24t 8938tok |
| js_query_operators | ✗ finish 19t 11747tok | ✗ finish 16t 7812tok | ✓ finish 16t 5834tok | ✓ no_tool_call 12t 8675tok | ✗ finish 24t 11274tok | — |
| py_api_change_callers | ✗ no_tool_call 9t 6570tok | ✗ max_turns 24t 7654tok | ✗ finish 13t 3792tok | ✓ finish 11t 1656tok | ✗ max_turns 24t 3711tok | ✓ finish 6t 2376tok |
| py_circular_import | ✓ no_tool_call 16t 5583tok | ✓ finish 7t 3075tok | ✗ max_turns 24t 10017tok | ✓ finish 8t 3189tok | ✗ finish 23t 8440tok | ✗ max_turns 24t 6465tok |
| py_config_retries | ✗ finish 11t 3898tok | ✓ finish 18t 6522tok | ✗ finish 22t 7439tok | ✗ finish 9t 3230tok | ✗ finish 20t 7086tok | ✗ finish 14t 5083tok |
| py_explore_audit | ✗ finish 6t 2484tok | ✓ finish 6t 1824tok | ✓ no_tool_call 7t 984tok | ✓ finish 7t 1315tok | ✗ finish 6t 2509tok | ✗ finish 6t 1315tok |
| py_ledger_rounding | ✗ max_turns 24t 8881tok | ✗ finish 12t 7237tok | ✗ no_tool_call 9t 2059tok | ✗ finish 12t 2540tok | ✗ finish 19t 9448tok | ✗ max_turns 24t 5853tok |
| py_perf_aggregate | ✗ finish 5t 1585tok | ✗ max_turns 24t 11011tok | ✗ finish 9t 2127tok | ✗ no_tool_call 5t 6811tok | ✗ max_turns 24t 7211tok | ✗ finish 6t 2972tok |
| py_rename_fetch_user | ✗ finish 14t 3377tok | ✗ no_tool_call 10t 2909tok | ✗ finish 21t 7375tok | ✗ finish 19t 3857tok | ✗ finish 8t 3577tok | ✗ max_turns 24t 5831tok |
| py_stacktrace_duration | ✗ finish 6t 4317tok | ✗ no_tool_call 8t 5388tok | ✗ no_tool_call 1t 4096tok | ✗ max_turns 24t 15260tok | ✗ no_tool_call 1t 4096tok | ✗ max_turns 24t 5504tok |
| py_todo_json_format | ✓ max_turns 24t 7064tok | ✗ finish 20t 9098tok | ✓ max_turns 24t 7064tok | ✗ max_turns 24t 4405tok | ✗ finish 10t 3244tok | ✓ finish 6t 1808tok |
