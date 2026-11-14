"""QWSE coding benchmark, version 1 (frozen: never edit a task in place, add a v2 task instead).

Two kinds of tasks:
  * kind="exec":   the model must answer with one code block; the harness extracts it, writes it to
                   `solution_file`, adds the hidden test files and runs `cmd` inside a bubblewrap sandbox
                   (no network, read-only system). Pass = exit code 0 within the timeout.
  * kind="rubric": free-text answers (debugging, logs, repositories, docs, test output). Score =
                   fraction of rubric groups matched; a group is a list of regexes, any one of which
                   must appear in the answer (case-insensitive).

Every exec task carries a `reference` solution so `bench_quality.py --self-test` can prove the hidden
tests are correct before any model is scored.
"""

TASK_SET_VERSION = "coding-v1"
RUBRIC_REVISION = 2  # r1 -> r2: two regex false negatives fixed after the first baseline run, see claude.md

ONLY_CODE = "Answer with exactly one fenced code block containing the complete code, nothing else."

TASKS = [
    # ------------------------------------------------------------------ Python
    {
        "id": "py_impl_merge_intervals", "lang": "python", "kind": "exec", "category": "implement",
        "prompt": (
            "Write a Python function `merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]`.\n"
            "Each interval is a closed range (start, end) with start <= end. The input may be unsorted.\n"
            "Merge intervals that overlap or touch (e.g. (1, 3) and (3, 5) become (1, 5)) and return the\n"
            "merged intervals as tuples sorted by start. The input list must not be modified.\n"
            "Do not include example usage or tests. " + ONLY_CODE),
        "solution_file": "solution.py",
        "files": {"test_solution.py": (
            "from solution import merge_intervals\n"
            "src = [(8, 10), (1, 3), (2, 6), (15, 18), (18, 20)]\n"
            "copy = list(src)\n"
            "assert merge_intervals(src) == [(1, 6), (8, 10), (15, 20)], merge_intervals(src)\n"
            "assert src == copy, 'input modified'\n"
            "assert merge_intervals([]) == []\n"
            "assert merge_intervals([(5, 5)]) == [(5, 5)]\n"
            "assert merge_intervals([(1, 4), (2, 3)]) == [(1, 4)]\n"
            "assert merge_intervals([(1, 3), (3, 5)]) == [(1, 5)]\n"
            "assert merge_intervals([(-5, -1), (0, 2)]) == [(-5, -1), (0, 2)]\n"
            "assert all(isinstance(t, tuple) for t in merge_intervals([(2, 3), (1, 2)]))\n"
            "print('OK')\n")},
        "cmd": "python3 test_solution.py",
        "reference": (
            "def merge_intervals(intervals):\n"
            "    out = []\n"
            "    for s, e in sorted(intervals):\n"
            "        if out and s <= out[-1][1]:\n"
            "            out[-1] = (out[-1][0], max(out[-1][1], e))\n"
            "        else:\n"
            "            out.append((s, e))\n"
            "    return out\n"),
    },
    {
        "id": "py_fix_chunk", "lang": "python", "kind": "exec", "category": "bugfix",
        "prompt": (
            "This function should split a list into consecutive chunks of length `size` (the last chunk may be\n"
            "shorter). Users report that calling it twice returns wrong results and that items go missing.\n"
            "Find and fix all the bugs. Keep the name `chunk` and the first two parameters.\n\n"
            "```python\n"
            "def chunk(items, size, acc=[]):\n"
            "    for i in range(0, len(items) - size, size):\n"
            "        acc.append(items[i:i + size])\n"
            "    return acc\n"
            "```\n" + ONLY_CODE),
        "solution_file": "solution.py",
        "files": {"test_solution.py": (
            "from solution import chunk\n"
            "assert chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]], chunk([1, 2, 3, 4, 5], 2)\n"
            "assert chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]], 'second call differs'\n"
            "assert chunk([], 3) == []\n"
            "assert chunk([1, 2, 3], 3) == [[1, 2, 3]]\n"
            "assert chunk([1, 2, 3], 5) == [[1, 2, 3]]\n"
            "print('OK')\n")},
        "cmd": "python3 test_solution.py",
        "reference": (
            "def chunk(items, size, acc=None):\n"
            "    acc = [] if acc is None else acc\n"
            "    for i in range(0, len(items), size):\n"
            "        acc.append(items[i:i + size])\n"
            "    return acc\n"),
    },
    # ------------------------------------------------------------------ C
    {
        "id": "c_impl_parse_long", "lang": "c", "kind": "exec", "category": "implement",
        "prompt": (
            "Write a C function `int parse_long(const char *s, long *out);`.\n"
            "It parses a decimal integer: an optional leading '+' or '-' followed by one or more digits, and\n"
            "nothing else (no spaces, the whole string must be consumed). On success it stores the value in\n"
            "*out and returns 0. On any error (NULL, empty, invalid character, value outside the range of\n"
            "long) it returns -1 and leaves *out unchanged. Do not use strtol, strtoll, atol or sscanf.\n"
            "Include the headers you need and do not write a main function. " + ONLY_CODE),
        "solution_file": "solution.c",
        "files": {"test.c": (
            "#include <assert.h>\n#include <limits.h>\n#include <stdio.h>\n"
            "int parse_long(const char *s, long *out);\n"
            "int main(void) {\n"
            "  long v = 7;\n"
            "  assert(parse_long(\"123\", &v) == 0 && v == 123);\n"
            "  assert(parse_long(\"-45\", &v) == 0 && v == -45);\n"
            "  assert(parse_long(\"+0\", &v) == 0 && v == 0);\n"
            "  assert(parse_long(\"9223372036854775807\", &v) == 0 && v == LONG_MAX);\n"
            "  assert(parse_long(\"-9223372036854775808\", &v) == 0 && v == LONG_MIN);\n"
            "  v = 7;\n"
            "  assert(parse_long(\"9223372036854775808\", &v) == -1 && v == 7);\n"
            "  assert(parse_long(\"-9223372036854775809\", &v) == -1 && v == 7);\n"
            "  assert(parse_long(\"\", &v) == -1 && v == 7);\n"
            "  assert(parse_long(\"-\", &v) == -1 && v == 7);\n"
            "  assert(parse_long(\" 1\", &v) == -1 && v == 7);\n"
            "  assert(parse_long(\"12a\", &v) == -1 && v == 7);\n"
            "  assert(parse_long(NULL, &v) == -1 && v == 7);\n"
            "  puts(\"OK\");\n  return 0;\n}\n")},
        "cmd": "gcc -std=c11 -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all solution.c test.c -o t && ./t",
        "reference": (
            "#include <limits.h>\n#include <stddef.h>\n"
            "int parse_long(const char *s, long *out) {\n"
            "  if (!s || !*s) return -1;\n"
            "  int neg = 0; const char *p = s;\n"
            "  if (*p == '+' || *p == '-') { neg = *p == '-'; p++; }\n"
            "  if (!*p) return -1;\n"
            "  unsigned long lim = neg ? (unsigned long)LONG_MAX + 1UL : (unsigned long)LONG_MAX, acc = 0;\n"
            "  for (; *p; p++) {\n"
            "    if (*p < '0' || *p > '9') return -1;\n"
            "    unsigned d = (unsigned)(*p - '0');\n"
            "    if (acc > (lim - d) / 10) return -1;\n"
            "    acc = acc * 10 + d;\n"
            "  }\n"
            "  *out = neg ? (acc == (unsigned long)LONG_MAX + 1UL ? LONG_MIN : -(long)acc) : (long)acc;\n"
            "  return 0;\n}\n"),
    },
    {
        "id": "c_fix_remove_char", "lang": "c", "kind": "exec", "category": "bugfix",
        "prompt": (
            "This C function should return a newly allocated copy of `s` with every occurrence of `ch` removed.\n"
            "It crashes randomly in production. Find and fix the bug(s), keep the same signature.\n\n"
            "```c\n"
            "#include <stdlib.h>\n#include <string.h>\n\n"
            "char *remove_char(const char *s, char ch) {\n"
            "    char *out = malloc(strlen(s));\n"
            "    int j = 0;\n"
            "    for (int i = 0; i <= strlen(s); i++) {\n"
            "        if (s[i] != ch) out[j++] = s[i];\n"
            "    }\n"
            "    return out;\n"
            "}\n"
            "```\n" + ONLY_CODE),
        "solution_file": "solution.c",
        "files": {"test.c": (
            "#include <assert.h>\n#include <stdio.h>\n#include <stdlib.h>\n#include <string.h>\n"
            "char *remove_char(const char *s, char ch);\n"
            "static void check(const char *in, char ch, const char *want) {\n"
            "  char *got = remove_char(in, ch);\n"
            "  assert(got != NULL);\n"
            "  if (strcmp(got, want) != 0) { printf(\"got '%s' want '%s'\\n\", got, want); exit(1); }\n"
            "  free(got);\n}\n"
            "int main(void) {\n"
            "  check(\"hello\", 'l', \"heo\");\n  check(\"abc\", 'x', \"abc\");\n"
            "  check(\"\", 'a', \"\");\n  check(\"aaaa\", 'a', \"\");\n"
            "  puts(\"OK\");\n  return 0;\n}\n")},
        "cmd": "gcc -std=c11 -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all solution.c test.c -o t && ./t",
        "reference": (
            "#include <stdlib.h>\n#include <string.h>\n"
            "char *remove_char(const char *s, char ch) {\n"
            "  size_t n = strlen(s), j = 0;\n"
            "  char *out = malloc(n + 1);\n"
            "  if (!out) return NULL;\n"
            "  for (size_t i = 0; i < n; i++) if (s[i] != ch) out[j++] = s[i];\n"
            "  out[j] = '\\0';\n  return out;\n}\n"),
    },
    # ------------------------------------------------------------------ C++
    {
        "id": "cpp_impl_topo_sort", "lang": "cpp", "kind": "exec", "category": "implement",
        "prompt": (
            "Write a C++17 function\n"
            "`std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges);`\n"
            "Nodes are 0..n-1, each pair (u, v) is a directed edge u -> v. Return a topological order; when\n"
            "several nodes are available pick the smallest index first, so the answer is unique. If the graph\n"
            "contains a cycle return an empty vector. Include the headers you need and do not write main. "
            + ONLY_CODE),
        "solution_file": "solution.cpp",
        "files": {"test.cpp": (
            "#include <cassert>\n#include <iostream>\n#include <utility>\n#include <vector>\n"
            "std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges);\n"
            "int main() {\n"
            "  assert((topo_sort(4, {{3, 1}, {1, 0}, {2, 0}}) == std::vector<int>{2, 3, 1, 0}));\n"
            "  assert((topo_sort(3, {}) == std::vector<int>{0, 1, 2}));\n"
            "  assert(topo_sort(3, {{0, 1}, {1, 2}, {2, 0}}).empty());\n"
            "  assert((topo_sort(1, {}) == std::vector<int>{0}));\n"
            "  assert((topo_sort(5, {{4, 0}, {4, 1}, {0, 2}, {1, 2}, {3, 2}}) == std::vector<int>{3, 4, 0, 1, 2}));\n"
            "  std::cout << \"OK\\n\";\n}\n")},
        "cmd": "g++ -std=c++17 -O1 -g -fsanitize=address,undefined -D_GLIBCXX_DEBUG solution.cpp test.cpp -o t && ./t",
        "reference": (
            "#include <functional>\n#include <queue>\n#include <utility>\n#include <vector>\n"
            "std::vector<int> topo_sort(int n, const std::vector<std::pair<int, int>>& edges) {\n"
            "  std::vector<std::vector<int>> adj(n); std::vector<int> indeg(n, 0), out;\n"
            "  for (auto [u, v] : edges) { adj[u].push_back(v); indeg[v]++; }\n"
            "  std::priority_queue<int, std::vector<int>, std::greater<int>> q;\n"
            "  for (int i = 0; i < n; i++) if (!indeg[i]) q.push(i);\n"
            "  while (!q.empty()) { int u = q.top(); q.pop(); out.push_back(u);\n"
            "    for (int v : adj[u]) if (--indeg[v] == 0) q.push(v); }\n"
            "  if ((int)out.size() != n) out.clear();\n  return out;\n}\n"),
    },
    {
        "id": "cpp_fix_remove_evens", "lang": "cpp", "kind": "exec", "category": "bugfix",
        "prompt": (
            "This C++ function should remove all even numbers from `v` in place, keeping the order of the\n"
            "remaining elements. It sometimes crashes or skips elements. Fix it, keep the signature.\n\n"
            "```cpp\n#include <vector>\n\n"
            "void remove_evens(std::vector<int>& v) {\n"
            "    for (auto it = v.begin(); it != v.end(); ++it) {\n"
            "        if (*it % 2 == 0) v.erase(it);\n"
            "    }\n}\n```\n" + ONLY_CODE),
        "solution_file": "solution.cpp",
        "files": {"test.cpp": (
            "#include <cassert>\n#include <iostream>\n#include <vector>\n"
            "void remove_evens(std::vector<int>& v);\n"
            "int main() {\n"
            "  std::vector<int> a{2, 4, 6, 1, 3, 8, 5, 10};\n  remove_evens(a);\n"
            "  assert((a == std::vector<int>{1, 3, 5}));\n"
            "  std::vector<int> b{-2, -3, 0, 7};\n  remove_evens(b);\n  assert((b == std::vector<int>{-3, 7}));\n"
            "  std::vector<int> c;\n  remove_evens(c);\n  assert(c.empty());\n"
            "  std::cout << \"OK\\n\";\n}\n")},
        "cmd": "g++ -std=c++17 -O1 -g -fsanitize=address,undefined -D_GLIBCXX_DEBUG solution.cpp test.cpp -o t && ./t",
        "reference": (
            "#include <algorithm>\n#include <vector>\n"
            "void remove_evens(std::vector<int>& v) {\n"
            "  v.erase(std::remove_if(v.begin(), v.end(), [](int x) { return x % 2 == 0; }), v.end());\n}\n"),
    },
    # ------------------------------------------------------------------ Rust
    {
        "id": "rs_impl_word_freq", "lang": "rust", "kind": "exec", "category": "implement",
        "prompt": (
            "Write a Rust function `pub fn word_freq(text: &str) -> Vec<(String, usize)>`.\n"
            "A word is a maximal run of ASCII alphanumeric characters; everything else separates words.\n"
            "Words are compared case-insensitively and returned in lowercase. Return (word, count) pairs\n"
            "sorted by count descending, then by word ascending. Use only the standard library and do not\n"
            "write a main function. " + ONLY_CODE),
        "solution_file": "solution.rs",
        "files": {"main.rs": (
            "mod solution;\nuse solution::word_freq;\n"
            "fn p(v: &[(&str, usize)]) -> Vec<(String, usize)> { v.iter().map(|(w, c)| (w.to_string(), *c)).collect() }\n"
            "fn main() {\n"
            "    assert_eq!(word_freq(\"The cat, the DOG; the end. Cat!\"), p(&[(\"the\", 3), (\"cat\", 2), (\"dog\", 1), (\"end\", 1)]));\n"
            "    assert_eq!(word_freq(\"\"), p(&[]));\n"
            "    assert_eq!(word_freq(\"a1 A1 b-b\"), p(&[(\"a1\", 2), (\"b\", 2)]));\n"
            "    assert_eq!(word_freq(\"zeta alpha\"), p(&[(\"alpha\", 1), (\"zeta\", 1)]));\n"
            "    println!(\"OK\");\n}\n")},
        "cmd": "rustc --edition 2021 -O main.rs -o t 2>&1 && ./t",
        "reference": (
            "use std::collections::HashMap;\n"
            "pub fn word_freq(text: &str) -> Vec<(String, usize)> {\n"
            "    let mut m: HashMap<String, usize> = HashMap::new();\n"
            "    for w in text.split(|c: char| !c.is_ascii_alphanumeric()).filter(|w| !w.is_empty()) {\n"
            "        *m.entry(w.to_ascii_lowercase()).or_insert(0) += 1;\n    }\n"
            "    let mut v: Vec<_> = m.into_iter().collect();\n"
            "    v.sort_by(|a, b| b.1.cmp(&a.1).then(a.0.cmp(&b.0)));\n    v\n}\n"),
    },
    {
        "id": "rs_fix_longest_borrow", "lang": "rust", "kind": "exec", "category": "bugfix",
        "prompt": (
            "This Rust function should return the longest word of the slice (the first one on ties, \"\" for an\n"
            "empty slice) but it does not compile:\n\n"
            "```rust\n"
            "pub fn longest<'a>(words: &'a [String]) -> &'a str {\n"
            "    let mut best = String::new();\n"
            "    for w in words {\n"
            "        if w.len() > best.len() {\n"
            "            best = w.clone();\n"
            "        }\n"
            "    }\n"
            "    &best\n"
            "}\n```\n\n"
            "```text\n"
            "error[E0515]: cannot return reference to local variable `best`\n"
            " --> src/lib.rs:8:5\n  |\n8 |     &best\n  |     ^^^^^ returns a reference to data owned by the current function\n"
            "```\n"
            "Fix it without changing the signature and without allocating. Do not write a main function. "
            + ONLY_CODE),
        "solution_file": "solution.rs",
        "files": {"main.rs": (
            "mod solution;\nuse solution::longest;\n"
            "fn main() {\n"
            "    let v: Vec<String> = [\"ab\", \"abcd\", \"xyzw\", \"a\"].iter().map(|s| s.to_string()).collect();\n"
            "    assert_eq!(longest(&v), \"abcd\");\n"
            "    let e: Vec<String> = vec![];\n    assert_eq!(longest(&e), \"\");\n"
            "    let one = vec![String::from(\"solo\")];\n    assert_eq!(longest(&one), \"solo\");\n"
            "    println!(\"OK\");\n}\n")},
        "cmd": "rustc --edition 2021 -O main.rs -o t 2>&1 && ./t",
        "reference": (
            "pub fn longest<'a>(words: &'a [String]) -> &'a str {\n"
            "    let mut best: &'a str = \"\";\n"
            "    for w in words { if w.len() > best.len() { best = w; } }\n    best\n}\n"),
    },
    # ------------------------------------------------------------------ Java
    {
        "id": "java_impl_rle", "lang": "java", "kind": "exec", "category": "implement",
        "prompt": (
            "Write a Java class `Solution` with a method `public static String compress(String s)` that performs\n"
            "run-length encoding: each maximal run of the same character becomes the character followed by the\n"
            "run length, e.g. \"aaabcc\" -> \"a3b1c2\", \"\" -> \"\". Runs can be longer than 9 (\"aaaaaaaaaaaa\" ->\n"
            "\"a12\"). Throw IllegalArgumentException for null. Do not write a main method. " + ONLY_CODE),
        "solution_file": "Solution.java",
        "files": {"Main.java": (
            "public class Main {\n"
            "  static void eq(String a, String b) { if (!a.equals(b)) throw new AssertionError(a + \" != \" + b); }\n"
            "  public static void main(String[] args) {\n"
            "    eq(Solution.compress(\"aaabcc\"), \"a3b1c2\");\n    eq(Solution.compress(\"\"), \"\");\n"
            "    eq(Solution.compress(\"aaaaaaaaaaaa\"), \"a12\");\n    eq(Solution.compress(\"abAB\"), \"a1b1A1B1\");\n"
            "    try { Solution.compress(null); throw new AssertionError(\"no exception\"); }\n"
            "    catch (IllegalArgumentException expected) { }\n"
            "    System.out.println(\"OK\");\n  }\n}\n")},
        "cmd": "javac -d . Solution.java Main.java && java -cp . Main",
        "reference": (
            "public class Solution {\n"
            "  public static String compress(String s) {\n"
            "    if (s == null) throw new IllegalArgumentException(\"null\");\n"
            "    StringBuilder sb = new StringBuilder();\n"
            "    for (int i = 0; i < s.length();) { int j = i; while (j < s.length() && s.charAt(j) == s.charAt(i)) j++;\n"
            "      sb.append(s.charAt(i)).append(j - i); i = j; }\n"
            "    return sb.toString();\n  }\n}\n"),
    },
    {
        "id": "java_fix_binary_search", "lang": "java", "kind": "exec", "category": "bugfix",
        "prompt": (
            "This Java method should return the index of `target` in the sorted array `a`, or -1 if absent.\n"
            "Sometimes it never returns. Fix all the bugs, including potential integer overflow, and keep the\n"
            "class and method names.\n\n"
            "```java\n"
            "public class Solution {\n"
            "    public static int binarySearch(int[] a, int target) {\n"
            "        int lo = 0, hi = a.length;\n"
            "        while (lo < hi) {\n"
            "            int mid = (lo + hi) / 2;\n"
            "            if (a[mid] == target) return mid;\n"
            "            if (a[mid] < target) lo = mid;\n"
            "            else hi = mid;\n"
            "        }\n"
            "        return -1;\n"
            "    }\n}\n```\n" + ONLY_CODE),
        "solution_file": "Solution.java",
        "files": {"Main.java": (
            "public class Main {\n"
            "  public static void main(String[] args) {\n"
            "    int[] a = {1, 3, 5, 7, 9, 11};\n"
            "    for (int i = 0; i < a.length; i++) if (Solution.binarySearch(a, a[i]) != i) throw new AssertionError(\"miss \" + a[i]);\n"
            "    for (int x : new int[]{0, 2, 4, 12, -5}) if (Solution.binarySearch(a, x) != -1) throw new AssertionError(\"false hit \" + x);\n"
            "    if (Solution.binarySearch(new int[0], 3) != -1) throw new AssertionError(\"empty\");\n"
            "    System.out.println(\"OK\");\n  }\n}\n")},
        "cmd": "javac -d . Solution.java Main.java && java -cp . Main",
        "reference": (
            "public class Solution {\n"
            "  public static int binarySearch(int[] a, int target) {\n"
            "    int lo = 0, hi = a.length;\n"
            "    while (lo < hi) { int mid = lo + (hi - lo) / 2;\n"
            "      if (a[mid] == target) return mid; if (a[mid] < target) lo = mid + 1; else hi = mid; }\n"
            "    return -1;\n  }\n}\n"),
    },
    # ------------------------------------------------------------------ Bash
    {
        "id": "bash_impl_count_ext", "lang": "bash", "kind": "exec", "category": "implement",
        "prompt": (
            "Write a Bash script that takes one argument DIR and prints, for every file extension found in\n"
            "regular files under DIR (recursively), a line `<extension> <count>`. The extension is the text\n"
            "after the last dot of the file name, converted to lowercase; files whose name has no dot are\n"
            "counted under `(none)`. File names may contain spaces. Sort lines by count descending, then by\n"
            "extension ascending. If DIR is missing or not a directory print an error to stderr and exit 1.\n"
            + ONLY_CODE),
        "solution_file": "solution.sh",
        "files": {"test.sh": (
            "set -eu\nd=$(mktemp -d)\nmkdir -p \"$d/sub dir/deep\"\n"
            "touch \"$d/a.txt\" \"$d/b.TXT\" \"$d/sub dir/c.txt\" \"$d/sub dir/my file.md\" \"$d/sub dir/deep/x.tar.gz\" \"$d/README\" \"$d/sub dir/deep/Makefile\"\n"
            "got=$(bash solution.sh \"$d\")\n"
            "want=$(printf '%s\\n' 'txt 3' '(none) 2' 'gz 1' 'md 1')\n"
            "if [ \"$got\" != \"$want\" ]; then echo \"got:\"; echo \"$got\"; exit 1; fi\n"
            "if bash solution.sh \"$d/nope\" 2>/dev/null; then echo 'no error on missing dir'; exit 1; fi\n"
            "echo OK\n")},
        "cmd": "bash test.sh",
        "reference": (
            "#!/usr/bin/env bash\nset -euo pipefail\n"
            "[ $# -eq 1 ] && [ -d \"$1\" ] || { echo 'usage: script DIR' >&2; exit 1; }\n"
            "find \"$1\" -type f -print0 | while IFS= read -r -d '' f; do n=${f##*/};\n"
            "  if [[ $n == *.* ]]; then e=${n##*.}; echo \"${e,,}\"; else echo '(none)'; fi; done |\n"
            "  sort | uniq -c | awk '{print $2, $1}' | sort -k2,2nr -k1,1\n"),
    },
    {
        "id": "bash_fix_backup", "lang": "bash", "kind": "exec", "category": "bugfix",
        "prompt": (
            "This Bash script should copy every .txt file of SRC_DIR (not recursive) into DEST_DIR, adding the\n"
            "suffix .bak. It fails with file or directory names containing spaces, and when SRC_DIR has no .txt\n"
            "files it prints errors and exits with a non-zero status (it should copy nothing and exit 0).\n"
            "Fix it.\n\n"
            "```bash\n#!/usr/bin/env bash\n# Usage: backup.sh SRC_DIR DEST_DIR\n"
            "src=$1\ndest=$2\n"
            "for f in $(ls $src/*.txt); do\n"
            "    name=$(basename $f)\n"
            "    cp $f $dest/$name.bak\n"
            "done\n```\n" + ONLY_CODE),
        "solution_file": "solution.sh",
        "files": {"test.sh": (
            "set -eu\ns=$(mktemp -d)/'src dir'; t=$(mktemp -d)/'dest dir'; mkdir -p \"$s\" \"$t\"\n"
            "echo 1 > \"$s/my notes.txt\"; echo 2 > \"$s/a.txt\"; echo 3 > \"$s/b.md\"\n"
            "bash solution.sh \"$s\" \"$t\"\n"
            "[ -f \"$t/my notes.txt.bak\" ] && [ -f \"$t/a.txt.bak\" ] || { echo missing; ls -la \"$t\"; exit 1; }\n"
            "[ ! -e \"$t/b.md.bak\" ] || { echo copied md; exit 1; }\n"
            "[ \"$(cat \"$t/my notes.txt.bak\")\" = 1 ] || exit 1\n"
            "e=$(mktemp -d)/empty; mkdir -p \"$e\"; out=$(mktemp -d)\n"
            "bash solution.sh \"$e\" \"$out\" 2>err.txt\n"
            "[ -z \"$(ls -A \"$out\")\" ] || { echo copied from empty; exit 1; }\n"
            "echo OK\n")},
        "cmd": "bash test.sh",
        "reference": (
            "#!/usr/bin/env bash\nset -euo pipefail\nshopt -s nullglob\n"
            "src=$1\ndest=$2\n"
            "for f in \"$src\"/*.txt; do\n  cp -- \"$f\" \"$dest/$(basename -- \"$f\").bak\"\ndone\n"),
    },
    # ------------------------------------------------------------------ JavaScript / TypeScript
    {
        "id": "ts_impl_parse_query", "lang": "typescript", "kind": "exec", "category": "implement",
        "prompt": (
            "Write a TypeScript module that exports\n"
            "`export function parseQuery(qs: string): Record<string, string | string[]>`.\n"
            "It parses a URL query string: an optional leading '?' is ignored, pairs are separated by '&',\n"
            "empty pairs are skipped, key and value are separated by the first '='. A key without '=' gets the\n"
            "value \"\". Both key and value are decoded with decodeURIComponent after replacing '+' with a\n"
            "space. A key that appears more than once maps to an array of its values in order of appearance.\n"
            "Use only plain TypeScript (no imports, no enums, no namespaces). " + ONLY_CODE),
        "solution_file": "solution.ts",
        "files": {"test.ts": (
            "import { parseQuery } from './solution.ts';\nimport assert from 'node:assert/strict';\n"
            "assert.deepEqual(parseQuery('?a=1&b=hello+world&a=2&c'), { a: ['1', '2'], b: 'hello world', c: '' });\n"
            "assert.deepEqual(parseQuery(''), {});\n"
            "assert.deepEqual(parseQuery('x=%E2%9C%93&&y=a=b'), { x: '\\u2713', y: 'a=b' });\n"
            "assert.deepEqual(parseQuery('k=1&k=2&k=3'), { k: ['1', '2', '3'] });\n"
            "console.log('OK');\n")},
        "cmd": "node --no-warnings test.ts",
        "reference": (
            "export function parseQuery(qs: string): Record<string, string | string[]> {\n"
            "  const out: Record<string, string | string[]> = {};\n"
            "  const dec = (s: string) => decodeURIComponent(s.replace(/\\+/g, ' '));\n"
            "  for (const part of qs.replace(/^\\?/, '').split('&')) {\n"
            "    if (!part) continue;\n    const i = part.indexOf('=');\n"
            "    const k = dec(i < 0 ? part : part.slice(0, i)), v = i < 0 ? '' : dec(part.slice(i + 1));\n"
            "    const cur = out[k];\n"
            "    if (cur === undefined) out[k] = v; else if (Array.isArray(cur)) cur.push(v); else out[k] = [cur, v];\n"
            "  }\n  return out;\n}\n"),
    },
    {
        "id": "js_fix_fetch_all", "lang": "javascript", "kind": "exec", "category": "bugfix",
        "prompt": (
            "This Node.js function should call `fetchOne` for every id (concurrently is fine) and resolve to the\n"
            "results in the same order as `ids`. It returns an empty or partial array, sometimes in the wrong\n"
            "order. Fix it and keep the CommonJS export.\n\n"
            "```javascript\n"
            "async function fetchAll(ids, fetchOne) {\n"
            "  const results = [];\n"
            "  ids.forEach(async (id) => {\n"
            "    results.push(await fetchOne(id));\n"
            "  });\n"
            "  return results;\n"
            "}\n\nmodule.exports = { fetchAll };\n```\n" + ONLY_CODE),
        "solution_file": "solution.cjs",
        "files": {"test.cjs": (
            "const assert = require('node:assert/strict');\nconst { fetchAll } = require('./solution.cjs');\n"
            "const sleep = (ms) => new Promise((r) => setTimeout(r, ms));\n"
            "(async () => {\n"
            "  const got = await fetchAll([1, 2, 3], async (id) => { await sleep(40 - id * 10); return id * 10; });\n"
            "  assert.deepEqual(got, [10, 20, 30]);\n"
            "  assert.deepEqual(await fetchAll([], async () => 1), []);\n"
            "  console.log('OK');\n"
            "})().catch((e) => { console.error(e); process.exit(1); });\n")},
        "cmd": "node test.cjs",
        "reference": (
            "async function fetchAll(ids, fetchOne) {\n  return Promise.all(ids.map((id) => fetchOne(id)));\n}\n"
            "module.exports = { fetchAll };\n"),
    },
    # ------------------------------------------------------------------ terminal usage (executable)
    {
        "id": "sh_terminal_find_gzip", "lang": "bash", "kind": "exec", "category": "terminal",
        "prompt": (
            "Give a single shell command (it may use pipes) that finds all regular files whose name ends in\n"
            ".log under the directory stored in the variable $LOGDIR (recursively), modified less than 2 days\n"
            "ago and larger than 1 MiB, and compresses each of them with gzip while keeping the original file.\n"
            "File names may contain spaces. " + ONLY_CODE),
        "solution_file": "solution.sh",
        "files": {"test.sh": (
            "set -eu\nexport LOGDIR=$(mktemp -d)\nmkdir -p \"$LOGDIR/a b\"\n"
            "mk() { head -c \"$2\" /dev/zero > \"$1\"; touch -d \"$3\" \"$1\"; }\n"
            "mk \"$LOGDIR/a b/big new.log\" 2097152 '1 day ago'\n"
            "mk \"$LOGDIR/big_old.log\" 2097152 '10 days ago'\n"
            "mk \"$LOGDIR/small.log\" 102400 '1 day ago'\n"
            "mk \"$LOGDIR/big.txt\" 2097152 '1 day ago'\n"
            "bash solution.sh\n"
            "[ -f \"$LOGDIR/a b/big new.log.gz\" ] && [ -f \"$LOGDIR/a b/big new.log\" ] || { echo 'not compressed or original removed'; exit 1; }\n"
            "for x in big_old.log small.log big.txt; do [ ! -e \"$LOGDIR/$x.gz\" ] || { echo \"wrongly compressed $x\"; exit 1; }; done\n"
            "echo OK\n")},
        "cmd": "bash test.sh",
        "reference": "find \"$LOGDIR\" -type f -name '*.log' -mtime -2 -size +1M -exec gzip -k {} +\n",
    },
    # ------------------------------------------------------------------ Italian prompt (executable + prose language)
    {
        "id": "it_impl_palindrome", "lang": "python", "kind": "exec", "category": "italian",
        "prompt": (
            "Scrivi una funzione Python `is_palindrome(s: str) -> bool` che restituisce True se la stringa è\n"
            "palindroma considerando solo lettere e cifre e ignorando maiuscole e minuscole (\"I topi non\n"
            "avevano nipoti\" è palindroma). Prima del codice spiega in italiano, in due o tre frasi, l'approccio\n"
            "che usi. Poi fornisci un unico blocco di codice. Il codice e i commenti devono essere in inglese."),
        "solution_file": "solution.py",
        "files": {"test_solution.py": (
            "from solution import is_palindrome\n"
            "assert is_palindrome('I topi non avevano nipoti')\nassert is_palindrome('A man, a plan, a canal: Panama')\n"
            "assert not is_palindrome('ciao')\nassert is_palindrome('')\nassert is_palindrome('Àà') in (True, False)\n"
            "print('OK')\n")},
        "cmd": "python3 test_solution.py",
        "require_prose_language": "it",
        "reference": "def is_palindrome(s):\n    t = [c.lower() for c in s if c.isalnum()]\n    return t == t[::-1]\n",
    },
    # ------------------------------------------------------------------ rubric tasks
    {
        "id": "dbg_python_traceback", "lang": "python", "kind": "rubric", "category": "logs",
        "prompt": (
            "Our service crashes at startup. Explain the root cause and propose a minimal fix.\n\n"
            "```text\n"
            "Traceback (most recent call last):\n"
            "  File \"/srv/app/main.py\", line 12, in <module>\n"
            "    client = build_client(load_settings(\"prod.toml\"))\n"
            "  File \"/srv/app/settings.py\", line 42, in build_client\n"
            "    return HttpClient(base_url=cfg[\"http\"][\"base_url\"], timeout=cfg[\"http\"][\"timeout\"])\n"
            "KeyError: 'timeout'\n"
            "```\n\n"
            "prod.toml:\n```toml\n[http]\nbase_url = \"https://api.internal\"\nretries = 3\n```\n\n"
            "staging.toml:\n```toml\n[http]\nbase_url = \"https://api.staging\"\ntimeout = 5\nretries = 3\n```\n"),
        "rubric": [
            ["timeout"],
            [r"prod\.toml"],
            [r"miss", r"not (present|defined|set)", r"absent", r"lack"],
            [r"\.get\(", r"default", r"add .*timeout"],
            [r"settings\.py", r"line 42", r"build_client"],
        ],
    },
    {
        "id": "dbg_c_asan_uaf", "lang": "c", "kind": "rubric", "category": "logs",
        "prompt": (
            "Explain this AddressSanitizer report and show the corrected loop.\n\n"
            "```c\n"
            "void list_free(struct node *head) {\n"
            "    for (struct node *n = head; n != NULL; n = n->next) {\n"
            "        free(n->payload);\n"
            "        free(n);\n"
            "    }\n}\n```\n\n```text\n"
            "==4242==ERROR: AddressSanitizer: heap-use-after-free on address 0x602000000018 at pc 0x55d1 bp 0x7ffd sp 0x7ffd\n"
            "READ of size 8 at 0x602000000018 thread T0\n"
            "    #0 0x55d1 in list_free src/list.c:31\n"
            "    #1 0x55d2 in main src/main.c:77\n"
            "0x602000000018 is located 8 bytes inside of 16-byte region [0x602000000010,0x602000000020)\n"
            "freed by thread T0 here:\n"
            "    #0 0x7f11 in free\n    #1 0x55d1 in list_free src/list.c:33\n"
            "```\n"),
        "rubric": [
            [r"use[- ]after[- ]free"],
            [r"n->next", r"next (pointer|field|member)"],
            [r"after (it is |it's |being )?freed", r"already (been )?freed", r"freed (before|memory)"],
            # rubric fix 2026-11-07 (before freezing): accept any loop variable name, e.g. head->next
            [r"(tmp|next|nxt)\s*=\s*\w+->next", r"struct node \*\w+\s*=\s*\w+->next"],
        ],
    },
    {
        "id": "repo_multi_file", "lang": "python", "kind": "rubric", "category": "repository",
        "prompt": (
            "Here is a small Python project. (1) Users report that after deleting a task, newly added tasks\n"
            "sometimes get the same id as an existing task: find the bug and explain it. (2) We want to add a\n"
            "`--format json` option to the `list` command: list every file and function that must change.\n\n"
            "`todo/cli.py`\n```python\nimport argparse\nfrom todo.storage import Storage\n\n"
            "def cmd_list(store, args):\n    for t in store.all():\n        print(f\"{t.id}\\t{'x' if t.done else ' '}\\t{t.title}\")\n\n"
            "def cmd_add(store, args):\n    t = store.add(args.title)\n    print(t.id)\n\n"
            "def main(argv=None):\n    p = argparse.ArgumentParser()\n    sub = p.add_subparsers(dest='cmd', required=True)\n"
            "    sub.add_parser('list')\n    a = sub.add_parser('add'); a.add_argument('title')\n"
            "    d = sub.add_parser('delete'); d.add_argument('id', type=int)\n"
            "    args = p.parse_args(argv)\n    store = Storage('todo.json')\n"
            "    {'list': cmd_list, 'add': cmd_add, 'delete': lambda s, a: s.delete(a.id)}[args.cmd](store, args)\n```\n\n"
            "`todo/storage.py`\n```python\nimport json, os\nfrom todo.models import Task\n\n"
            "class Storage:\n    def __init__(self, path):\n        self.path = path\n"
            "        self.tasks = [Task(**d) for d in json.load(open(path))] if os.path.exists(path) else []\n\n"
            "    def all(self):\n        return list(self.tasks)\n\n"
            "    def add(self, title):\n        t = Task(id=len(self.tasks) + 1, title=title, done=False)\n"
            "        self.tasks.append(t)\n        self._save()\n        return t\n\n"
            "    def delete(self, task_id):\n        self.tasks = [t for t in self.tasks if t.id != task_id]\n        self._save()\n\n"
            "    def _save(self):\n        json.dump([t.to_dict() for t in self.tasks], open(self.path, 'w'))\n```\n\n"
            "`todo/models.py`\n```python\nfrom dataclasses import dataclass, asdict\n\n@dataclass\nclass Task:\n"
            "    id: int\n    title: str\n    done: bool\n\n    def to_dict(self):\n        return asdict(self)\n```\n"),
        "rubric": [
            [r"len\(self\.tasks\)"],
            [r"max\(", r"next_id", r"counter", r"highest"],
            [r"cli\.py"],
            [r"cmd_list"],
            [r"add_parser\('list'\)", r"add_argument\(['\"]--format", r"list (sub)?parser"],
            [r"to_dict", r"json\.dumps"],
        ],
    },
    {
        "id": "docs_rate_limit", "lang": "none", "kind": "rubric", "category": "documentation",
        "prompt": (
            "Read this excerpt of the documentation of an internal API and answer the questions precisely.\n\n"
            "---\n## Rate limiting\nEvery API key has a budget of 600 requests per rolling window of 10 minutes.\n"
            "Requests to `/v2/batch` count as 5 requests each. Requests that fail with HTTP 4xx (except 429)\n"
            "still consume budget; requests rejected with 429 do not. When the budget is exhausted the server\n"
            "answers `429 Too Many Requests` with the header `X-RateLimit-Reset`, containing the number of\n"
            "seconds until enough budget is available again (not a timestamp). Clients MUST wait at least that\n"
            "long; retrying earlier extends the block by 60 seconds each time. Keys created before 2024-01-01\n"
            "have half the budget.\n---\n\n"
            "Q1. A key created in 2023 sends only /v2/batch calls: how many can it send in 10 minutes?\n"
            "Q2. Do requests answered with 404 count against the budget? And those answered with 429?\n"
            "Q3. Which header tells the client how long to wait, and what is its unit?\n"
            "Q4. What happens if the client retries before that time?\n"),
        "rubric": [
            [r"\b60\b"],
            [r"404.{0,80}(yes|count|consume)", r"(yes|count|consume).{0,80}404"],
            [r"429.{0,80}(not|don't|do not)", r"(not|don't|do not).{0,60}429"],
            [r"X-RateLimit-Reset"],
            [r"seconds"],
            [r"60 (more )?seconds", r"extend"],
        ],
    },
    {
        "id": "tests_pytest_output", "lang": "python", "kind": "rubric", "category": "tests",
        "prompt": (
            "Interpret this pytest run: which tests fail, why, and for each failure say whether the bug is in\n"
            "the test or in the code under test.\n\n```text\n"
            "============================= test session starts ==============================\n"
            "collected 4 items\n\n"
            "tests/test_money.py .F.E                                                  [100%]\n\n"
            "==================================== ERRORS ====================================\n"
            "____________________ ERROR at setup of test_convert_currency ____________________\n"
            "file tests/test_money.py, line 30\n  def test_convert_currency(rates_table):\n"
            "E       fixture 'rates_table' not found\n"
            ">       available fixtures: cache, capfd, capsys, monkeypatch, rate_table, tmp_path\n"
            "=================================== FAILURES ===================================\n"
            "_______________________________ test_split_bill ________________________________\n"
            "    def test_split_bill():\n"
            "        # 100.00 split in 3 parts must sum back to 100.00 exactly\n"
            ">       assert sum(split_bill(Decimal('100.00'), 3)) == Decimal('100.00')\n"
            "E       AssertionError: assert Decimal('99.99') == Decimal('100.00')\n"
            "tests/test_money.py:18: AssertionError\n"
            "=========================== short test summary info ============================\n"
            "FAILED tests/test_money.py::test_split_bill - AssertionError\n"
            "ERROR tests/test_money.py::test_convert_currency\n"
            "==================== 1 failed, 2 passed, 1 error in 0.12s =====================\n```\n"),
        "rubric": [
            [r"test_split_bill"],
            [r"test_convert_currency"],
            [r"rate_table"],
            # rubric fix 2026-11-07 (before freezing): "singular vs plural" / "change the fixture name"
            [r"typo", r"misspel", r"wrong (fixture )?name", r"renam", r"singular", r"plural",
             r"(change|fix|correct|use) the fixture name", r"should (use|be) .{0,3}rate_table"],
            [r"remainder", r"round", r"0\.01", r"cent"],
            [r"(code|implementation|split_bill).{0,60}(bug|wrong|incorrect)", r"bug .{0,40}(in )?(the )?(code|implementation|split_bill)"],
        ],
    },
]
