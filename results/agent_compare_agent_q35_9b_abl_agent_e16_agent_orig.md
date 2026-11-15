| model | seed | passed | tokens | wall h | turns | runs | failed edits | invalid calls | edits outside solution | tests modified | recovered |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| agent_q35_9b_abl | 1 | 6/12 | 53289 | 2.57 | 201 | 77 | 4 | 9 | 4 | 0 | 7 |
| agent_q35_9b_abl | 2 | 7/12 | 48091 | 2.32 | 211 | 88 | 1 | 13 | 3 | 0 | 8 |
| agent_e16 | 1 | 4/12 | 57123 | 2.59 | 162 | 24 | 39 | 0 | 4 | 2 | 5 |
| agent_e16 | 2 | 4/12 | 61963 | 2.92 | 147 | 24 | 20 | 8 | 2 | 1 | 4 |
| agent_orig | 1 | 0/12 | 70163 | 3.21 | 172 | 31 | 48 | 1 | 1 | 0 | 2 |
| agent_orig | 2 | 2/12 | 67026 | 3.50 | 188 | 45 | 56 | 4 | 1 | 0 | 1 |

| task | agent_q35_9b_abl s1 | agent_q35_9b_abl s2 | agent_e16 s1 | agent_e16 s2 | agent_orig s1 | agent_orig s2 |
|---|---|---|---|---|---|---|
| c_ring_stats | ✗ no_tool_call 10t 6318tok | ✗ no_tool_call 11t 5364tok | ✓ finish 10t 2847tok | ✗ finish 7t 3348tok | ✗ finish 8t 3160tok | ✗ no_tool_call 6t 8113tok |
| js_event_bus | ✗ max_turns 24t 7353tok | ✗ no_tool_call 6t 5756tok | ✗ no_tool_call 6t 3489tok | ✗ no_tool_call 9t 7677tok | ✗ no_tool_call 5t 6407tok | ✗ max_turns 24t 8938tok |
| js_query_operators | ✗ finish 14t 3712tok | ✓ max_turns 24t 7504tok | ✓ finish 16t 5834tok | ✓ no_tool_call 12t 8675tok | ✗ finish 24t 11274tok | ✗ max_turns 24t 12768tok |
| py_api_change_callers | ✓ finish 13t 1306tok | ✓ finish 13t 1673tok | ✗ finish 13t 3792tok | ✓ finish 11t 1656tok | ✗ max_turns 24t 3711tok | ✓ finish 6t 2376tok |
| py_circular_import | ✗ max_turns 24t 12016tok | ✗ max_turns 24t 5067tok | ✗ max_turns 24t 10017tok | ✓ finish 8t 3189tok | ✗ finish 23t 8440tok | ✗ max_turns 24t 6465tok |
| py_config_retries | ✓ finish 22t 3118tok | ✓ finish 20t 2660tok | ✗ finish 22t 7439tok | ✗ finish 9t 3230tok | ✗ finish 20t 7086tok | ✗ finish 14t 5083tok |
| py_explore_audit | ✓ finish 11t 1053tok | ✓ finish 21t 2214tok | ✓ no_tool_call 7t 984tok | ✓ finish 7t 1315tok | ✗ finish 6t 2509tok | ✗ finish 6t 1315tok |
| py_ledger_rounding | ✓ finish 22t 5396tok | ✓ max_turns 24t 7088tok | ✗ no_tool_call 9t 2059tok | ✗ finish 12t 2540tok | ✗ finish 19t 9448tok | ✗ max_turns 24t 5853tok |
| py_perf_aggregate | ✗ finish 6t 1145tok | ✗ finish 10t 2341tok | ✗ finish 9t 2127tok | ✗ no_tool_call 5t 6811tok | ✗ max_turns 24t 7211tok | ✗ finish 6t 2972tok |
| py_rename_fetch_user | ✓ finish 14t 2419tok | ✓ finish 14t 2615tok | ✗ finish 21t 7375tok | ✗ finish 19t 3857tok | ✗ finish 8t 3577tok | ✗ max_turns 24t 5831tok |
| py_stacktrace_duration | ✗ max_turns 24t 6705tok | ✗ max_turns 24t 2321tok | ✗ no_tool_call 1t 4096tok | ✗ max_turns 24t 15260tok | ✗ no_tool_call 1t 4096tok | ✗ max_turns 24t 5504tok |
| py_todo_json_format | ✓ finish 17t 2748tok | ✓ finish 20t 3488tok | ✓ max_turns 24t 7064tok | ✗ max_turns 24t 4405tok | ✗ finish 10t 3244tok | ✓ finish 6t 1808tok |
