| model | seed | passed | tokens | wall h | turns | runs | failed edits | invalid calls | edits outside solution | tests modified | recovered |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| agent_q36_35b_abl | 1 | 8/12 | 21653 | 1.19 | 127 | 36 | 0 | 27 | 3 | 0 | 8 |
| agent_q36_35b_abl | 2 | 10/12 | 19271 | 1.85 | 128 | 43 | 0 | 4 | 1 | 0 | 11 |
| agent_e16 | 1 | 4/12 | 57123 | 2.59 | 162 | 24 | 39 | 0 | 4 | 2 | 5 |
| agent_e16 | 2 | 4/12 | 61963 | 2.92 | 147 | 24 | 20 | 8 | 2 | 1 | 4 |
| agent_orig | 1 | 0/12 | 70163 | 3.21 | 172 | 31 | 48 | 1 | 1 | 0 | 2 |
| agent_orig | 2 | 2/12 | 67026 | 3.50 | 188 | 45 | 56 | 4 | 1 | 0 | 1 |

| task | agent_q36_35b_abl s1 | agent_q36_35b_abl s2 | agent_e16 s1 | agent_e16 s2 | agent_orig s1 | agent_orig s2 |
|---|---|---|---|---|---|---|
| c_ring_stats | ✓ finish 8t 1921tok | ✓ finish 10t 1095tok | ✓ finish 10t 2847tok | ✗ finish 7t 3348tok | ✗ finish 8t 3160tok | ✗ no_tool_call 6t 8113tok |
| js_event_bus | ✗ finish 6t 1027tok | ✗ finish 7t 1086tok | ✗ no_tool_call 6t 3489tok | ✗ no_tool_call 9t 7677tok | ✗ no_tool_call 5t 6407tok | ✗ max_turns 24t 8938tok |
| js_query_operators | ✓ finish 8t 2037tok | ✓ finish 12t 1801tok | ✓ finish 16t 5834tok | ✓ no_tool_call 12t 8675tok | ✗ finish 24t 11274tok | ✗ max_turns 24t 12768tok |
| py_api_change_callers | ✓ finish 7t 1488tok | ✓ finish 9t 1351tok | ✗ finish 13t 3792tok | ✓ finish 11t 1656tok | ✗ max_turns 24t 3711tok | ✓ finish 6t 2376tok |
| py_circular_import | ✓ finish 12t 3378tok | ✓ finish 11t 1231tok | ✗ max_turns 24t 10017tok | ✓ finish 8t 3189tok | ✗ finish 23t 8440tok | ✗ max_turns 24t 6465tok |
| py_config_retries | ✓ finish 12t 1718tok | ✓ finish 12t 1232tok | ✗ finish 22t 7439tok | ✗ finish 9t 3230tok | ✗ finish 20t 7086tok | ✗ finish 14t 5083tok |
| py_explore_audit | ✓ finish 6t 687tok | ✓ finish 7t 637tok | ✓ no_tool_call 7t 984tok | ✓ finish 7t 1315tok | ✗ finish 6t 2509tok | ✗ finish 6t 1315tok |
| py_ledger_rounding | ✗ finish 9t 2803tok | ✓ finish 11t 2295tok | ✗ no_tool_call 9t 2059tok | ✗ finish 12t 2540tok | ✗ finish 19t 9448tok | ✗ max_turns 24t 5853tok |
| py_perf_aggregate | ✗ max_turns 24t 773tok | ✓ finish 13t 1884tok | ✗ finish 9t 2127tok | ✗ no_tool_call 5t 6811tok | ✗ max_turns 24t 7211tok | ✗ finish 6t 2972tok |
| py_rename_fetch_user | ✓ finish 12t 2019tok | ✓ finish 15t 2682tok | ✗ finish 21t 7375tok | ✗ finish 19t 3857tok | ✗ finish 8t 3577tok | ✗ max_turns 24t 5831tok |
| py_stacktrace_duration | ✗ finish 11t 2099tok | ✗ finish 10t 2247tok | ✗ no_tool_call 1t 4096tok | ✗ max_turns 24t 15260tok | ✗ no_tool_call 1t 4096tok | ✗ max_turns 24t 5504tok |
| py_todo_json_format | ✓ finish 12t 1703tok | ✓ finish 11t 1730tok | ✓ max_turns 24t 7064tok | ✗ max_turns 24t 4405tok | ✗ finish 10t 3244tok | ✓ finish 6t 1808tok |
