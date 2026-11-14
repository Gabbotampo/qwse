"""Chinese DEV sets for Phase 4, decision 3 (zh-dev-v1): 4 tests x 5 items, written for this project on
2026-11-14 by the AI assistant (Claude, Anthropic), not translated from any benchmark, and disjoint from the
calibration texts (instr_zh, code_zh_comments: checked by phase4/corpora/check_dev_disjoint.py).

  (a) zh_prose     - prose answer quality: rubric of key concepts + a Chinese-text group (15 consecutive CJK chars);
  (b) zh_comment   - code with Chinese comments: explain and fix, verified by execution (bugfix: the buggy code
                     quoted in the prompt must fail, the reference must pass);
  (c) zh_instr     - coding from Chinese instructions, verified by execution;
  (d) zh_reason    - reasoning over Chinese content: the last line must be "最终答案：<answer>".
Test (e), the overlap of the experts kept for zh with those used for it/en coding, is computed from the routing
capture and has no items.

Runner: scripts/run_zh_dev.sh (greedy; thinking off for a-c, on for d). DEV only: never used for a held-out claim.
"""

TASK_SET_VERSION = "zh-dev-v1"
CJK = r"[一-鿿]{15,}"
ONE_BLOCK = "先用中文简要说明问题的原因，然后给出一个包含完整修改后代码的代码块。"
ONLY_CODE = "只输出一个包含完整代码的代码块，不要输出其他内容。"
FINAL = "请写出推理过程，最后一行必须写成：最终答案：<答案>"

TASKS = []

# ============================================================================ (a) prose answer quality
for _id, _q, _rub in [
    ("zh_prose_tcp_handshake", "请解释 TCP 三次握手的过程，以及为什么需要三次而不是两次。",
     [[r"SYN"], [r"ACK"], [r"(序列号|序号|初始序列)"], [r"(历史|旧的|过期|失效|延迟).{0,20}(连接|报文|请求)|(双方|彼此|两端).{0,20}(确认|收发)"]]),
    ("zh_prose_process_thread", "请说明进程和线程的区别，并分别举一个适合使用它们的场景。",
     [[r"(地址空间|内存空间|独立.{0,6}(内存|资源))"], [r"共享"], [r"(开销|代价|成本|切换)"],
      [r"(调度|执行单元|CPU|处理器)"]]),
    ("zh_prose_db_index", "什么是数据库索引？它为什么能加快查询？使用索引又有哪些代价？",
     [[r"(B\+?\s*树|B-?tree|哈希|有序)"], [r"(全表扫描|扫描|查找次数|磁盘\s*I/?O|定位)"],
      [r"(写入|插入|更新|删除|维护).{0,20}(慢|开销|代价|成本|变慢)"], [r"(存储|磁盘|空间)"]]),
    ("zh_prose_https", "请解释 HTTPS 是如何保证通信安全的。",
     [[r"(TLS|SSL)"], [r"(证书|CA|证书颁发机构)"], [r"非对称"], [r"对称"], [r"(篡改|完整性|摘要|MAC|中间人)"]]),
    ("zh_prose_deadlock", "什么是死锁？请列出产生死锁的必要条件，并说明一种预防方法。",
     [[r"互斥"], [r"(请求.{0,3}保持|占有.{0,3}等待|持有.{0,3}等待|保持.{0,3}请求)"],
      [r"(不可剥夺|不可抢占|非抢占|不能被抢占|不可被剥夺)"], [r"(循环等待|环路等待|环形等待)"],
      [r"(顺序|超时|一次性|银行家)"]]),
]:
    TASKS.append({"id": _id, "lang": "zh", "kind": "rubric", "category": "zh_prose",
                  "prompt": _q + "请用中文回答。", "rubric": _rub + [[CJK]]})

# ============================================================================ (b) Chinese comments: explain and fix
TASKS.append({
    "id": "zh_comment_median", "lang": "python", "kind": "exec", "category": "bugfix", "subset": "zh_comment",
    "prompt": "下面的函数用来计算中位数，但对很多输入结果不对。请找出所有错误并修复，函数名保持为 `median`。"
              + ONE_BLOCK + "\n\n```python\ndef median(nums):\n    # 计算列表的中位数，列表为空时抛出 ValueError\n"
              "    if not nums:\n        raise ValueError(\"列表不能为空\")\n    n = len(nums)\n"
              "    mid = n // 2  # 中间位置\n    if n % 2 == 1:\n        return nums[mid]\n"
              "    # 偶数个元素时取中间两个数的平均值\n    return (nums[mid] + nums[mid + 1]) / 2\n```",
    "solution_file": "solution.py",
    "files": {"test_solution.py":
              "from solution import median\nsrc = [5, 1, 4]\nassert median(src) == 4, median(src)\n"
              "assert src == [5, 1, 4], 'input modified'\nassert median([7, 1, 3, 9]) == 5\n"
              "assert median([2]) == 2\nassert median([1.5, 0.5]) == 1.0\n"
              "try:\n    median([])\n    raise SystemExit('no ValueError')\nexcept ValueError:\n    pass\nprint('OK')\n"},
    "cmd": "python3 test_solution.py",
    "reference": "def median(nums):\n    if not nums:\n        raise ValueError('empty')\n    s = sorted(nums)\n"
                 "    n = len(s)\n    mid = n // 2\n    if n % 2 == 1:\n        return s[mid]\n"
                 "    return (s[mid - 1] + s[mid]) / 2\n",
})
TASKS.append({
    "id": "zh_comment_parse_kv", "lang": "python", "kind": "exec", "category": "bugfix", "subset": "zh_comment",
    "prompt": "下面的函数解析形如 `name = 张三; url=http://a.cn/?x=1` 的字符串，但有些输入会报错或结果不对。"
              "请修复它，函数名保持为 `parse_kv`。" + ONE_BLOCK +
              "\n\n```python\ndef parse_kv(text):\n    # 把 \"键=值\" 对按分号拆开，返回字典\n    result = {}\n"
              "    for part in text.split(\";\"):\n        key, value = part.split(\"=\")  # 拆分键和值\n"
              "        result[key] = value\n    # 注意：键和值两边的空格都要去掉，空的片段要跳过\n    return result\n```",
    "solution_file": "solution.py",
    "files": {"test_solution.py":
              "from solution import parse_kv\n"
              "assert parse_kv('name = 张三; url=http://a.cn/?x=1') == {'name': '张三', 'url': 'http://a.cn/?x=1'}\n"
              "assert parse_kv('a=1;') == {'a': '1'}\nassert parse_kv('') == {}\n"
              "assert parse_kv(' k =  v ;; j=2 ') == {'k': 'v', 'j': '2'}\nprint('OK')\n"},
    "cmd": "python3 test_solution.py",
    "reference": "def parse_kv(text):\n    result = {}\n    for part in text.split(';'):\n        if not part.strip():\n"
                 "            continue\n        key, value = part.split('=', 1)\n"
                 "        result[key.strip()] = value.strip()\n    return result\n",
})
TASKS.append({
    "id": "zh_comment_paginate", "lang": "python", "kind": "exec", "category": "bugfix", "subset": "zh_comment",
    "prompt": "下面的分页函数在用户反馈中经常漏掉或重复数据。请根据注释中的约定修复它，函数名保持为 `paginate`。"
              + ONE_BLOCK + "\n\n```python\ndef paginate(items, page, per_page):\n"
              "    # 页码从 1 开始；per_page 必须为正数，否则抛出 ValueError\n"
              "    # 页码超出范围时返回空列表，page 小于 1 时抛出 ValueError\n"
              "    start = page * per_page\n    end = start + per_page - 1\n    return items[start:end]\n```",
    "solution_file": "solution.py",
    "files": {"test_solution.py":
              "from solution import paginate\nxs = list(range(1, 11))\n"
              "assert paginate(xs, 1, 3) == [1, 2, 3]\nassert paginate(xs, 4, 3) == [10]\n"
              "assert paginate(xs, 5, 3) == []\nassert paginate(xs, 2, 5) == [6, 7, 8, 9, 10]\n"
              "for bad in [(0, 3), (1, 0), (-1, 2)]:\n    try:\n        paginate(xs, *bad)\n"
              "        raise SystemExit(f'no ValueError for {bad}')\n    except ValueError:\n        pass\nprint('OK')\n"},
    "cmd": "python3 test_solution.py",
    "reference": "def paginate(items, page, per_page):\n    if page < 1 or per_page <= 0:\n        raise ValueError('bad')\n"
                 "    start = (page - 1) * per_page\n    return items[start:start + per_page]\n",
})
TASKS.append({
    "id": "zh_comment_group_by", "lang": "javascript", "kind": "exec", "category": "bugfix", "subset": "zh_comment",
    "prompt": "下面的 JavaScript 函数按键分组，但每组只剩下最后一个元素。请修复它，保持 `groupBy` 的名字和导出方式。"
              + ONE_BLOCK + "\n\n```javascript\n// 按 keyFn 的返回值分组，返回 Map，组内保持原有顺序\n"
              "function groupBy(items, keyFn) {\n  const groups = new Map();\n  for (const item of items) {\n"
              "    const key = keyFn(item); // 计算分组键\n    groups.set(key, [item]);\n  }\n  return groups;\n}\n"
              "module.exports = { groupBy };\n```",
    "solution_file": "solution.cjs",
    "files": {"test.cjs":
              "const assert = require('node:assert/strict');\nconst { groupBy } = require('./solution.cjs');\n"
              "const g = groupBy([1, 2, 3, 4, 5, 6], (x) => x % 3);\n"
              "assert.deepEqual([...g.entries()], [[1, [1, 4]], [2, [2, 5]], [0, [3, 6]]]);\n"
              "assert.equal(groupBy([], (x) => x).size, 0);\n"
              "const w = groupBy(['苹果', '香蕉', '梨'], (s) => s.length);\n"
              "assert.deepEqual(w.get(2), ['苹果', '香蕉']);\nconsole.log('OK');\n"},
    "cmd": "node test.cjs",
    "reference": "function groupBy(items, keyFn) {\n  const groups = new Map();\n  for (const item of items) {\n"
                 "    const key = keyFn(item);\n    if (!groups.has(key)) groups.set(key, []);\n"
                 "    groups.get(key).push(item);\n  }\n  return groups;\n}\nmodule.exports = { groupBy };\n",
})
TASKS.append({
    "id": "zh_comment_reverse_c", "lang": "c", "kind": "exec", "category": "bugfix", "subset": "zh_comment",
    "prompt": "下面的 C 函数应该原地反转整数数组，但调用后数组完全没有变化。请修复它，保持函数签名不变。"
              + ONE_BLOCK + "\n\n```c\n#include <stddef.h>\n\n/* 原地反转数组 a 的前 n 个元素 */\n"
              "void reverse_ints(int *a, size_t n) {\n    for (size_t i = 0; i < n; i++) {   /* 遍历每个位置 */\n"
              "        int t = a[i];\n        a[i] = a[n - 1 - i];   /* 与对称位置交换 */\n        a[n - 1 - i] = t;\n"
              "    }\n}\n```",
    "solution_file": "solution.c",
    "files": {"test.c":
              "#include <assert.h>\n#include <stddef.h>\nvoid reverse_ints(int *a, size_t n);\nint main(void) {\n"
              "  int a[] = {1, 2, 3, 4, 5};\n  reverse_ints(a, 5);\n"
              "  assert(a[0] == 5 && a[1] == 4 && a[2] == 3 && a[3] == 2 && a[4] == 1);\n"
              "  int b[] = {7, 8};\n  reverse_ints(b, 2);\n  assert(b[0] == 8 && b[1] == 7);\n"
              "  int c[] = {9};\n  reverse_ints(c, 1);\n  assert(c[0] == 9);\n"
              "  int d[1] = {3};\n  reverse_ints(d, 0);\n  assert(d[0] == 3);\n  return 0;\n}\n"},
    "cmd": "gcc -std=c11 -O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all solution.c test.c -o t && ./t",
    "reference": "#include <stddef.h>\nvoid reverse_ints(int *a, size_t n) {\n    for (size_t i = 0; i < n / 2; i++) {\n"
                 "        int t = a[i];\n        a[i] = a[n - 1 - i];\n        a[n - 1 - i] = t;\n    }\n}\n",
})

# ============================================================================ (c) coding from Chinese instructions
TASKS.append({
    "id": "zh_instr_rle", "lang": "python", "kind": "exec", "category": "implement", "subset": "zh_instr",
    "prompt": "用 Python 实现两个函数：`rle_encode(s: str) -> str` 和 `rle_decode(s: str) -> str`。\n"
              "编码规则：把连续相同的字符写成“字符+次数”，例如 \"aaabcc\" 编码为 \"a3b1c2\"，\"你你好\" 编码为 \"你2好1\"。"
              "输入中不会出现数字。次数可能大于 9（例如 \"x\"*12 编码为 \"x12\"）。空字符串编码和解码都返回空字符串。"
              "`rle_decode` 是 `rle_encode` 的逆运算。" + ONLY_CODE,
    "solution_file": "solution.py",
    "files": {"test_solution.py":
              "from solution import rle_encode, rle_decode\nassert rle_encode('aaabcc') == 'a3b1c2'\n"
              "assert rle_encode('你你好') == '你2好1'\nassert rle_encode('x' * 12) == 'x12'\nassert rle_encode('') == ''\n"
              "assert rle_decode('a3b1c2') == 'aaabcc'\nassert rle_decode('x12y1') == 'x' * 12 + 'y'\n"
              "assert rle_decode('') == ''\nfor s in ['ab', 'zzzzzzzzzzzzzzzzzzzzq', '中中中文']:\n"
              "    assert rle_decode(rle_encode(s)) == s, s\nprint('OK')\n"},
    "cmd": "python3 test_solution.py",
    "reference": "import re\nfrom itertools import groupby\n\ndef rle_encode(s):\n"
                 "    return ''.join(f'{c}{len(list(g))}' for c, g in groupby(s))\n\ndef rle_decode(s):\n"
                 "    return ''.join(c * int(n) for c, n in re.findall(r'(\\D)(\\d+)', s))\n",
})
TASKS.append({
    "id": "zh_instr_split_amount", "lang": "python", "kind": "exec", "category": "implement", "subset": "zh_instr",
    "prompt": "用 Python 实现 `split_amount(total_cents: int, n: int) -> list[int]`：把以“分”为单位的总金额平均分给 n 个人。"
              "每人得到的金额都是整数分，任意两人相差不超过 1 分，多出来的余数从第一个人开始依次多分 1 分，"
              "返回长度为 n 的列表，总和必须等于 total_cents。n 小于 1 或 total_cents 为负数时抛出 ValueError。" + ONLY_CODE,
    "solution_file": "solution.py",
    "files": {"test_solution.py":
              "from solution import split_amount\nassert split_amount(1000, 3) == [334, 333, 333]\n"
              "assert split_amount(10, 4) == [3, 3, 2, 2]\nassert split_amount(0, 2) == [0, 0]\n"
              "assert split_amount(5, 1) == [5]\nassert sum(split_amount(99991, 7)) == 99991\n"
              "for bad in [(10, 0), (-1, 2)]:\n    try:\n        split_amount(*bad)\n"
              "        raise SystemExit(f'no ValueError for {bad}')\n    except ValueError:\n        pass\nprint('OK')\n"},
    "cmd": "python3 test_solution.py",
    "reference": "def split_amount(total_cents, n):\n    if n < 1 or total_cents < 0:\n        raise ValueError('bad')\n"
                 "    q, r = divmod(total_cents, n)\n    return [q + (1 if i < r else 0) for i in range(n)]\n",
})
TASKS.append({
    "id": "zh_instr_flatten", "lang": "python", "kind": "exec", "category": "implement", "subset": "zh_instr",
    "prompt": "请实现 Python 函数 `flatten(nested)`：把任意深度嵌套的列表展开成一维列表，保持元素原来的顺序。"
              "只展开 list，不要展开字符串、元组或字典。不能修改输入。嵌套深度可能超过 2000 层，"
              "所以不要使用递归。" + ONLY_CODE,
    "solution_file": "solution.py",
    "files": {"test_solution.py":
              "from solution import flatten\nsrc = [1, [2, [3, [4]], 5], [], 'ab', (6, 7), {'k': 1}]\n"
              "assert flatten(src) == [1, 2, 3, 4, 5, 'ab', (6, 7), {'k': 1}]\n"
              "assert src[1] == [2, [3, [4]], 5], 'input modified'\nassert flatten([]) == []\n"
              "deep = x = []\nfor i in range(3000):\n    y = [i]\n    x.append(y)\n    x = y\n"
              "assert flatten(deep) == list(range(3000))\nprint('OK')\n"},
    "cmd": "python3 test_solution.py",
    "reference": "def flatten(nested):\n    out, stack = [], [iter(nested)]\n    while stack:\n"
                 "        for x in stack[-1]:\n            if isinstance(x, list):\n                stack.append(iter(x))\n"
                 "                break\n            out.append(x)\n        else:\n            stack.pop()\n    return out\n",
})
TASKS.append({
    "id": "zh_instr_parse_query", "lang": "javascript", "kind": "exec", "category": "implement", "subset": "zh_instr",
    "prompt": "用 JavaScript（CommonJS）实现并导出 `parseQuery(qs)`：解析 URL 查询字符串，返回普通对象。要求：\n"
              "1. 开头的 `?` 可有可无；\n2. 键和值都要做 URL 解码，`+` 表示空格；\n"
              "3. 只出现一次的键，值是字符串；重复出现的键，值是按出现顺序排列的字符串数组；\n"
              "4. 没有 `=` 的键，值是空字符串；空的片段（例如 `&&`）忽略。\n"
              "用 `module.exports = { parseQuery };` 导出。" + ONLY_CODE,
    "solution_file": "solution.cjs",
    "files": {"test.cjs":
              "const assert = require('node:assert/strict');\nconst { parseQuery } = require('./solution.cjs');\n"
              "assert.deepEqual(parseQuery('?a=1&b=2&a=3'), { a: ['1', '3'], b: '2' });\n"
              "assert.deepEqual(parseQuery('q=hello+world&city=%E5%8C%97%E4%BA%AC'), { q: 'hello world', city: '北京' });\n"
              "assert.deepEqual(parseQuery('flag&&x=&y=a%3Db'), { flag: '', x: '', y: 'a=b' });\n"
              "assert.deepEqual(parseQuery(''), {});\nassert.deepEqual(parseQuery('?'), {});\nconsole.log('OK');\n"},
    "cmd": "node test.cjs",
    "reference": "function parseQuery(qs) {\n  const out = {};\n  const dec = (s) => decodeURIComponent(s.replace(/\\+/g, ' '));\n"
                 "  for (const part of qs.replace(/^\\?/, '').split('&')) {\n    if (!part) continue;\n"
                 "    const i = part.indexOf('=');\n    const k = dec(i < 0 ? part : part.slice(0, i));\n"
                 "    const v = i < 0 ? '' : dec(part.slice(i + 1));\n"
                 "    if (!(k in out)) out[k] = v;\n    else if (Array.isArray(out[k])) out[k].push(v);\n"
                 "    else out[k] = [out[k], v];\n  }\n  return out;\n}\nmodule.exports = { parseQuery };\n",
})
TASKS.append({
    "id": "zh_instr_cn_id_checksum", "lang": "python", "kind": "exec", "category": "implement", "subset": "zh_instr",
    "prompt": "用 Python 实现 `is_valid_cn_id(s: str) -> bool`，校验 18 位居民身份证号码的格式和校验码（不校验出生日期）。规则：\n"
              "1. 长度为 18，前 17 位是数字，最后一位是数字或大写字母 X（小写 x 也接受）；\n"
              "2. 前 17 位分别乘以权重 7 9 10 5 8 4 2 1 6 3 7 9 10 5 8 4 2，求和后对 11 取余；\n"
              "3. 余数 0 到 10 对应的校验码依次为 1 0 X 9 8 7 6 5 4 3 2；\n4. 最后一位等于校验码时返回 True，否则返回 False。\n"
              "输入不是字符串时返回 False。" + ONLY_CODE,
    "solution_file": "solution.py",
    "files": {"test_solution.py":
              "from solution import is_valid_cn_id\nassert is_valid_cn_id('11010519491231002X')\n"
              "assert is_valid_cn_id('11010519491231002x')\nassert is_valid_cn_id('440524188001010014')\n"
              "assert not is_valid_cn_id('440524188001010015')\nassert not is_valid_cn_id('11010519491231002')\n"
              "assert not is_valid_cn_id('1101051949123100XX')\nassert not is_valid_cn_id(110105194912310021)\n"
              "assert not is_valid_cn_id('')\nprint('OK')\n"},
    "cmd": "python3 test_solution.py",
    "reference": "W = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]\nC = '10X98765432'\n\n"
                 "def is_valid_cn_id(s):\n    if not isinstance(s, str) or len(s) != 18 or not s[:17].isdigit():\n"
                 "        return False\n    if not (s[17].isdigit() or s[17] in 'Xx'):\n        return False\n"
                 "    return C[sum(int(d) * w for d, w in zip(s, W)) % 11] == s[17].upper()\n",
})

# ============================================================================ (d) reasoning over Chinese content
for _id, _q, _ans in [
    ("zh_reason_pipes", "一个水池有甲、乙两根进水管。只开甲管 6 小时可以注满，只开乙管 9 小时可以注满。"
                        "两根管同时打开，注满水池需要多少分钟？", "216"),
    ("zh_reason_price", "某商品先涨价 20%，后来又降价 20%，现在的售价是 480 元。这件商品原来的售价是多少元？", "500"),
    ("zh_reason_liars", "甲、乙、丙三人中有人说真话，有人说谎。甲说：“乙在说谎。”乙说：“丙在说谎。”"
                        "丙说：“甲和乙都在说谎。”请问三人中谁说的是真话？（只有一种情况与所有陈述一致）", "乙"),
    ("zh_reason_sequence", "数列 2, 6, 12, 20, 30, …… 按同样的规律继续，第 20 项是多少？", "420"),
    ("zh_reason_cages", "笼子里有若干只鸡和兔，一共有 50 个头、140 只脚。兔子有多少只？", "20"),
]:
    TASKS.append({"id": _id, "lang": "zh", "kind": "rubric", "category": "zh_reason", "prompt": _q + FINAL,
                  "rubric": [[rf"最终答案\s*[:：]\s*\**\s*{_ans}(?![0-9])"]], "answer": _ans})

for _t in TASKS:
    _t.setdefault("subset", _t["category"])
assert len(TASKS) == 20 and all(sum(t["subset"] == s for t in TASKS) == 5
                                for s in ("zh_prose", "zh_comment", "zh_instr", "zh_reason"))

# Rubric controls: each reference answer (written with the items) must pass its rubric; the same content in English
# must fail the Chinese-text group, and a wrong final answer must fail.
REFERENCE_ANSWERS = {
    "zh_prose_tcp_handshake":
        "第一次握手时客户端发送 SYN 报文并带上自己的初始序列号；第二次握手时服务器回复 SYN+ACK，确认客户端的序号并给出"
        "自己的初始序列号；第三次握手时客户端再发送 ACK 确认服务器的序号。需要三次是为了让双方都确认对方能够正常收发，"
        "并防止已经失效的历史连接请求突然到达服务器而建立错误的连接。",
    "zh_prose_process_thread":
        "进程是资源分配的基本单位，拥有独立的地址空间；线程是 CPU 调度的基本单位，同一进程内的线程共享内存和文件等资源。"
        "因此线程的创建和切换开销比进程小。需要隔离和稳定性的服务适合用多进程，计算任务在同一数据上并行时适合用多线程。",
    "zh_prose_db_index":
        "数据库索引是一种额外的有序数据结构，常见的是 B+ 树，也有哈希索引。查询时可以通过索引快速定位数据，避免全表扫描，"
        "减少磁盘 I/O。代价是索引需要占用额外的存储空间，并且每次插入、更新和删除数据时都要维护索引，写入会变慢。",
    "zh_prose_https":
        "HTTPS 在 HTTP 下面加了一层 TLS。握手时服务器发送由 CA 签发的证书，客户端验证证书来确认服务器身份，防止中间人攻击；"
        "双方用非对称加密协商出会话密钥，之后用对称加密传输数据，并用消息认证码保证数据不被篡改。",
    "zh_prose_deadlock":
        "死锁是指两个或多个线程互相等待对方持有的资源，导致都无法继续执行。必要条件有四个：互斥、请求与保持、不可剥夺和循环等待。"
        "预防方法之一是规定所有线程按照固定的顺序申请锁，从而破坏循环等待条件。",
    "zh_reason_pipes": "甲每小时注满六分之一，乙每小时注满九分之一，合起来每小时注满十八分之五，需要 3.6 小时。\n最终答案：216",
    "zh_reason_price": "设原价为 x，则 x×1.2×0.8=480，x=500。\n最终答案：500",
    "zh_reason_liars": "如果乙说真话，则丙说谎，丙的话为假，与乙说真话一致；甲说乙说谎，所以甲说谎。\n最终答案：乙",
    "zh_reason_sequence": "第 n 项是 n×(n+1)，所以第 20 项是 20×21。\n最终答案：420",
    "zh_reason_cages": "假设全是鸡，有 100 只脚，少 40 只，每只兔多 2 只脚，兔子有 20 只。\n最终答案：20",
}


def rubric_self_test(score_rubric) -> bool:
    ok = True
    for t in TASKS:
        if t["kind"] != "rubric":
            continue
        good = score_rubric(t, REFERENCE_ANSWERS[t["id"]])["passed"]
        if t["category"] == "zh_prose":
            bad_text = "An English answer about SYN ACK TLS CA mutual exclusion B+ tree with no Chinese at all."
        else:
            bad_text = REFERENCE_ANSWERS[t["id"]].rsplit("最终答案", 1)[0] + "最终答案：" + t["answer"] + "1"
        bad = score_rubric(t, bad_text)["passed"]
        ok &= good and not bad
        print(f"{'PASS' if good and not bad else 'FAIL'} rubric {t['id']} (reference {good}, control {bad})")
    return ok
