"""QWSE coding benchmark, version 2 = all coding-v1 tasks (r2) + 16 new executable tasks:
  * 6 multi-file REPOSITORY tasks: the model gets a small project, decides which files to change and
    answers with `FILE: <path>` + full content for each changed file; hidden tests run on the patched repo;
  * 2 STACK-TRACE tasks: failing output + code, fix verified by execution;
  * 8 new single-file implement/bugfix tasks across the 7 languages.
Frozen once validated with --self-test (references pass, untouched repos / buggy code fail).
"""

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("v1", Path(__file__).with_name("coding_tasks.py"))
_v1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_v1)

TASK_SET_VERSION = "coding-v2"
RUBRIC_REVISION = _v1.RUBRIC_REVISION
ONLY_CODE = _v1.ONLY_CODE
MULTI = ("For every file you change, write a line `FILE: <path>` followed by one fenced code block with the "
         "COMPLETE new content of that file. Do not output files you do not change.")


def repo_prompt(intro: str, files: dict[str, str], lang: str) -> str:
    body = "\n\n".join(f"`{p}`\n```{lang}\n{c}```" for p, c in files.items())
    return f"{intro}\n\n{body}\n\n{MULTI}"


# =========================================================================== repository tasks
# R1 python: a renamed field must be propagated across modules
R1_FILES = {
    "shop/models.py": (
        "from dataclasses import dataclass\n\n\n@dataclass\nclass Item:\n    sku: str\n    unit_price_cents: int\n"
        "    qty: int\n"),
    "shop/cart.py": (
        "from shop.models import Item\n\n\nclass Cart:\n    def __init__(self):\n        self.items: list[Item] = []\n\n"
        "    def add(self, sku: str, price: float, qty: int = 1) -> None:\n"
        "        self.items.append(Item(sku=sku, unit_price_cents=price, qty=qty))\n\n"
        "    def total_cents(self) -> int:\n        return sum(i.unit_price_cents * i.qty for i in self.items)\n"),
    "shop/receipt.py": (
        "from shop.cart import Cart\n\n\ndef render(cart: Cart) -> str:\n    lines = []\n"
        "    for i in cart.items:\n        lines.append(f\"{i.sku} x{i.qty} {i.unit_price_cents / 100:.2f}\")\n"
        "    lines.append(f\"TOTAL {cart.total_cents() / 100:.2f}\")\n    return \"\\n\".join(lines)\n"),
    "shop/__init__.py": "",
}
R1_TEST = (
    "from shop.cart import Cart\nfrom shop.receipt import render\n"
    "c = Cart()\nc.add('apple', 0.35, 3)\nc.add('pear', 1.10)\n"
    "assert c.total_cents() == 215, c.total_cents()\n"
    "assert all(isinstance(i.unit_price_cents, int) for i in c.items), [i.unit_price_cents for i in c.items]\n"
    "assert render(c).splitlines() == ['apple x3 0.35', 'pear x1 1.10', 'TOTAL 2.15'], render(c)\n"
    "print('OK')\n")

# R2 javascript: event emitter bug + consumer relying on it
R2_FILES = {
    "src/emitter.js": (
        "class Emitter {\n  constructor() { this.handlers = {}; }\n"
        "  on(evt, fn) { (this.handlers[evt] ||= []).push(fn); return () => this.off(evt, fn); }\n"
        "  off(evt, fn) { delete this.handlers[evt]; }\n"
        "  emit(evt, ...args) { for (const fn of this.handlers[evt] || []) fn(...args); }\n}\n"
        "module.exports = { Emitter };\n"),
    "src/counter.js": (
        "const { Emitter } = require('./emitter');\n\n"
        "function makeCounter() {\n  const bus = new Emitter();\n  const state = { clicks: 0, logs: [] };\n"
        "  bus.on('click', () => { state.clicks += 1; });\n"
        "  const stopLog = bus.on('click', () => state.logs.push('click'));\n"
        "  return { bus, state, stopLog };\n}\nmodule.exports = { makeCounter };\n"),
}
R2_TEST = (
    "const assert = require('node:assert/strict');\nconst { makeCounter } = require('./src/counter');\n"
    "const { Emitter } = require('./src/emitter');\n"
    "const c = makeCounter();\nc.bus.emit('click');\nc.stopLog();\nc.bus.emit('click');\n"
    "assert.equal(c.state.clicks, 2, 'counter must keep counting after the logger unsubscribes');\n"
    "assert.deepEqual(c.state.logs, ['click']);\n"
    "const e = new Emitter(); let n = 0; const f = () => n++;\ne.on('x', f); e.on('x', f); e.off('x', f); e.emit('x');\n"
    "assert.equal(n, 1, 'off removes one registration');\nconsole.log('OK');\n")

# R3 C: growable buffer used by a line joiner
R3_FILES = {
    "buf.h": (
        "#ifndef BUF_H\n#define BUF_H\n#include <stddef.h>\n"
        "typedef struct { char *data; size_t len, cap; } Buf;\n"
        "void buf_init(Buf *b);\nint buf_append(Buf *b, const char *s, size_t n);\nvoid buf_free(Buf *b);\n#endif\n"),
    "buf.c": (
        "#include <stdlib.h>\n#include <string.h>\n#include \"buf.h\"\n\n"
        "void buf_init(Buf *b) { b->data = NULL; b->len = 0; b->cap = 0; }\n\n"
        "int buf_append(Buf *b, const char *s, size_t n) {\n"
        "    if (b->len + n > b->cap) {\n        size_t cap = b->cap ? b->cap * 2 : 16;\n"
        "        char *p = realloc(b->data, cap);\n        if (!p) return -1;\n        b->data = p; b->cap = cap;\n    }\n"
        "    memcpy(b->data + b->len, s, n);\n    b->len += n;\n    b->data[b->len] = '\\0';\n    return 0;\n}\n\n"
        "void buf_free(Buf *b) { free(b->data); buf_init(b); }\n"),
    "join.c": (
        "#include <string.h>\n#include \"buf.h\"\n\n/* Join the strings with sep into b (b must be initialised). */\n"
        "int join(Buf *b, const char **parts, size_t n, const char *sep) {\n"
        "    for (size_t i = 0; i < n; i++) {\n        if (i && buf_append(b, sep, strlen(sep))) return -1;\n"
        "        if (buf_append(b, parts[i], strlen(parts[i]))) return -1;\n    }\n    return 0;\n}\n"),
}
R3_TEST = (
    "#include <assert.h>\n#include <stdio.h>\n#include <string.h>\n#include \"buf.h\"\n"
    "int join(Buf *b, const char **parts, size_t n, const char *sep);\n"
    "int main(void) {\n  Buf b; buf_init(&b);\n"
    "  const char *p[] = {\"alpha\", \"a-much-longer-second-part-that-overflows-the-doubled-capacity\", \"c\"};\n"
    "  assert(join(&b, p, 3, \", \") == 0);\n"
    "  assert(strcmp(b.data, \"alpha, a-much-longer-second-part-that-overflows-the-doubled-capacity, c\") == 0);\n"
    "  assert(b.len == strlen(b.data));\n  buf_free(&b);\n  puts(\"OK\");\n  return 0;\n}\n")

# R4 rust: tokenizer + evaluator modules
R4_FILES = {
    "lexer.rs": (
        "#[derive(Debug, Clone, PartialEq)]\npub enum Tok { Num(i64), Plus, Minus, Star, LParen, RParen }\n\n"
        "pub fn lex(s: &str) -> Vec<Tok> {\n    let b = s.as_bytes();\n    let mut out = Vec::new();\n    let mut i = 0;\n"
        "    while i < b.len() {\n        let c = b[i] as char;\n        if c.is_ascii_digit() {\n            let st = i;\n"
        "            while i + 1 < b.len() && (b[i + 1] as char).is_ascii_digit() { i += 1; }\n"
        "            out.push(Tok::Num(s[st..i].parse().unwrap_or(0)));\n        } else {\n            match c {\n"
        "                '+' => out.push(Tok::Plus), '-' => out.push(Tok::Minus), '*' => out.push(Tok::Star),\n"
        "                '(' => out.push(Tok::LParen), ')' => out.push(Tok::RParen), _ => {}\n            }\n        }\n"
        "        i += 1;\n    }\n    out\n}\n"),
    "eval.rs": (
        "use crate::lexer::Tok;\n\n// expr := term (('+'|'-') term)* ; term := atom ('*' atom)* ; atom := Num | '(' expr ')'\n"
        "pub fn eval(t: &[Tok]) -> i64 { let mut p = 0; expr(t, &mut p) }\n\n"
        "fn expr(t: &[Tok], p: &mut usize) -> i64 {\n    let mut v = term(t, p);\n"
        "    while *p < t.len() {\n        match t[*p] { Tok::Plus => { *p += 1; v += term(t, p); }\n"
        "            Tok::Minus => { *p += 1; v -= term(t, p); }\n            _ => break }\n    }\n    v\n}\n\n"
        "fn term(t: &[Tok], p: &mut usize) -> i64 {\n    let mut v = atom(t, p);\n"
        "    while *p < t.len() && t[*p] == Tok::Star { *p += 1; v *= atom(t, p); }\n    v\n}\n\n"
        "fn atom(t: &[Tok], p: &mut usize) -> i64 {\n    match t[*p].clone() {\n        Tok::Num(n) => { *p += 1; n }\n"
        "        Tok::LParen => { *p += 1; let v = expr(t, p); *p += 1; v }\n        _ => panic!(\"unexpected token\"),\n    }\n}\n"),
}
R4_TEST = (
    "mod lexer;\nmod eval;\nfn calc(s: &str) -> i64 { eval::eval(&lexer::lex(s)) }\n"
    "fn main() {\n    assert_eq!(calc(\"2+3*4\"), 14);\n    assert_eq!(calc(\"(2+3)*4\"), 20);\n"
    "    assert_eq!(calc(\"10 - 2 - 3\"), 5);\n    assert_eq!(calc(\"123*2\"), 246);\n    assert_eq!(calc(\"7\"), 7);\n"
    "    println!(\"OK\");\n}\n")

# R5 python feature: add JSON output across two modules
R5_FILES = {
    "tool/formatting.py": (
        "def format_table(rows: list[dict]) -> str:\n    if not rows:\n        return ''\n"
        "    cols = list(rows[0])\n    lines = ['\\t'.join(cols)]\n"
        "    lines += ['\\t'.join(str(r[c]) for c in cols) for r in rows]\n    return '\\n'.join(lines)\n"),
    "tool/cli.py": (
        "import argparse\nimport sys\n\nfrom tool.formatting import format_table\n\n"
        "USERS = [{'name': 'ada', 'age': 36}, {'name': 'linus', 'age': 29}]\n\n\n"
        "def main(argv=None, out=sys.stdout) -> int:\n    p = argparse.ArgumentParser(prog='tool')\n"
        "    sub = p.add_subparsers(dest='cmd', required=True)\n    sub.add_parser('users')\n"
        "    args = p.parse_args(argv)\n    if args.cmd == 'users':\n        out.write(format_table(USERS) + '\\n')\n"
        "    return 0\n"),
    "tool/__init__.py": "",
}
R5_TEST = (
    "import io, json\nfrom tool.cli import main\n"
    "o = io.StringIO(); assert main(['users'], out=o) == 0\nassert o.getvalue() == 'name\\tage\\nada\\t36\\nlinus\\t29\\n', o.getvalue()\n"
    "o = io.StringIO(); assert main(['users', '--format', 'json'], out=o) == 0\n"
    "assert json.loads(o.getvalue()) == [{'name': 'ada', 'age': 36}, {'name': 'linus', 'age': 29}], o.getvalue()\n"
    "o = io.StringIO(); assert main(['users', '--format', 'table'], out=o) == 0\nassert o.getvalue().startswith('name\\tage')\n"
    "print('OK')\n")

# R6 bash: library sourced by a script, quoting bug in the library
R6_FILES = {
    "lib/fs.sh": (
        "# count_files DIR PATTERN -> prints the number of regular files under DIR matching the glob PATTERN\n"
        "count_files() {\n    find $1 -type f -name $2 | wc -l\n}\n"),
    "bin/report.sh": (
        "#!/usr/bin/env bash\nset -eu\nhere=$(cd \"$(dirname \"$0\")\" && pwd)\nsource \"$here/../lib/fs.sh\"\n"
        "dir=$1\necho \"logs: $(count_files \"$dir\" '*.log')\"\necho \"txt: $(count_files \"$dir\" '*.txt')\"\n"),
}
R6_TEST = (
    "set -eu\nd=$(mktemp -d)/'my data'; mkdir -p \"$d/sub\"\ntouch \"$d/a.log\" \"$d/sub/b.log\" \"$d/c.txt\" \"$d/x.log.txt\"\n"
    "cd \"$d\"; touch zzz.log; cd - >/dev/null\n"
    "out=$(bash bin/report.sh \"$d\")\nwant=$(printf 'logs: 3\\ntxt: 2')\n"
    "[ \"$(echo \"$out\" | tr -s ' ')\" = \"$want\" ] || { echo \"got: $out\"; exit 1; }\necho OK\n")

REPO_TASKS = [
    {"id": "repo_py_cents", "lang": "python", "kind": "exec", "category": "repository", "multi_file": True,
     "prompt": repo_prompt("This small Python package stores prices in integer cents, but `Cart.add` receives prices in "
                           "euros as floats. The receipt prints wrong totals. Fix the package so that prices are stored as "
                           "integer cents correctly rounded (0.35 euro -> 35 cents) and the receipt shows euros with 2 "
                           "decimals. Do not change the public signatures.", R1_FILES, "python"),
     "files": {**R1_FILES, "test_shop.py": R1_TEST}, "editable": list(R1_FILES), "cmd": "python3 test_shop.py",
     "reference": {"shop/cart.py": R1_FILES["shop/cart.py"].replace("unit_price_cents=price,", "unit_price_cents=round(price * 100),")}},
    {"id": "repo_js_emitter", "lang": "javascript", "kind": "exec", "category": "repository", "multi_file": True,
     "prompt": repo_prompt("In this Node.js project, after the logger unsubscribes (`stopLog()`), the click counter stops "
                           "counting too. Find the root cause and fix it.", R2_FILES, "javascript"),
     "files": {**R2_FILES, "test.js": R2_TEST}, "editable": list(R2_FILES), "cmd": "node test.js",
     "reference": {"src/emitter.js": R2_FILES["src/emitter.js"].replace(
         "  off(evt, fn) { delete this.handlers[evt]; }",
         "  off(evt, fn) { const h = this.handlers[evt] || []; const i = h.indexOf(fn); if (i >= 0) h.splice(i, 1); }")}},
    {"id": "repo_c_buffer", "lang": "c", "kind": "exec", "category": "repository", "multi_file": True,
     "prompt": repo_prompt("`join()` sometimes corrupts memory and crashes when a long string is appended. Find and fix "
                           "the bug(s) in this small C library.", R3_FILES, "c"),
     "files": {**R3_FILES, "test.c": R3_TEST}, "editable": list(R3_FILES),
     "cmd": "gcc -std=c11 -g -fsanitize=address,undefined -fno-sanitize-recover=all buf.c join.c test.c -o t && ./t",
     "reference": {"buf.c": R3_FILES["buf.c"].replace(
         "    if (b->len + n > b->cap) {\n        size_t cap = b->cap ? b->cap * 2 : 16;\n",
         "    if (b->len + n + 1 > b->cap) {\n        size_t cap = b->cap ? b->cap * 2 : 16;\n"
         "        while (cap < b->len + n + 1) cap *= 2;\n")}},
    {"id": "repo_rs_calc", "lang": "rust", "kind": "exec", "category": "repository", "multi_file": True,
     "prompt": repo_prompt("This Rust calculator (modules `lexer` and `eval`, used from `main.rs` as `mod lexer; mod eval;`) "
                           "gives wrong results for multi-digit numbers: `123*2` is not 246. Fix it.", R4_FILES, "rust"),
     "files": {**R4_FILES, "main.rs": R4_TEST}, "editable": list(R4_FILES), "cmd": "rustc --edition 2021 main.rs -o t 2>&1 && ./t",
     "reference": {"lexer.rs": R4_FILES["lexer.rs"].replace("s[st..i].parse()", "s[st..=i].parse()")}},
    {"id": "repo_py_feature_json", "lang": "python", "kind": "exec", "category": "repository", "multi_file": True,
     "prompt": repo_prompt("Add an option `--format {table,json}` (default `table`) to the `users` command of this CLI. "
                           "`json` must print the list of users as a JSON array of objects. Keep the table output exactly "
                           "as it is now.", R5_FILES, "python"),
     "files": {**R5_FILES, "test_cli.py": R5_TEST}, "editable": list(R5_FILES), "cmd": "python3 test_cli.py",
     "reference": {"tool/cli.py": R5_FILES["tool/cli.py"].replace(
         "    sub.add_parser('users')\n",
         "    u = sub.add_parser('users')\n    u.add_argument('--format', choices=['table', 'json'], default='table')\n").replace(
         "        out.write(format_table(USERS) + '\\n')\n",
         "        if args.format == 'json':\n            import json\n            out.write(json.dumps(USERS) + '\\n')\n"
         "        else:\n            out.write(format_table(USERS) + '\\n')\n")}},
    {"id": "repo_sh_quoting", "lang": "bash", "kind": "exec", "category": "repository", "multi_file": True,
     "prompt": repo_prompt("`bin/report.sh DIR` prints wrong counts or errors when DIR contains spaces, and when the "
                           "current directory contains files matching the pattern. Fix it.", R6_FILES, "bash"),
     "files": {**R6_FILES, "test.sh": R6_TEST}, "editable": list(R6_FILES), "cmd": "bash test.sh",
     "reference": {"lib/fs.sh": R6_FILES["lib/fs.sh"].replace("find $1 -type f -name $2", "find \"$1\" -type f -name \"$2\"")}},
]

# =========================================================================== stack-trace tasks
T1_CODE = (
    "import json\n\n\ndef load_users(text: str) -> dict[str, int]:\n    \"\"\"Map user name -> age from a JSON list.\"\"\"\n"
    "    out = {}\n    for u in json.loads(text):\n        out[u['name']] = u['age']\n    return out\n")
T2_CODE = (
    "import java.util.*;\n\npublic class Solution {\n    // Returns the words grouped by their first letter (lowercase), each group in input order.\n"
    "    public static Map<Character, List<String>> group(List<String> words) {\n"
    "        Map<Character, List<String>> m = new TreeMap<>();\n        for (String w : words) {\n"
    "            char k = Character.toLowerCase(w.charAt(0));\n            m.get(k).add(w);\n        }\n        return m;\n    }\n}\n")
TRACE_TASKS = [
    {"id": "trace_py_keyerror", "lang": "python", "kind": "exec", "category": "logs",
     "prompt": ("Production calls `load_users` with data where some users have no `age` (they must get age -1) and "
                "where `age` may be a string such as \"41\". It crashes:\n\n```text\nTraceback (most recent call last):\n"
                "  File \"/srv/sync.py\", line 88, in run\n    users = load_users(payload)\n"
                "  File \"/srv/users.py\", line 8, in load_users\n    out[u['name']] = u['age']\nKeyError: 'age'\n```\n\n"
                f"```python\n{T1_CODE}```\nFix `load_users` (ages must be int). {ONLY_CODE}"),
     "solution_file": "users.py",
     "files": {"test_users.py": ("from users import load_users\n"
                                 "assert load_users('[{\"name\": \"a\", \"age\": 3}, {\"name\": \"b\"}, {\"name\": \"c\", \"age\": \"41\"}]') == {'a': 3, 'b': -1, 'c': 41}\n"
                                 "assert load_users('[]') == {}\nprint('OK')\n")},
     "cmd": "python3 test_users.py",
     "reference": T1_CODE.replace("out[u['name']] = u['age']", "out[u['name']] = int(u.get('age', -1))")},
    {"id": "trace_java_npe", "lang": "java", "kind": "exec", "category": "logs",
     "prompt": ("This method crashes on every call:\n\n```text\nException in thread \"main\" java.lang.NullPointerException: "
                "Cannot invoke \"java.util.List.add(Object)\" because the return value of \"java.util.Map.get(Object)\" is null\n"
                "\tat Solution.group(Solution.java:9)\n\tat Main.main(Main.java:4)\n```\n\n"
                f"```java\n{T2_CODE}```\nFix it. Empty strings must be skipped. {ONLY_CODE}"),
     "solution_file": "Solution.java",
     "files": {"Main.java": ("import java.util.*;\npublic class Main {\n  public static void main(String[] a) {\n"
                             "    Map<Character, List<String>> m = Solution.group(List.of(\"apple\", \"Bob\", \"avocado\", \"\", \"banana\"));\n"
                             "    if (!m.toString().equals(\"{a=[apple, avocado], b=[Bob, banana]}\")) throw new AssertionError(m.toString());\n"
                             "    System.out.println(\"OK\");\n  }\n}\n")},
     "cmd": "javac -d . Solution.java Main.java && java -cp . Main",
     "reference": T2_CODE.replace("        for (String w : words) {\n", "        for (String w : words) {\n            if (w.isEmpty()) continue;\n").replace(
         "m.get(k).add(w);", "m.computeIfAbsent(k, x -> new ArrayList<>()).add(w);")},
]

# =========================================================================== new single-file tasks
SINGLE_TASKS = [
    {"id": "py_impl_parse_duration", "lang": "python", "kind": "exec", "category": "implement",
     "prompt": ("Write `parse_duration(s: str) -> int` returning seconds for strings like \"1h30m\", \"45s\", \"2d\", "
                "\"1h0m5s\": units d, h, m, s, each at most once, in that order, at least one unit; raise ValueError on "
                f"anything else (\"\", \"5\", \"1m1h\", \"1x\", \"h\"). {ONLY_CODE}"),
     "solution_file": "solution.py",
     "files": {"t.py": ("from solution import parse_duration as p\nassert p('1h30m') == 5400 and p('45s') == 45 and p('2d') == 172800 and p('1h0m5s') == 3605\n"
                        "for bad in ['', '5', '1m1h', '1x', 'h', '1h1h']:\n    try:\n        p(bad)\n    except ValueError:\n        continue\n"
                        "    raise AssertionError(bad)\nprint('OK')\n")},
     "cmd": "python3 t.py",
     "reference": ("import re\ndef parse_duration(s):\n    m = re.fullmatch(r'(?:(\\d+)d)?(?:(\\d+)h)?(?:(\\d+)m)?(?:(\\d+)s)?', s)\n"
                   "    if not s or not m or not any(m.groups()):\n        raise ValueError(s)\n"
                   "    d, h, mi, se = (int(x) if x else 0 for x in m.groups())\n    return ((d * 24 + h) * 60 + mi) * 60 + se\n")},
    {"id": "py_fix_semver", "lang": "python", "kind": "exec", "category": "bugfix",
     "prompt": ("`semver_cmp(a, b)` must return -1, 0 or 1 comparing versions like \"1.10.0\" and \"1.9.3\" (numeric "
                "comparison of major.minor.patch). It returns wrong results. Fix it.\n\n```python\n"
                "def semver_cmp(a, b):\n    return (a > b) - (a < b)\n```\n" + ONLY_CODE),
     "solution_file": "solution.py",
     "files": {"t.py": ("from solution import semver_cmp as c\nassert c('1.10.0', '1.9.3') == 1 and c('1.2.3', '1.2.3') == 0 and c('0.9.9', '1.0.0') == -1\n"
                        "assert c('2.0.10', '2.0.9') == 1\nprint('OK')\n")},
     "cmd": "python3 t.py",
     "reference": "def semver_cmp(a, b):\n    x, y = [tuple(map(int, v.split('.'))) for v in (a, b)]\n    return (x > y) - (x < y)\n"},
    {"id": "c_impl_str_replace", "lang": "c", "kind": "exec", "category": "implement",
     "prompt": ("Write `char *str_replace(const char *s, const char *from, const char *to);` returning a newly malloc'ed "
                "string where every non-overlapping occurrence of `from` (non-empty) in `s` is replaced by `to`, scanning "
                f"left to right. Return NULL if `from` is empty. Include headers, no main. {ONLY_CODE}"),
     "solution_file": "solution.c",
     "files": {"test.c": ("#include <assert.h>\n#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n"
                          "char *str_replace(const char *s, const char *from, const char *to);\n"
                          "static void ck(const char *s, const char *f, const char *t, const char *w) { char *r = str_replace(s, f, t);\n"
                          "  if (strcmp(r, w)) { printf(\"got %s want %s\\n\", r, w); exit(1); } free(r); }\n"
                          "int main(void) { ck(\"a-b-c\", \"-\", \"--\", \"a--b--c\"); ck(\"aaa\", \"aa\", \"b\", \"ba\");\n"
                          "  ck(\"hello\", \"x\", \"y\", \"hello\"); ck(\"\", \"a\", \"b\", \"\"); ck(\"abcabc\", \"abc\", \"\", \"\");\n"
                          "  assert(str_replace(\"x\", \"\", \"y\") == NULL); puts(\"OK\"); return 0; }\n")},
     "cmd": "gcc -std=c11 -g -fsanitize=address,undefined -fno-sanitize-recover=all solution.c test.c -o t && ./t",
     "reference": ("#include <stdlib.h>\n#include <string.h>\nchar *str_replace(const char *s, const char *from, const char *to) {\n"
                   "  size_t fl = strlen(from), tl = strlen(to), n = 0;\n  if (!fl) return NULL;\n"
                   "  for (const char *p = s; (p = strstr(p, from)); p += fl) n++;\n"
                   "  char *r = malloc(strlen(s) + n * tl - n * fl + 1), *o = r;\n  if (!r) return NULL;\n"
                   "  for (const char *p = s, *q; ; p = q + fl) { q = strstr(p, from);\n"
                   "    if (!q) { strcpy(o, p); break; }\n    memcpy(o, p, q - p); o += q - p; memcpy(o, to, tl); o += tl; }\n  return r;\n}\n")},
    {"id": "cpp_impl_ring_buffer", "lang": "cpp", "kind": "exec", "category": "implement",
     "prompt": ("Write a C++17 class template `RingBuffer<T>` with constructor `explicit RingBuffer(size_t capacity)` "
                "and methods `bool push(const T&)` (false when full), `std::optional<T> pop()` (oldest element, nullopt "
                "when empty), `size_t size() const`, `bool full() const`. Header-only code, includes needed, no main. "
                + ONLY_CODE),
     "solution_file": "ring.hpp",
     "files": {"test.cpp": ("#include <cassert>\n#include <iostream>\n#include <string>\n#include \"ring.hpp\"\n"
                            "int main() { RingBuffer<std::string> r(2); assert(r.push(\"a\") && r.push(\"b\") && !r.push(\"c\") && r.full());\n"
                            "  assert(*r.pop() == \"a\"); assert(r.push(\"c\")); assert(*r.pop() == \"b\" && *r.pop() == \"c\");\n"
                            "  assert(!r.pop() && r.size() == 0); for (int i = 0; i < 10; i++) { assert(r.push(std::to_string(i))); assert(*r.pop() == std::to_string(i)); }\n"
                            "  std::cout << \"OK\\n\"; }\n")},
     "cmd": "g++ -std=c++17 -g -fsanitize=address,undefined -D_GLIBCXX_DEBUG test.cpp -o t && ./t",
     "reference": ("#pragma once\n#include <cstddef>\n#include <optional>\n#include <vector>\n"
                   "template <class T> class RingBuffer {\n  std::vector<std::optional<T>> d; size_t h = 0, n = 0;\n public:\n"
                   "  explicit RingBuffer(size_t c) : d(c) {}\n"
                   "  bool push(const T& v) { if (n == d.size()) return false; d[(h + n++) % d.size()] = v; return true; }\n"
                   "  std::optional<T> pop() { if (!n) return std::nullopt; auto v = std::move(d[h]); d[h].reset(); h = (h + 1) % d.size(); n--; return v; }\n"
                   "  size_t size() const { return n; }\n  bool full() const { return n == d.size(); }\n};\n")},
    {"id": "rs_impl_balanced", "lang": "rust", "kind": "exec", "category": "implement",
     "prompt": ("Write `pub fn balanced(s: &str) -> bool`: true when the brackets ()[]{} in s are balanced and correctly "
                f"nested; all other characters are ignored. Standard library only, no main. {ONLY_CODE}"),
     "solution_file": "solution.rs",
     "files": {"main.rs": ("mod solution;\nuse solution::balanced as b;\nfn main() {\n"
                           "    assert!(b(\"\") && b(\"([]{})\") && b(\"a(b[c]{d}e)f\"));\n    assert!(!b(\"(]\") && !b(\"(\") && !b(\")(\") && !b(\"([)]\"));\n"
                           "    println!(\"OK\");\n}\n")},
     "cmd": "rustc --edition 2021 main.rs -o t 2>&1 && ./t",
     "reference": ("pub fn balanced(s: &str) -> bool {\n    let mut st = Vec::new();\n    for c in s.chars() {\n        match c {\n"
                   "            '(' | '[' | '{' => st.push(c),\n            ')' => if st.pop() != Some('(') { return false; },\n"
                   "            ']' => if st.pop() != Some('[') { return false; },\n            '}' => if st.pop() != Some('{') { return false; },\n"
                   "            _ => {}\n        }\n    }\n    st.is_empty()\n}\n")},
    {"id": "java_impl_permutations", "lang": "java", "kind": "exec", "category": "implement",
     "prompt": ("Write a Java class `Solution` with `public static List<List<Integer>> permutations(int[] a)` returning all "
                "DISTINCT permutations of a (which may contain duplicates) in lexicographic order. Include imports, no "
                "main. " + ONLY_CODE),
     "solution_file": "Solution.java",
     "files": {"Main.java": ("import java.util.*;\npublic class Main { public static void main(String[] x) {\n"
                             "  String s = Solution.permutations(new int[]{2, 1, 1}).toString();\n"
                             "  if (!s.equals(\"[[1, 1, 2], [1, 2, 1], [2, 1, 1]]\")) throw new AssertionError(s);\n"
                             "  if (Solution.permutations(new int[]{3, 1, 2}).size() != 6) throw new AssertionError(\"size\");\n"
                             "  if (!Solution.permutations(new int[]{}).toString().equals(\"[[]]\")) throw new AssertionError(\"empty\");\n"
                             "  System.out.println(\"OK\"); } }\n")},
     "cmd": "javac -d . Solution.java Main.java && java -cp . Main",
     "reference": ("import java.util.*;\npublic class Solution {\n  public static List<List<Integer>> permutations(int[] a) {\n"
                   "    int[] b = a.clone(); Arrays.sort(b); List<List<Integer>> out = new ArrayList<>();\n"
                   "    rec(b, new boolean[b.length], new ArrayList<>(), out); return out; }\n"
                   "  static void rec(int[] b, boolean[] u, List<Integer> cur, List<List<Integer>> out) {\n"
                   "    if (cur.size() == b.length) { out.add(new ArrayList<>(cur)); return; }\n"
                   "    for (int i = 0; i < b.length; i++) { if (u[i] || (i > 0 && b[i] == b[i - 1] && !u[i - 1])) continue;\n"
                   "      u[i] = true; cur.add(b[i]); rec(b, u, cur, out); cur.remove(cur.size() - 1); u[i] = false; } }\n}\n")},
    {"id": "ts_impl_deep_merge", "lang": "typescript", "kind": "exec", "category": "implement",
     "prompt": ("Write and export `deepMerge(a: Record<string, unknown>, b: Record<string, unknown>): Record<string, unknown>` "
                "returning a NEW object (inputs untouched): plain objects are merged recursively, every other value "
                "(arrays included) from b replaces the one in a. Plain TypeScript only. " + ONLY_CODE),
     "solution_file": "solution.ts",
     "files": {"test.ts": ("import { deepMerge } from './solution.ts';\nimport assert from 'node:assert/strict';\n"
                           "const a = { x: 1, o: { p: 1, q: { r: 1 } }, arr: [1, 2] }; const b = { o: { q: { s: 2 } }, arr: [3], y: null };\n"
                           "const m = deepMerge(a, b);\nassert.deepEqual(m, { x: 1, o: { p: 1, q: { r: 1, s: 2 } }, arr: [3], y: null });\n"
                           "assert.deepEqual(a, { x: 1, o: { p: 1, q: { r: 1 } }, arr: [1, 2] });\nassert.notEqual(m.o, a.o);\nconsole.log('OK');\n")},
     "cmd": "node --no-warnings test.ts",
     "reference": ("const isObj = (v: unknown): v is Record<string, unknown> => typeof v === 'object' && v !== null && !Array.isArray(v);\n"
                   "export function deepMerge(a: Record<string, unknown>, b: Record<string, unknown>): Record<string, unknown> {\n"
                   "  const out: Record<string, unknown> = {};\n"
                   "  for (const [k, v] of Object.entries(a)) out[k] = isObj(v) ? deepMerge(v, {}) : v;\n"
                   "  for (const [k, v] of Object.entries(b)) out[k] = isObj(v) && isObj(out[k]) ? deepMerge(out[k] as Record<string, unknown>, v) : (isObj(v) ? deepMerge({}, v) : v);\n"
                   "  return out;\n}\n")},
    {"id": "bash_impl_rotate", "lang": "bash", "kind": "exec", "category": "implement",
     "prompt": ("Write a Bash script taking DIR and N: in DIR (not recursive) keep the N most recently modified `*.log` "
                "files and delete the other `*.log` files. Other files are untouched; names may contain spaces; N=0 "
                f"deletes all logs. {ONLY_CODE}"),
     "solution_file": "solution.sh",
     "files": {"test.sh": ("set -eu\nd=$(mktemp -d)/'l d'; mkdir -p \"$d\"\nfor i in 1 2 3 4; do touch -d \"$i hours ago\" \"$d/app $i.log\"; done\n"
                           "touch \"$d/keep.txt\"\nbash solution.sh \"$d\" 2\n"
                           "[ -e \"$d/app 1.log\" ] && [ -e \"$d/app 2.log\" ] && [ ! -e \"$d/app 3.log\" ] && [ ! -e \"$d/app 4.log\" ] && [ -e \"$d/keep.txt\" ] || { ls -la \"$d\"; exit 1; }\n"
                           "bash solution.sh \"$d\" 0\n[ -z \"$(ls \"$d\" | grep '\\.log$' || true)\" ] || exit 1\necho OK\n")},
     "cmd": "bash test.sh",
     "reference": ("#!/usr/bin/env bash\nset -euo pipefail\ndir=$1; n=$2\n"
                   "find \"$dir\" -maxdepth 1 -type f -name '*.log' -printf '%T@\\t%p\\0' | sort -z -rn | tail -z -n +$((n + 1)) |\n"
                   "  cut -z -f2- | xargs -0 -r rm -f --\n")},
]

TASKS = _v1.TASKS + REPO_TASKS + TRACE_TASKS + SINGLE_TASKS
