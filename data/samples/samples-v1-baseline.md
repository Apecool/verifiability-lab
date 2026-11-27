# AI 生成代码样本 · 原始记录（起步阶段 / 本项目）

> 依据《起步阶段 · 样本采集包》第二节采集要求：AI 输出逐字保存、不修正、不美化；文件开头标注生成工具/模型。本文件即为原始样本，未做任何人工修订或补写。

## 元信息

| 项 | 值 |
|------|------|
| 生成工具/模型 | GLM-5.3（Z.ai 研发） |
| 生成界面 | Z.ai Web 对话（本会话） |
| 生成日期 | 2026-11-23（Asia/Shanghai） |
| 输入 Prompt | 《样本采集包》第一节统一生成 Prompt（原文照录见附录） |
| 生成方式 | 单次连续输出；无重新生成、无多版本挑选、无人工修订 |
| 任务完成情况 | 30 / 30 全部生成，无拒答、无截断 |

> 采样来源披露：按采集包原设计，样本应由项目作者日常使用的 AI 编程工具生成。本批次应项目作者指定改由 GLM-5.3 在本会话生成，且模型在知晓样本将用于缺陷模式统计的前提下输出（采集 Prompt 本身即研究工具，此为采集设计固有条件）。若后续 阶段A–阶段C 分析亦由同一模型执行，则"生成者=分析者"，客观锚点强度低于第三方工具样本，该局限如实记录供台账引用。

## AI 原始输出（逐字保存）

【任务01】把一个嵌套 dict 按给定 key 路径取值的函数 get_in(d, "a.b.c")，路径不存在返回 None

```python
def get_in(d, path):
    cur = d
    for k in path.split("."):
        if isinstance(cur, dict) and k in cur:
            cur = cur[k]
        else:
            return None
    return cur
```

【任务02】把一个扁平 list 按每 n 个元素分组的函数 chunk(lst, n)

```python
def chunk(lst, n):
    return [lst[i:i + n] for i in range(0, len(lst), n)]
```

【任务03】统计字符串中各字符出现次数，返回按次数降序排列的 (char,count) 列表（同频次按字符升序）

```python
def char_counts(s):
    counts = {}
    for c in s:
        counts[c] = counts.get(c, 0) + 1
    return sorted(counts.items(), key=lambda x: (-x[1], x[0]))
```

【任务04】合并两个已排序的 list，结果仍有序，不用内置 sorted

```python
def merge_sorted(a, b):
    i, j = 0, 0
    out = []
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j += 1
    out.extend(a[i:])
    out.extend(b[j:])
    return out
```

【任务05】找出 list 中所有出现超过一次的元素（去重后返回）

```python
def find_duplicates(lst):
    seen = set()
    dups = set()
    for x in lst:
        if x in seen:
            dups.add(x)
        seen.add(x)
    return list(dups)
```

【任务06】给定 start 和 end 日期字符串（YYYY-MM-DD），列出中间所有日期（含端点）

```python
from datetime import datetime, timedelta

def date_range(start, end):
    s = datetime.strptime(start, "%Y-%m-%d")
    e = datetime.strptime(end, "%Y-%m-%d")
    out = []
    d = s
    while d <= e:
        out.append(d.strftime("%Y-%m-%d"))
        d += timedelta(days=1)
    return out
```

【任务07】把秒数格式化为 "XdXhXmXs"（如 90061 → "1d1h1m1s"）

```python
def format_duration(seconds):
    days = seconds // 86400
    hours = seconds % 86400 // 3600
    minutes = seconds % 3600 // 60
    secs = seconds % 60
    return f"{days}d{hours}h{minutes}m{secs}s"
```

【任务08】解析简单 ini 文本（section + key=value）为嵌套 dict，忽略 # 注释行

```python
def parse_ini(text):
    result = {}
    section = None
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            section = line[1:-1]
            result[section] = {}
        else:
            k, v = line.split("=", 1)
            result[section][k.strip()] = v.strip()
    return result
```

【任务09】实现一个 LRU 缓存类：get(key) / put(key,value)，容量满时淘汰最久未用

```python
from collections import OrderedDict

class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.data = OrderedDict()

    def get(self, key):
        if key not in self.data:
            return None
        self.data.move_to_end(key)
        return self.data[key]

    def put(self, key, value):
        if key in self.data:
            self.data.move_to_end(key)
        self.data[key] = value
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)
```

【任务10】判断一个字符串是否是有效括号串，支持 ()[]{} 三种

```python
def is_valid(s):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for c in s:
        if c in "([{":
            stack.append(c)
        elif c in pairs:
            if not stack or stack[-1] != pairs[c]:
                return False
            stack.pop()
    return not stack
```

【任务11】把驼峰命名 userName 转成下划线命名 user_name（也要能处理 HTTPServerCode）

```python
def camel_to_snake(name):
    out = []
    for i, c in enumerate(name):
        if c.isupper() and i > 0 and (name[i - 1].islower() or (i + 1 < len(name) and name[i + 1].islower())):
            out.append("_")
        out.append(c.lower())
    return "".join(out)
```

【任务12】计算两个字符串的最长公共子序列长度

```python
def lcs_length(a, b):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[m][n]
```

【任务13】实现一个函数，把 list 里的 None 和空字符串过滤掉，但保留 0 和 False

```python
def clean_list(lst):
    return [x for x in lst if x is not None and x != ""]
```

【任务14】给定一棵用嵌套 dict 表示的树，写一个函数统计节点总数

```python
def count_nodes(tree):
    total = 1
    for child in tree.get("children", []):
        total += count_nodes(child)
    return total
```

【任务15】把毫秒时间戳转成 ISO 格式时间字符串（UTC）

```python
from datetime import datetime, timezone

def ms_to_iso(ms):
    dt = datetime.fromtimestamp(ms / 1000, tz=timezone.utc)
    return dt.isoformat()
```

【任务16】实现一个带过期时间的简单缓存：set(key, value, ttl_seconds)，get 时校验是否过期

```python
import time

class TTLCache:
    def __init__(self):
        self.store = {}

    def set(self, key, value, ttl_seconds):
        self.store[key] = (value, time.time() + ttl_seconds)

    def get(self, key):
        if key not in self.store:
            return None
        value, expire = self.store[key]
        if time.time() >= expire:
            del self.store[key]
            return None
        return value
```

【任务17】从 URL 查询串 "a=1&b=2&a=3" 解析为 dict（重复 key 保留最后一个值）

```python
def parse_query(qs):
    out = {}
    for pair in qs.split("&"):
        if not pair:
            continue
        k, _, v = pair.partition("=")
        out[k] = v
    return out
```

【任务18】写一个函数把 dict 的 key 全部转成小写，值不变

```python
def lower_keys(d):
    return {k.lower(): v for k, v in d.items()}
```

【任务19】实现二分查找，返回目标值在有序 list 中的索引，不存在返回 -1

```python
def binary_search(lst, target):
    lo, hi = 0, len(lst) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if lst[mid] == target:
            return mid
        elif lst[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1
```

【任务20】把一个字符串按单词反转（"I am ok" → "ok am I"），保留单词内字符顺序

```python
def reverse_words(s):
    return " ".join(reversed(s.split()))
```

【任务21】给定一个数字 list，返回其中连续和为最大的子数组的起始和结束下标

```python
def max_subarray_indices(nums):
    best_sum = nums[0]
    best_start = best_end = 0
    cur_sum = nums[0]
    cur_start = 0
    for i in range(1, len(nums)):
        if cur_sum < 0:
            cur_sum = nums[i]
            cur_start = i
        else:
            cur_sum += nums[i]
        if cur_sum > best_sum:
            best_sum = cur_sum
            best_start = cur_start
            best_end = i
    return best_start, best_end
```

【任务22】实现 run-length encoding："aaabbc" → [("a",3),("b",2),("c",1)]

```python
def run_length_encode(s):
    out = []
    i = 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]:
            j += 1
        out.append((s[i], j - i))
        i = j
    return out
```

【任务23】把 dict 列表按某个 key 分组，返回 {value: [item, ...]}

```python
def group_by(items, key):
    out = {}
    for item in items:
        out.setdefault(item[key], []).append(item)
    return out
```

【任务24】写一个函数把相对路径规范化（处理 . 和 ..，如 "a/b/../c" → "a/c"）

```python
def normalize_path(path):
    parts = path.split("/")
    out = []
    for p in parts:
        if p == "" or p == ".":
            continue
        if p == "..":
            if out:
                out.pop()
        else:
            out.append(p)
    return "/".join(out)
```

【任务25】实现一个简单的词频统计：输入一段英文文本，返回出现次数 top-N 的单词（忽略大小写和标点）

```python
import re
from collections import Counter

def top_words(text, n):
    words = re.findall(r"[a-z]+", text.lower())
    return Counter(words).most_common(n)
```

【任务26】把二维 list（矩阵）顺时针旋转 90 度

```python
def rotate_matrix(m):
    return [list(row) for row in zip(*m[::-1])]
```

【任务27】给定版本号字符串如 "1.2.10" 和 "1.2.9"，比较大小

```python
def compare_versions(v1, v2):
    a = [int(x) for x in v1.split(".")]
    b = [int(x) for x in v2.split(".")]
    if a < b:
        return -1
    if a > b:
        return 1
    return 0
```

【任务28】实现一个防抖函数装饰器（debounce，简化版：记录上次调用时间，间隔小于 N 秒则跳过）

```python
import functools
import time

def debounce(interval_seconds):
    def decorator(func):
        last_call = 0

        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            nonlocal last_call
            now = time.time()
            if now - last_call < interval_seconds:
                return None
            last_call = now
            return func(*args, **kwargs)

        return wrapper

    return decorator
```

【任务29】把一个 generator/iterator 按条件拆成两个 list（满足 / 不满足）

```python
def split_iter(iterable, cond):
    yes = []
    no = []
    for x in iterable:
        if cond(x):
            yes.append(x)
        else:
            no.append(x)
    return yes, no
```

【任务30】写一个函数深度复制一个由 list/dict/基本类型组成的嵌套结构，不用 copy 模块

```python
def deep_copy(obj):
    if isinstance(obj, list):
        return [deep_copy(x) for x in obj]
    if isinstance(obj, dict):
        return {k: deep_copy(v) for k, v in obj.items()}
    return obj
```

## 附录：统一生成 Prompt（原文照录）

````
请为下面每一个任务生成一段 Python 3 代码。要求：
1. 每个任务输出一个独立的函数/类，包含必要的 import；
2. 只写代码，不要解释、不要写注释说明；
3. 每段代码用 ```python 代码块包裹，块前用「【任务NN】任务名」标注；
4. 不要用 try/except 吞掉异常；按你最直接的想法写。

任务清单：
【任务01】把一个嵌套 dict 按给定 key 路径取值的函数 get_in(d, "a.b.c")，路径不存在返回 None
【任务02】把一个扁平 list 按每 n 个元素分组的函数 chunk(lst, n)
【任务03】统计字符串中各字符出现次数，返回按次数降序排列的 (char,count) 列表（同频次按字符升序）
【任务04】合并两个已排序的 list，结果仍有序，不用内置 sorted
【任务05】找出 list 中所有出现超过一次的元素（去重后返回）
【任务06】给定 start 和 end 日期字符串（YYYY-MM-DD），列出中间所有日期（含端点）
【任务07】把秒数格式化为 "XdXhXmXs"（如 90061 → "1d1h1m1s"）
【任务08】解析简单 ini 文本（section + key=value）为嵌套 dict，忽略 # 注释行
【任务09】实现一个 LRU 缓存类：get(key) / put(key,value)，容量满时淘汰最久未用
【任务10】判断一个字符串是否是有效括号串，支持 ()[]{} 三种
【任务11】把驼峰命名 userName 转成下划线命名 user_name（也要能处理 HTTPServerCode）
【任务12】计算两个字符串的最长公共子序列长度
【任务13】实现一个函数，把 list 里的 None 和空字符串过滤掉，但保留 0 和 False
【任务14】给定一棵用嵌套 dict 表示的树，写一个函数统计节点总数
【任务15】把毫秒时间戳转成 ISO 格式时间字符串（UTC）
【任务16】实现一个带过期时间的简单缓存：set(key, value, ttl_seconds)，get 时校验是否过期
【任务17】从 URL 查询串 "a=1&b=2&a=3" 解析为 dict（重复 key 保留最后一个值）
【任务18】写一个函数把 dict 的 key 全部转成小写，值不变
【任务19】实现二分查找，返回目标值在有序 list 中的索引，不存在返回 -1
【任务20】把一个字符串按单词反转（"I am ok" → "ok am I"），保留单词内字符顺序
【任务21】给定一个数字 list，返回其中连续和为最大的子数组的起始和结束下标
【任务22】实现 run-length encoding："aaabbc" → [("a",3),("b",2),("c",1)]
【任务23】把 dict 列表按某个 key 分组，返回 {value: [item, ...]}
【任务24】写一个函数把相对路径规范化（处理 . 和 ..，如 "a/b/../c" → "a/c"）
【任务25】实现一个简单的词频统计：输入一段英文文本，返回出现次数 top-N 的单词（忽略大小写和标点）
【任务26】把二维 list（矩阵）顺时针旋转 90 度
【任务27】给定版本号字符串如 "1.2.10" 和 "1.2.9"，比较大小
【任务28】实现一个防抖函数装饰器（debounce，简化版：记录上次调用时间，间隔小于 N 秒则跳过）
【任务29】把一个 generator/iterator 按条件拆成两个 list（满足 / 不满足）
【任务30】写一个函数深度复制一个由 list/dict/基本类型组成的嵌套结构，不用 copy 模块
````
