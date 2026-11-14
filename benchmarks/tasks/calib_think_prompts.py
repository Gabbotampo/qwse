"""calib-think-v1: DEV prompts for generating the original model's thinking traces used for ANALYSIS and
SELECTION (reasoning directions, reasoning imatrix). Disjoint from coding-v1/v2 and from HumanEval held-out.
No tests: these traces are never scored for correctness. Frozen once used (see claude.md).
"""

TASK_SET_VERSION = "calib-think-v1"

PROMPTS = [
    ("c_ring_buffer", "Write a C ring buffer for bytes with init, push (fails when full), pop (fails when empty) and "
     "count functions. Explain briefly the invariant you keep, then give the code."),
    ("cpp_lru", "Implement an LRU cache in C++17 as a class template LRU<K, V> with get(key) returning std::optional<V> "
     "and put(key, value), both O(1). Capacity is given in the constructor."),
    ("rs_tokenizer", "In Rust, write a function `fn tokenize(s: &str) -> Result<Vec<Token>, String>` for arithmetic "
     "expressions with integers, + - * / and parentheses. Define the Token enum. Report the position of invalid characters."),
    ("java_concurrency", "This Java counter is shared by 8 threads and the final value is often lower than expected:\n"
     "```java\nclass Counter { private int n; void inc() { n++; } int get() { return n; } }\n```\n"
     "Explain why, give two different fixes and say which one you would choose for a hot path."),
    ("py_stacktrace", "My script crashes with this trace. What is the bug and how do I fix it?\n```\n"
     "Traceback (most recent call last):\n  File \"report.py\", line 41, in <module>\n    main()\n"
     "  File \"report.py\", line 37, in main\n    totals = summarize(rows)\n  File \"report.py\", line 22, in summarize\n"
     "    out[r['region']] += float(r['amount'])\nKeyError: 'north'\n```\n"
     "The function starts with `out = {}` and loops over CSV rows read with csv.DictReader."),
    ("ts_debounce", "Write a type-safe `debounce` in TypeScript that preserves the parameter types of the wrapped "
     "function, supports a `cancel()` method and returns a function with the same parameters."),
    ("bash_logrotate", "Write a Bash script that keeps only the 5 most recent *.log files in a directory given as "
     "argument, handles file names with spaces, and does nothing if there are 5 or fewer files."),
    ("js_promise_pool", "In JavaScript, implement `runPool(tasks, limit)` where tasks is an array of functions returning "
     "promises; at most `limit` run at the same time; resolve with results in input order; reject on the first error."),
    ("it_sql_index", "Ho una tabella `ordini(id, cliente_id, data, totale)` con 20 milioni di righe. La query "
     "`SELECT * FROM ordini WHERE cliente_id = ? ORDER BY data DESC LIMIT 20` è lenta. Spiega perché e quale indice "
     "creeresti, con il ragionamento."),
    ("it_refactor", "Ho una funzione Python di 200 righe che legge un file di configurazione, valida i campi, si collega "
     "a un database e invia email. Come la divideresti in moduli testabili? Proponi la struttura dei file e le "
     "firme delle funzioni principali."),
    ("repo_plan", "A Flask app has app.py (routes), models.py (SQLAlchemy models), and services/billing.py. We need "
     "to add an `invoices` feature: a model, a service that creates an invoice from an order, and a GET "
     "/invoices/<id> route. List the files you would change, in which order, and write the new code."),
    ("c_segfault", "This C code sometimes segfaults. Find all the problems:\n```c\nchar *join(char **parts, int n) {\n"
     "    int len = 0;\n    for (int i = 0; i <= n; i++) len += strlen(parts[i]);\n    char *out = malloc(len);\n"
     "    out[0] = 0;\n    for (int i = 0; i < n; i++) strcat(out, parts[i]);\n    return out;\n}\n```"),
    ("rs_lifetimes", "Why does this Rust code not compile, and what is the idiomatic fix?\n```rust\n"
     "fn first_word(s: String) -> &str {\n    s.split(' ').next().unwrap()\n}\n```"),
    ("py_complexity", "Given a list of n integers, find the length of the longest strictly increasing subsequence. "
     "Give an O(n log n) Python solution and explain why it is correct."),
    ("cpp_ub", "Is there undefined behaviour in this C++ snippet? Explain each issue.\n```cpp\n"
     "std::vector<int> v = {1, 2, 3};\nfor (auto it = v.begin(); it != v.end(); ++it) {\n"
     "    if (*it == 2) v.push_back(4);\n}\nint x = INT_MAX; x += 1;\n```"),
    ("tests_flaky", "A pytest test passes locally and fails randomly in CI with `AssertionError: assert "
     "[3, 1, 2] == [1, 2, 3]`. The code under test collects results from a ThreadPoolExecutor. What is "
     "happening and how do you fix the code or the test?"),
]
