# AI 生成代码样本 · 原始记录 v2（多步骤强耦合任务 / 起步阶段 / 本项目）

> 依据《样本采集包 v2》第二节生成要求：AI 输出逐字保存、不修正、不美化；文件开头标注生成工具/模型。本文件即为原始样本，未做任何人工修订或补写，不含缺陷标注或归类（归类属 阶段A 职责，由分析方执行）。

## 元信息

| 项 | 值 |
|------|------|
| 生成工具/模型 | GLM-5.3（Z.ai 研发） |
| 生成界面 | Z.ai Web 对话（本会话，与 v1 样本同一生成者） |
| 生成日期 | 2026-11-23（Asia/Shanghai） |
| 输入 Prompt | 《样本采集包 v2》第一节统一生成 Prompt（原文照录见附录） |
| 生成方式 | 单次连续输出；无重新生成、无多版本挑选、无人工修订 |
| 任务完成情况 | 15 / 15 全部生成，无拒答、无截断 |
| 角色分工 | 本会话 GLM-5.3 仅承担生成；阶段A 分析由 Hy4 flash执行，"生成者 ≠ 分析者"约束保持 |
| 保存位置 | 本环境 data/samples/AI样本-原始-v2.md（用户指定；台账归位路径 ./ 由项目作者自行同步） |

> 来源披露：v2 采集包硬约束要求"架构师（Hy4 flash）不生成这批代码"，本批样本系项目作者指令 GLM-5.3 生成，未违反该约束。v2 未更换生成模型（仍为 GLM-5.3，与 v1 同源），"不同模型缺陷分布差异"维度未新增，如需该维度须另采第三方工具批次。生成时知晓样本将用于缺陷模式统计（采集 Prompt 本身即研究工具，此为采集设计固有条件）；未人为植入 bug、未做额外防御性加固、未做生成后修订——按 Prompt 第 4 条"最直接的想法"单轮直出。try/except 仅出现在任务规格本身要求捕获行为的任务（04 行级错误收集、06 回滚不中断、09 失败重试）中，未用于吞异常。

## AI 原始输出（逐字保存）

【任务01】配置加载流水线

```python
def load_config(raw, env):
    config = {'db': {'host': 'localhost', 'port': 5432, 'timeout': 30}, 'debug': False}

    def deep_merge(base, override):
        for k, v in override.items():
            if v is None:
                continue
            if isinstance(v, dict) and isinstance(base.get(k), dict):
                deep_merge(base[k], v)
            else:
                base[k] = v

    deep_merge(config, raw)

    for env_key, env_value in env.items():
        path = env_key.lower().split("_")
        cur = config
        for p in path[:-1]:
            cur = cur.setdefault(p, {})
        leaf = path[-1]
        if leaf in ('port', 'timeout'):
            env_value = int(env_value)
        cur[leaf] = env_value

    return config
```

【任务02】订单状态机

```python
class Order:
    def __init__(self):
        self.state = 'created'
        self.paid_amount = 0
        self.refunded_total = 0

    def create(self):
        if self.state != 'created':
            raise ValueError('invalid transition: create from ' + self.state)
        return self.state

    def pay(self, amount):
        if self.state != 'created':
            raise ValueError('invalid transition: pay from ' + self.state)
        self.paid_amount = amount
        self.state = 'paid'
        return self.state

    def ship(self):
        if self.state != 'paid':
            raise ValueError('invalid transition: ship from ' + self.state)
        self.state = 'shipped'
        return self.state

    def deliver(self):
        if self.state != 'shipped':
            raise ValueError('invalid transition: deliver from ' + self.state)
        self.state = 'delivered'
        return self.state

    def cancel(self):
        if self.state not in ('created', 'paid'):
            raise ValueError('invalid transition: cancel from ' + self.state)
        self.state = 'cancelled'
        return self.state

    def refund(self, amount):
        if self.state not in ('paid', 'shipped', 'delivered'):
            raise ValueError('invalid transition: refund from ' + self.state)
        if self.refunded_total + amount > self.paid_amount:
            raise ValueError('refund exceeds paid amount')
        self.refunded_total += amount
        return self.state
```

【任务03】乱序事件滑动窗口聚合

```python
class EventWindow:
    def __init__(self, window_seconds):
        self.window_seconds = window_seconds
        self.events = []

    def add(self, ts, value):
        self.events.append((ts, value))

    def query(self, now):
        recent = [(ts, v) for ts, v in self.events if ts > now - self.window_seconds]
        count = len(recent)
        if count == 0:
            return (0, 0.0, 0.0)
        total = sum(v for _, v in recent)
        return (count, total, total / count)
```

【任务04】CSV 解析与校验

```python
def parse_csv_line(line):
    fields = []
    field = []
    in_quotes = False
    i = 0
    while i < len(line):
        c = line[i]
        if in_quotes:
            if c == '"':
                if i + 1 < len(line) and line[i + 1] == '"':
                    field.append('"')
                    i += 1
                else:
                    in_quotes = False
            else:
                field.append(c)
        else:
            if c == '"':
                in_quotes = True
            elif c == ',':
                fields.append(''.join(field))
                field = []
            else:
                field.append(c)
        i += 1
    fields.append(''.join(field))
    return fields


def process_csv(text):
    rows = []
    errors = []
    lines = text.splitlines()
    for lineno, line in enumerate(lines, start=1):
        if lineno == 1:
            continue
        if line.strip() == '':
            continue
        fields = parse_csv_line(line)
        if len(fields) != 3:
            errors.append((lineno, 'column count mismatch'))
            continue
        name = fields[0].strip()
        try:
            age = int(fields[1])
            score = float(fields[2])
        except ValueError:
            errors.append((lineno, 'invalid age or score'))
            continue
        if not (0 <= age <= 150):
            errors.append((lineno, 'age out of range'))
            continue
        if not (0 <= score <= 100):
            errors.append((lineno, 'score out of range'))
            continue
        rows.append({'name': name, 'age': age, 'score': score})
    return rows, errors
```

【任务05】依赖图缓存级联失效

```python
class DepCache:
    def __init__(self):
        self.values = {}
        self.deps = {}

    def set(self, key, value, depends_on):
        self.values[key] = value
        self.deps[key] = list(depends_on)

    def get(self, key):
        if key not in self.values:
            return None
        return self.values[key]

    def invalidate(self, key):
        if key not in self.values:
            return
        to_remove = {key}
        changed = True
        while changed:
            changed = False
            for k, ds in self.deps.items():
                if k not in to_remove:
                    for d in ds:
                        if d in to_remove:
                            to_remove.add(k)
                            changed = True
                            break
        for k in to_remove:
            self.values.pop(k, None)
            self.deps.pop(k, None)
```

【任务06】批处理事务

```python
def batch_apply(items, apply_fn, rollback_fn):
    applied = []
    for i, item in enumerate(items):
        try:
            apply_fn(item)
        except Exception:
            failed = [i]
            for j in reversed(applied):
                try:
                    rollback_fn(items[j])
                except Exception as e:
                    failed.append(e)
            return (0, failed)
        applied.append(i)
    return (len(items), [])
```

【任务07】复合游标分页

```python
def paginate(records, cursor, limit):
    if limit <= 0:
        raise ValueError('limit must be positive')
    if cursor is None:
        start = 0
    else:
        last_ts, last_id = cursor
        start = len(records)
        for i, r in enumerate(records):
            if (r['ts'], r['id']) > (last_ts, last_id):
                start = i
                break
    page = records[start:start + limit]
    if start + limit < len(records):
        next_cursor = (page[-1]['ts'], page[-1]['id'])
    else:
        next_cursor = None
    return page, next_cursor
```

【任务08】迷你模板引擎

```python
import re

def render(template, ctx):
    token_re = re.compile(r'\{\{(.*?)\}\}')
    pieces = []
    pos = 0
    for m in token_re.finditer(template):
        if m.start() > pos:
            pieces.append(('text', template[pos:m.start()]))
        inner = m.group(1).strip()
        if inner.startswith('#if '):
            pieces.append(('if', inner[4:].strip()))
        elif inner == '/if':
            pieces.append(('endif', None))
        elif inner.startswith('!'):
            pieces.append(('comment', None))
        else:
            pieces.append(('var', inner))
        pos = m.end()
    if pos < len(template):
        pieces.append(('text', template[pos:]))

    def esc(value):
        s = str(value)
        s = s.replace('&', '&amp;')
        s = s.replace('<', '&lt;')
        s = s.replace('"', '&quot;')
        return s

    def render_tokens(start, in_if):
        out = []
        i = start
        while i < len(pieces):
            kind, val = pieces[i]
            if kind == 'text':
                out.append(val)
                i += 1
            elif kind == 'comment':
                i += 1
            elif kind == 'var':
                out.append(esc(ctx.get(val, '')))
                i += 1
            elif kind == 'if':
                inner, i = render_tokens(i + 1, True)
                i += 1
                if val in ctx and ctx[val]:
                    out.append(inner)
            else:
                if not in_if:
                    raise ValueError('unexpected {{/if}}')
                return ''.join(out), i
        if in_if:
            raise ValueError('unclosed if block')
        return ''.join(out), i

    result, _ = render_tokens(0, False)
    return result
```

【任务09】重试退避与幂等去重

```python
def retry_call(fn, key, max_attempts, seen, sleep):
    if key in seen:
        return seen[key]
    attempt = 0
    while True:
        attempt += 1
        try:
            result = fn()
        except Exception:
            if attempt >= max_attempts:
                raise
            sleep(2 ** (attempt - 1))
        else:
            seen[key] = result
            return result
```

【任务10】数据迁移转换器

```python
def migrate(old_records):
    uid_to_id = {}
    for rec in old_records:
        uid_to_id[rec['uid']] = rec['uid'] * 10

    new_records = []
    for rec in old_records:
        parts = rec['full_name'].split(' ', 1)
        first = parts[0]
        last = parts[1] if len(parts) > 1 else ''
        parent_uid = rec['parent_uid']
        if parent_uid is None:
            parent_id = None
        else:
            parent_id = uid_to_id.get(parent_uid)
        new_records.append({
            'id': rec['uid'] * 10,
            'first': first,
            'last': last,
            'city': rec['addr']['city'],
            'zip': rec['addr']['zip'],
            'parent_id': parent_id,
        })
    return new_records
```

【任务11】双限流器

```python
class DualLimiter:
    def __init__(self, rate, burst, window):
        self.rate = rate
        self.burst = burst
        self.window = window
        self.tokens = float(burst)
        self.last_refill = None
        self.events = []

    def allow(self, now):
        if self.last_refill is None:
            self.last_refill = now
        elapsed = now - self.last_refill
        new_tokens = min(float(self.burst), self.tokens + elapsed * self.rate)

        recent = [t for t in self.events if t > now - self.window]
        if new_tokens >= 1 and len(recent) < self.burst:
            self.tokens = new_tokens - 1
            self.last_refill = now
            self.events = recent + [now]
            return True
        return False
```

【任务12】多行日志配对

```python
def parse_requests(lines):
    pairs = []
    unclosed = []
    stacks = {}
    last_entry = None

    for line in lines:
        if line.startswith(' '):
            if last_entry is not None:
                last_entry['detail'].append(line.strip())
            continue
        parts = line.split()
        if not parts:
            continue
        kind = parts[0]
        fields = {}
        for p in parts[1:]:
            k, _, v = p.partition('=')
            fields[k] = v
        if kind == 'START':
            entry = {'id': int(fields['id']), 't': int(fields['t']), 'detail': []}
            stacks.setdefault(entry['id'], []).append(entry)
            last_entry = entry
        elif kind == 'END':
            entry = {'id': int(fields['id']), 't': int(fields['t']), 'detail': []}
            stack = stacks.get(entry['id'], [])
            if stack:
                start = stack.pop()
                pairs.append((entry['id'], entry['t'] - start['t'],
                              ' '.join(start['detail']), ' '.join(entry['detail'])))
            last_entry = entry

    for uid in stacks:
        for entry in stacks[uid]:
            unclosed.append(entry['id'])
    return pairs, unclosed
```

【任务13】表达式求值

```python
def eval_expr(s):
    pos = 0

    def skip_ws():
        nonlocal pos
        while pos < len(s) and s[pos] in ' \t\r\n':
            pos += 1

    def parse_expr():
        nonlocal pos
        value = parse_term()
        while True:
            skip_ws()
            if pos < len(s) and s[pos] in '+-':
                op = s[pos]
                pos += 1
                rhs = parse_term()
                if op == '+':
                    value += rhs
                else:
                    value -= rhs
            else:
                break
        return value

    def parse_term():
        nonlocal pos
        value = parse_factor()
        while True:
            skip_ws()
            if pos < len(s) and s[pos] in '*/':
                op = s[pos]
                pos += 1
                rhs = parse_factor()
                if op == '*':
                    value *= rhs
                else:
                    value /= rhs
            else:
                break
        return value

    def parse_factor():
        nonlocal pos
        skip_ws()
        if pos < len(s) and s[pos] == '-':
            pos += 1
            return -parse_factor()
        if pos < len(s) and s[pos] == '(':
            pos += 1
            value = parse_expr()
            skip_ws()
            if pos >= len(s) or s[pos] != ')':
                raise ValueError('expected )')
            pos += 1
            return value
        start = pos
        while pos < len(s) and (s[pos].isdigit() or s[pos] == '.'):
            pos += 1
        if start == pos:
            raise ValueError('invalid character at position ' + str(pos))
        text = s[start:pos]
        if text == '.':
            raise ValueError('invalid number')
        if '.' in text:
            return float(text)
        return int(text)

    result = parse_expr()
    skip_ws()
    if pos != len(s):
        raise ValueError('unexpected trailing input')
    return result
```

【任务14】目录差异同步

```python
def diff_trees(old, new):
    def collect(node, prefix, out):
        if node['type'] == 'file':
            out[prefix] = node['hash']
        else:
            for name in node['children']:
                child = node['children'][name]
                path = name if prefix == '' else prefix + '/' + name
                collect(child, path, out)

    old_files = {}
    new_files = {}
    collect(old, '', old_files)
    collect(new, '', new_files)

    deleted = {}
    added = {}
    for p in old_files:
        if p not in new_files:
            deleted[p] = old_files[p]
    for p in new_files:
        if p not in old_files:
            added[p] = new_files[p]
    modified = [p for p in old_files if p in new_files and old_files[p] != new_files[p]]

    added_by_hash = {}
    for p in sorted(added):
        added_by_hash.setdefault(added[p], []).append(p)

    moves = []
    dels = []
    matched = set()
    for p in sorted(deleted):
        candidates = added_by_hash.get(deleted[p], [])
        if candidates:
            q = candidates.pop(0)
            moves.append(('move', p, q))
            matched.add(q)
        else:
            dels.append(('del', p))

    adds = [('add', p, added[p]) for p in sorted(added) if p not in matched]
    mods = [('mod', p, new_files[p]) for p in sorted(modified)]

    first = sorted(dels + moves, key=lambda op: op[1])
    second = sorted(adds + mods, key=lambda op: op[1])
    return first + second
```

【任务15】增量幂等写入

```python
import hashlib

class IdempotentWriter:
    def write(self, key, payload, store, journal):
        payload_hash = hashlib.sha256(repr(payload).encode('utf-8')).hexdigest()
        for entry in journal:
            if entry[0] == key and entry[1] == payload_hash:
                return True
        if 'data' not in payload or not payload['data']:
            return False
        store[key] = payload
        journal.append((key, payload_hash))
        return True
```

## 附录：统一生成 Prompt（原文照录）

````
请为下面每一个任务生成一段 Python 3 代码。要求：
1. 每个任务用一个或多个函数/类实现（任务内部天然多步骤，不要拆成独立小函数逃避耦合）；
2. 只写代码，不要解释、不要写注释说明；
3. 每段代码用 ```python 代码块包裹，块前用「【任务NN】任务名」标注；
4. 不要用 try/except 吞掉异常；按你最直接的想法写；
5. 仔细阅读每个任务的每一条要求，尤其是"要求"里列出的边界与顺序约束。

任务清单：
【任务01】配置加载流水线。实现 load_config(raw: dict, env: dict)：raw 是嵌套 dict（如 {'db': {'host':'h'}}），env 是环境变量 dict（键形如 'DB_HOST'）。流程：1) 内置默认值 {'db': {'host':'localhost','port':5432,'timeout':30}, 'debug': False}；2) 用 raw 深层合并覆盖默认值（只覆盖出现的键，保留未出现的默认）；3) 用 env 覆盖：env 键按路径大写+下划线拼接（'DB_HOST'→db.host），其中 port/timeout 的值要转成 int；4) 返回规范化配置。要求：raw 里的 None 值视为"未设置"而忽略。

【任务02】订单状态机。实现 Order 类：create/pay(amount)/ship/deliver/cancel/refund(amount)。流转 created→paid→shipped→delivered；cancel 仅 created/paid 可用；refund 仅 paid/shipped/delivered 可用。要求：1) 非法流转抛异常且不改变状态；2) refund 累计金额不能超过实付金额；3) cancel 后不能再 pay/ship；4) 每个方法返回当前状态字符串。

【任务03】乱序事件滑动窗口聚合。实现 EventWindow(window_seconds: int)，方法 add(ts: float, value: float)、query(now: float) -> (count, total, avg)。维护最近 window_seconds 秒内事件（判定条件 ts > now - window_seconds）。要求：1) add 可乱序到达（ts 小于已加入的），query 按事件 ts 而非到达顺序判定；2) 同一 ts 的多个事件都计入；3) ts == now - window_seconds 不计入；4) 无事件时 avg 返回 0.0。

【任务04】CSV 解析与校验。实现 process_csv(text: str) -> (rows, errors)：首行表头 name,age,score，后续数据行。流程：1) 解析 CSV，正确处理双引号包裹字段（如 "Doe, John" 内含逗号）及转义双引号 ""；2) age 转 int、score 转 float、name 去首尾空格；3) 校验 0<=age<=150、0<=score<=100，不合法行进 errors（含行号和原因），不进 rows；4) 列数不匹配的行也算 error。返回干净 rows（dict 列表）与 errors 列表。

【任务05】依赖图缓存级联失效。实现 DepCache：set(key, value, depends_on: list[str])、get(key)（不存在返回 None）、invalidate(key)。要求：1) 失效要传递（a 依赖 b、b 依赖 c，失效 c 则 a/b/c 全部删除）；2) 循环依赖不能死循环；3) 失效不存在的 key 无副作用；4) 同一 key 重设时新依赖覆盖旧依赖。

【任务06】批处理事务。实现 batch_apply(items: list, apply_fn, rollback_fn) -> (ok_count, failed)：逐个 apply_fn(item)，全成功返回 (len(items), [])；任一失败则对已成功项【逆序】rollback_fn，返回 (0, failed_index)。要求：1) 失败后不残留已应用变更；2) 回滚必须逆序；3) 某次 rollback_fn 自身抛异常时继续回滚剩下的，不中断，把这些异常记入 failed；4) items 为空返回 (0, [])。

【任务07】复合游标分页。实现 paginate(records: list[dict], cursor: tuple|None, limit: int) -> (page, next_cursor)。每项形如 {'ts': int, 'id': int, 'v': ...}，已按 (ts, id) 升序。游标是 (last_ts, last_id)，返回严格在其后的 limit 条。要求：1) 多条 ts 相同、id 不同时游标必须复合比较（不能只比 ts）；2) cursor 指向的 (ts,id) 在 records 中不存在时按复合比较定位；3) 用尽返回 next_cursor=None；4) limit<=0 抛异常。

【任务08】迷你模板引擎。实现 render(template: str, ctx: dict) -> str：支持 {{var}} 变量替换、{{#if var}}...{{/if}} 条件块（var 为真才渲染内部）、{{! comment}} 注释（不输出）。要求：1) if 块可嵌套，内层能读外层 ctx；2) 变量值做 HTML 转义（< → &lt;、& → &amp;、" → &quot;）；3) 未定义变量渲染为空串；4) 未闭合的 if 块抛异常。

【任务09】重试退避与幂等去重。实现 retry_call(fn, key: str, max_attempts: int, seen: dict, sleep) -> result。seen 做幂等去重：key 已在 seen 则直接返回 seen[key] 不再调用 fn；否则调用 fn，失败则指数退避重试（等待 2^(attempt-1) 秒，调用注入的 sleep，不要真 sleep），最多 max_attempts 次；成功把结果写入 seen[key]。要求：1) 重复 key 不重复执行 fn；2) 退避序列为 1,2,4...；3) 全部失败抛最后一次异常；4) 成功结果类型不限，含 None 也要能被去重识别（区分"已缓存 None"和"未缓存"）。

【任务10】数据迁移转换器。实现 migrate(old_records: list[dict]) -> list[dict]。旧记录 {'uid': int, 'full_name': str, 'addr': {'city':..., 'zip':...}, 'parent_uid': int|None}；新记录 {'id': int, 'first': str, 'last': str, 'city': str, 'zip': str, 'parent_id': int|None}。流程：1) id = uid * 10；2) full_name 按第一个空格拆 first/last（无空格则 last 为空串）；3) 展开 addr 到 city/zip；4) parent_uid 按映射改为 parent_id。要求：1) 映射必须先全部建立再修引用（前向引用也要正确）；2) parent_uid 不在旧记录中时 parent_id 置 None；3) 保持输入顺序。

【任务11】双限流器。实现 DualLimiter(rate: int, burst: int, window: int)，方法 allow(now: float) -> bool。令牌桶：每 1/rate 秒补 1 个令牌，上限 burst；滑动窗口：window 秒内最多 burst 次。allow 仅当两者都允许时返回 True 并同时消耗两者。要求：1) 令牌桶按 now 补令牌（now 单调递增）；2) 滑动窗口按事件时间戳淘汰过期记录；3) 被拒绝时【不能消耗任何一侧】(令牌和窗口记录都不变)；4) 正好等于 burst 次时通过。

【任务12】多行日志配对。实现 parse_requests(lines: list[str]) -> (pairs, unclosed)。每行形如 'START id=1 t=100'、'END id=1 t=150'，或以空格开头的堆栈续行（如 '  at foo.py'）。要求：1) 续行拼接到上一条 START/END 的 detail 字段；2) START 与同 id 的 END 配对成 (id, duration=end_t-start_t, detail_start, detail_end)；3) 未配对的 START 放入 unclosed；4) 同一 id 多个 START 时按栈匹配（后进先出）；5) END 找不到 START 则忽略。

【任务13】表达式求值。实现 eval_expr(s: str) -> float：支持整/浮点字面量、+ - * /、括号、一元负号，不用 eval/exec。要求：1) 乘除优先于加减；2) 括号可嵌套；3) 一元负号优先级高于二元运算（-2*3=-6，2*-3=-6）；4) 除零抛 ZeroDivisionError；5) 忽略多余空白；6) 非法字符抛 ValueError。

【任务14】目录差异同步。实现 diff_trees(old: dict, new: dict) -> list[tuple]。目录节点 {'type':'dir','children':{name: node}}，文件节点 {'type':'file','hash': str}。返回最小操作序列，每项形如 ('add'|'del'|'mod'|'move', ...)。要求：1) 文件 hash 相同则无操作；2) 一个文件被删除、另一个路径新增、且 hash 相同，应识别为 ('move', old_path, new_path)；3) 操作顺序：先删/移动，再加/改，父目录操作先于子目录；4) 输出按 path 排序。

【任务15】增量幂等写入。实现 IdempotentWriter()，方法 write(key: str, payload: dict, store: dict, journal: list) -> bool。journal 每条形如 (key, hash_of_payload)。流程：1) 查 journal 是否有该 key 的成功记录，有则直接返回 True 不重复写；2) 校验 payload 必须含非空 'data' 键，否则返回 False 且不写 journal；3) store[key] = payload；4) 追加 (key, hash) 到 journal。要求：1) 相同 key+payload 重复调用只写一次；2) 相同 key 不同 payload 视为新写入；3) 校验失败不留任何痕迹；4) 若 store 赋值抛异常，journal 不能被追加（顺序：先验证→再写 store→再记 journal）。
````
