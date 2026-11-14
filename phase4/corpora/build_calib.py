"""Phase 4 calibration corpora ("calib-v1"), strictly separate from DEV and held-out material.

Split rules:
- sources are files installed on this machine that NO existing corpus uses (every path listed in the nll-v1 and
  nll-heldout-v1 manifests is excluded, .mo catalogues by name);
- after extraction, every chunk that shares a 13-word sequence with any benchmark text (all task files of
  benchmarks/tasks and benchmarks/agent, HumanEval DEV + held-out, the nll corpora) is dropped (contamination check);
- each category gets the same character budget, so no category dominates by size (REAP selection also normalises
  each corpus, qwse_p4.reap).

Categories built here (static text): code_py, code_c_cpp, code_rs, code_ts_js, code_bash, prose_en, prose_it,
prose_zh, code_zh_comments, instr_zh (authored below, Chinese coding instructions written for calibration only).
Categories that need the model to generate text (reasoning traces, reasoning_zh, tool calls, multi-file work) are
declared in the manifest as "pending_generation" with their prompt sources; they are produced later by the runtime,
from prompts that are not DEV or held-out.

  python phase4/corpora/build_calib.py [--budget 60000] [--out phase4/corpora/calib-v1]
Deterministic: sorted file lists, fixed stride, no randomness. Not published (mixed licences): the manifest is.
"""
from __future__ import annotations

import argparse
import glob
import gzip
import hashlib
import json
import re
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HOME = Path.home()
NGRAM = 13
MAX_FILE = 3000

CATEGORIES = {
    "code_py": ["/usr/lib/python3*/[a-z]*.py", "/usr/lib/python3*/[a-z]*/*.py"],
    "code_c_cpp": ["/usr/include/*.h", "/usr/include/*/*.h", "/usr/include/c++/*/*"],
    "code_rs": [str(HOME / ".cargo/registry/src/*/*/src/*.rs")],
    "code_ts_js": [str(HOME / ".npm-global/lib/node_modules/**/dist/*.js"),
                   str(HOME / ".npm-global/lib/node_modules/**/*[!.d].ts")],
    "code_bash": ["/usr/bin/*", "/usr/share/**/*.sh", "/usr/lib/**/*.sh", "/etc/profile.d/*.sh"],
    "prose_en": ["/usr/share/man/man1/*.1.gz", "/usr/share/man/man5/*.5.gz"],
    "prose_it": ["/usr/share/man/it/man*/*.gz", "/usr/share/locale/it/LC_MESSAGES/*.mo"],
    "prose_zh": ["/usr/share/man/zh_CN/man*/*.gz", "/usr/share/help/zh_CN/*/*.page",
                 "/usr/share/locale/zh_CN/LC_MESSAGES/*.mo"],
    "code_zh_comments": [str(HOME / ".cargo/registry/src/*/*/src/**/*.rs"),
                         str(HOME / ".npm-global/lib/node_modules/**/*.ts"), "/usr/lib/python3*/site-packages/**/*.py"],
}
# Code with Chinese comments written for calibration (the machine has almost none installed).
CODE_ZH = [
    """def moving_average(values, window):
    # 计算滑动平均值，window 为窗口大小
    if window <= 0:
        raise ValueError("窗口大小必须为正数")
    result = []
    total = 0.0
    for i, v in enumerate(values):
        total += v  # 累加当前值
        if i >= window:
            total -= values[i - window]  # 移除窗口外的旧值
        if i >= window - 1:
            result.append(total / window)
    return result""",
    """/* 去掉字符串末尾的空白字符，原地修改并返回新长度 */
size_t rtrim_inplace(char *s) {
    size_t n = strlen(s);
    while (n > 0 && isspace((unsigned char) s[n - 1])) {
        s[--n] = '\\0';   /* 逐个替换为结束符 */
    }
    return n;              /* 调用者可以据此判断是否全为空白 */
}""",
    """// 节流函数：在 interval 毫秒内最多执行一次 fn
function throttle(fn, interval) {
  let last = 0;
  return function (...args) {
    const now = Date.now();
    if (now - last >= interval) {  // 距离上次执行已超过间隔
      last = now;
      return fn.apply(this, args);
    }
  };
}""",
    """import json
from pathlib import Path


def load_config(path, defaults):
    # 读取 JSON 配置文件，缺失的字段使用默认值
    data = {}
    p = Path(path)
    if p.exists():
        data = json.loads(p.read_text(encoding="utf-8"))
    merged = dict(defaults)
    merged.update(data)  # 文件中的值覆盖默认值
    return merged""",
    """// 统计字符串中每个单词出现的次数，忽略大小写
fn word_count(text: &str) -> std::collections::HashMap<String, usize> {
    let mut counts = std::collections::HashMap::new();
    for w in text.split_whitespace() {
        let key = w.to_lowercase();  // 统一转换为小写
        *counts.entry(key).or_insert(0) += 1;
    }
    counts
}""",
    """class Stack:
    # 用列表实现的栈
    def __init__(self):
        self._items = []

    def push(self, x):
        # 入栈
        self._items.append(x)

    def pop(self):
        # 出栈，栈为空时抛出异常
        if not self._items:
            raise IndexError("栈为空")
        return self._items.pop()""",
    """#!/bin/bash
# 备份指定目录到带日期的压缩包中
src="$1"
dst="${2:-/tmp}"
if [ ! -d "$src" ]; then
  echo "源目录不存在: $src" >&2   # 参数检查
  exit 1
fi
name="backup_$(date +%Y%m%d).tar.gz"
tar -czf "$dst/$name" -C "$src" .   # 打包并压缩
echo "已保存到 $dst/$name"
""",
    """def retry(fn, attempts=3):
    # 失败时重试，最多 attempts 次，最后一次失败时抛出原始异常
    for i in range(attempts):
        try:
            return fn()
        except Exception:
            if i == attempts - 1:
                raise""",
]
# Chinese coding instructions written for calibration (not translations of any benchmark task).
INSTR_ZH = [
    "请用 Python 写一个函数，读取 CSV 文件并返回每一列的平均值，忽略空值。",
    "用 C 语言实现一个固定大小的环形缓冲区，支持 push、pop 和判断是否已满。",
    "写一个 Bash 脚本，找出当前目录下最近七天修改过的所有 .log 文件并压缩它们。",
    "请解释下面这段 Rust 代码中的所有权问题，并给出修改后的版本。",
    "用 TypeScript 写一个防抖函数，要求类型安全并支持取消。",
    "实现一个 LRU 缓存类，get 和 put 的时间复杂度都要是 O(1)。",
    "这个函数在输入为空列表时会崩溃，请找出原因并修复，同时补充单元测试。",
    "写一个 Python 脚本，递归遍历目录，统计每种文件扩展名的数量并按数量排序输出。",
    "请把这段同步的网络请求代码改写成使用 asyncio 的异步版本。",
    "用 Java 实现二叉搜索树的插入、删除和中序遍历。",
    "写一个正则表达式，匹配形如 2024-01-31 的日期，并说明它的局限。",
    "请为这个 REST 接口设计错误处理：参数缺失、权限不足和资源不存在分别返回什么状态码？",
    "用 C++ 写一个模板函数，对任意可比较的容器进行原地快速排序。",
    "解释 Git 中 rebase 和 merge 的区别，并说明在团队协作中什么时候用哪一个。",
    "写一个函数判断字符串是否是有效的括号序列，支持圆括号、方括号和花括号。",
    "请优化下面这段代码，它对一百万条记录做了两层循环，速度太慢。",
    "用 SQL 查询每个部门工资最高的前三名员工。",
    "写一个命令行工具，接受文件路径参数，输出文件的行数、单词数和字节数。",
    "请检查这段多线程代码是否存在竞态条件，如果有，用锁或原子操作修复。",
    "实现一个简单的词法分析器，把算术表达式拆分成数字、运算符和括号。",
    "写一个 Python 装饰器，记录函数的执行时间，并在超过阈值时打印警告。",
    "这个配置文件的读取逻辑不支持默认值，请重构它，使缺失的字段使用默认配置。",
    "用 JavaScript 实现深拷贝，正确处理循环引用和日期对象。",
    "请写出合并两个有序链表的函数，并分析时间和空间复杂度。",
    "设计一个重试机制：最多重试五次，每次等待时间指数增长，并支持随机抖动。",
    "写一个函数，把以秒为单位的时长格式化成“X小时Y分Z秒”。",
    "请解释为什么这段浮点数比较会失败，并给出更可靠的比较方法。",
    "用 Rust 实现一个线程安全的计数器，并在多个线程中并发递增。",
    "这个函数名不清楚，请重命名，并更新仓库中所有调用它的地方。",
    "写一个脚本，解析 JSON 日志，统计每个错误码出现的次数。",
]

BENCH_TEXT_GLOBS = ["benchmarks/tasks/*.py", "benchmarks/agent/tasks_*.py", "benchmarks/corpora/nll-v1/*.txt",
                    "benchmarks/corpora/nll-heldout-v1/*.txt", "benchmarks/corpora/nll-think-v1/*.txt"]


def mo_strings(path: Path) -> list[str]:
    b = path.read_bytes()
    if len(b) < 28:
        return []
    magic = struct.unpack("<I", b[:4])[0]
    e = "<" if magic == 0x950412DE else ">"
    _, n, _, toff = struct.unpack(e + "4I", b[4:20])
    out = []
    for i in range(n):
        ln, off = struct.unpack(e + "2I", b[toff + 8 * i: toff + 8 * i + 8])
        s = b[off:off + ln].decode("utf-8", "ignore").split("\0")[0]
        if s and not s.startswith("Project-Id"):
            out.append(s)
    return out


def read_text(path: Path) -> str:
    try:
        if path.suffix == ".gz":
            t = gzip.decompress(path.read_bytes()).decode("utf-8", "ignore")
            return "\n".join(l for l in t.splitlines() if not l.startswith((".\\\"", "'\\\"")))  # drop troff comments
        if path.suffix == ".mo":
            return "\n".join(mo_strings(path))
        b = path.read_bytes()
        if b"\0" in b[:4096]:
            return ""
        return b.decode("utf-8")
    except (OSError, UnicodeDecodeError, EOFError, struct.error):
        return ""


CJK = re.compile(r"[一-鿿]")
COMMENT = re.compile(r"(//|#|/\*|\*)\s*.*[一-鿿]")


def accept(cat: str, text: str) -> bool:
    if len(text) < 200:
        return False
    if cat == "code_bash":
        head = text[:60]
        return (text.startswith("#!") and ("sh\n" in head or "bash" in head)) or (
            "\nfi\n" in text and ("if [" in text or "case " in text))
    if cat == "prose_zh":
        return len(CJK.findall(text)) > 100
    if cat == "code_zh_comments":
        return len(COMMENT.findall(text)) >= 2
    return True


def excluded_paths() -> set[str]:
    ex = set()
    for m in ("benchmarks/corpora/nll-v1/manifest.json", "benchmarks/corpora/nll-heldout-v1/manifest.json"):
        f = ROOT / m
        if f.is_file():
            for c in json.loads(f.read_text())["corpora"].values():
                for s in c.get("sources", []):
                    ex.add(Path(s).name if "*" in s else str(Path(s)))
    return ex


def ngrams(text: str) -> set[int]:
    w = text.split()
    return {hash(" ".join(w[i:i + NGRAM])) for i in range(0, max(len(w) - NGRAM + 1, 0))}


def bench_ngrams() -> set[int]:
    s: set[int] = set()
    for g in BENCH_TEXT_GLOBS:
        for f in sorted(glob.glob(str(ROOT / g))):
            s |= ngrams(Path(f).read_text(errors="ignore"))
    he = ROOT / "benchmarks/external/HumanEval.jsonl.gz"
    if he.is_file():
        for line in gzip.decompress(he.read_bytes()).decode().splitlines():
            d = json.loads(line)
            s |= ngrams(d["prompt"] + d["canonical_solution"] + d["test"])
    return s


def build(budget: int, out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    ex = excluded_paths()
    bench = bench_ngrams()
    man = {"set": "calib-v1", "split": "calibration", "ngram_check": NGRAM, "budget_chars": budget,
           "excluded_sources": len(ex), "categories": {}}
    for cat, pats in CATEGORIES.items():
        files = sorted({f for p in pats for f in glob.glob(p, recursive=True) if Path(f).is_file()})
        files = [f for f in files if f not in ex and Path(f).name not in ex]
        stride = max(1, len(files) // max(40, 6 * budget // MAX_FILE))
        parts, used, dropped, total = [], [], 0, 0
        for f in files[::stride]:
            t = read_text(Path(f))
            if not accept(cat, t):
                continue
            t = t[:MAX_FILE]
            if ngrams(t) & bench:
                dropped += 1
                continue
            parts.append(t)
            used.append({"path": f, "sha256": hashlib.sha256(Path(f).read_bytes()).hexdigest(), "chars": len(t)})
            total += len(t)
            if total >= budget:
                break
        text = "\n\n".join(parts)
        (out / f"{cat}.txt").write_text(text)
        man["categories"][cat] = {"chars": len(text), "n_sources": len(used), "contaminated_dropped": dropped,
                                  "sha256": hashlib.sha256(text.encode()).hexdigest(), "sources": used,
                                  "full_budget": total >= budget}
    zc = man["categories"]["code_zh_comments"]
    authored = "\n\n".join(CODE_ZH)
    if ngrams(authored) & bench:
        raise SystemExit("authored Chinese-comment code overlaps a benchmark: fix it")
    with open(out / "code_zh_comments.txt", "a") as fh:
        fh.write(("\n\n" if zc["chars"] else "") + authored)
    zc.update({"authored_snippets": len(CODE_ZH), "chars": zc["chars"] + len(authored),
               "sha256": hashlib.sha256((out / "code_zh_comments.txt").read_bytes()).hexdigest(),
               "note": "installed sources with Chinese comments are rare; authored snippets added"})
    instr = "\n\n".join(INSTR_ZH)
    if ngrams(instr) & bench:
        raise SystemExit("authored Chinese instructions overlap a benchmark: fix them")
    (out / "instr_zh.txt").write_text(instr)
    man["categories"]["instr_zh"] = {"chars": len(instr), "n_sources": len(INSTR_ZH), "authored": True,
                                     "sha256": hashlib.sha256(instr.encode()).hexdigest()}
    man["pending_generation"] = {
        "reasoning": "thinking traces of the base model on calibration prompts (instr_zh translated by the author "
                     "into en/it, plus code_* snippets as 'explain and fix' prompts); never DEV/held-out prompts",
        "reasoning_zh": "thinking traces on instr_zh",
        "tools": "agent-v1-style tool-call transcripts on calibration-only mini repositories (to be written; not the "
                 "12 held-out repositories)",
        "repo_multifile": "multi-file edits on the same calibration-only repositories",
    }
    (out / "manifest.json").write_text(json.dumps(man, indent=1, ensure_ascii=False))
    return man


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--budget", type=int, default=60000)
    ap.add_argument("--out", type=Path, default=ROOT / "phase4/corpora/calib-v1")
    a = ap.parse_args()
    m = build(a.budget, a.out)
    for c, v in m["categories"].items():
        print(f"{c:18s} {v['chars']:7d} chars  {v['n_sources']:4d} sources  dropped {v.get('contaminated_dropped', 0)}"
              f"{'' if v.get('full_budget', True) else '  BELOW BUDGET'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
