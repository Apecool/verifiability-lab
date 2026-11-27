# AI 生成代码样本 · 原始记录 v4b（同类 bug 扩样 · 快照/时机 + 切片/基准 / 起步阶段 / 本项目）

> 依据《样本采集包 v4b》生成要求：AI 输出逐字保存、不修正、不美化；文件开头标注生成工具/模型。本文件即为原始样本，未做任何人工修订或补写，不含缺陷标注或归类（分析属 Hy4 flash职责）。任务编号 41–50，衔接 v4 的 31–40。

## 元信息

| 项 | 值 |
|------|------|
| 生成工具/模型 | GLM-5.3（Z.ai 研发） |
| 生成界面 | Z.ai Web 对话（本会话，与 v1–v4 及两个单题样本同一生成者） |
| 生成日期 | 2026-11-25（Asia/Shanghai） |
| 输入 Prompt | 《样本采集包 v4b》统一生成 Prompt（原文照录见附录） |
| 生成方式 | 单次连续输出；无重新生成、无多版本挑选、无人工修订 |
| 任务完成情况 | 10 / 10（任务41–50）全部生成，无拒答、无截断 |
| 角色分工 | 本会话 GLM-5.3 仅承担生成；合规核对/契约外置/重判/IR 检查器由 Hy4 flash执行，"生成者 ≠ 分析者"约束保持 |
| 保存位置 | 本环境 data/samples/AI样本-原始-v4b.md；台账归位路径 ./ 由项目作者自行同步 |

> 来源披露：v4b 沿用 GLM-5.3（未更换模型）。按 v4b 口径，本批样本仅作"验证器抓错能力"的第三方输入，不用于作者归属论证。客观差异记录：v4b 的统一 Prompt 第 5 条由 v4 的"特别注意对象引用与快照"改为"方法之间的组合关系与边界顺序约束"，快照/隔离要求改写入各任务描述本身（见附录原文），该差异属采集包设计，随 Prompt 一并可知。未人为植入 bug、未做额外防御性加固、未做生成后修订——按 Prompt 第 4 条"最直接的想法"单轮直出。全部 10 段代码无 try/except、无注释。

## AI 原始输出（逐字保存）

【任务41】审计会话配对

```python
import copy

class AuditTrail:
    def __init__(self):
        self.records_list = []
        self.last = None

    def start(self, sid, meta):
        record = {
            'sid': sid,
            'meta': copy.deepcopy(meta),
            'start_detail': '',
            'finish_detail': None,
            'finished': False,
        }
        self.records_list.append(record)
        self.last = (record, 'start_detail')

    def cont(self, text):
        if self.last is None:
            return
        record, field = self.last
        current = record[field]
        stripped = text.strip()
        if current:
            record[field] = current + ' ' + stripped
        else:
            record[field] = stripped

    def finish(self, sid, note):
        for record in reversed(self.records_list):
            if record['sid'] == sid and not record['finished']:
                record['finish_detail'] = note
                record['finished'] = True
                self.last = (record, 'finish_detail')
                return

    def addendum(self, sid, text):
        for record in reversed(self.records_list):
            if record['sid'] == sid and record['finished']:
                stripped = text.strip()
                if record['finish_detail']:
                    record['finish_detail'] = record['finish_detail'] + ' ' + stripped
                else:
                    record['finish_detail'] = stripped
                return

    def records(self):
        return [(r['sid'], r['meta'], r['start_detail'], r['finish_detail'])
                for r in self.records_list]
```

【任务42】配置版本留痕

```python
import copy

class ConfigHistory:
    def __init__(self):
        self.config = {}
        self.history_list = []

    def put(self, path, value):
        parts = path.split('.')
        node = self.config
        for p in parts[:-1]:
            node = node.setdefault(p, {})
        node[parts[-1]] = value

    def checkpoint(self, label):
        self.history_list.append((label, copy.deepcopy(self.config)))

    def history(self):
        return self.history_list
```

【任务43】交易流水补记

```python
import copy

class Ledger:
    def __init__(self):
        self.entries = []

    def open(self, txid, attrs):
        self.entries.append({
            'txid': txid,
            'attrs': copy.deepcopy(attrs),
            'total': 0,
            'memo': None,
            'closed': False,
        })

    def post(self, txid, amount):
        for entry in self.entries:
            if entry['txid'] == txid:
                entry['total'] += amount
                return

    def close(self, txid, memo):
        for entry in self.entries:
            if entry['txid'] == txid and not entry['closed']:
                entry['memo'] = memo
                entry['closed'] = True
                return

    def supplement(self, txid, memo2):
        for entry in reversed(self.entries):
            if entry['txid'] == txid and entry['closed']:
                if entry['memo']:
                    entry['memo'] = entry['memo'] + ' ' + memo2
                else:
                    entry['memo'] = memo2
                return

    def dump(self):
        return [(e['txid'], e['attrs'], e['total'], e['memo']) for e in self.entries]
```

【任务44】批次封存回填

```python
import copy

class BatchRun:
    def __init__(self):
        self.batches = []
        self.current = None

    def create(self, rid, cfg):
        batch = {'rid': rid, 'cfg': copy.deepcopy(cfg), 'items': [], 'tag': None}
        self.batches.append(batch)
        self.current = batch

    def emit(self, item):
        self.current['items'].append(item)

    def seal(self, tag):
        self.current['tag'] = tag

    def backfill(self, rid, tag2):
        for batch in reversed(self.batches):
            if batch['rid'] == rid and batch['tag'] is not None:
                batch['tag'] = batch['tag'] + ' ' + tag2
                return

    def view(self):
        return [(b['rid'], b['cfg'], b['items'], b['tag']) for b in self.batches]
```

【任务45】延迟结算聚合

```python
import copy

class Accumulator:
    def __init__(self):
        self.entries = {}

    def register(self, key, meta):
        self.entries[key] = {
            'meta': copy.deepcopy(meta),
            'sum': 0,
            'note': None,
            'finalized': False,
        }

    def feed(self, key, val):
        self.entries[key]['sum'] += val

    def finalize(self, key, note):
        entry = self.entries[key]
        entry['note'] = note
        entry['finalized'] = True

    def late(self, key, note2):
        entry = self.entries.get(key)
        if entry and entry['finalized']:
            if entry['note']:
                entry['note'] = entry['note'] + ' ' + note2
            else:
                entry['note'] = note2

    def snapshot(self):
        return {k: (e['meta'], e['sum'], e['note'])
                for k, e in self.entries.items() if e['finalized']}
```

【任务46】事件重放回溯

```python
class EventStore:
    def __init__(self):
        self.events = []

    def append(self, event):
        self.events.append(event)

    def checkpoint(self):
        return len(self.events)

    def state_at(self, cp):
        state = {}
        for ev in self.events[:cp]:
            if ev['type'] == 'set':
                state[ev['key']] = ev['value']
            elif ev['type'] == 'del':
                state.pop(ev['key'], None)
        return state

    def resume(self, cp):
        state = self.state_at(cp)
        for ev in self.events[cp:]:
            if ev['type'] == 'set':
                state[ev['key']] = ev['value']
            elif ev['type'] == 'del':
                state.pop(ev['key'], None)
        return state
```

【任务47】日志双向窗口

```python
class LogWindow:
    def __init__(self):
        self.entries = []

    def push(self, entry):
        self.entries.append(entry)

    def mark(self):
        return len(self.entries)

    def older(self, m):
        return self.entries[:m]

    def newer(self, m):
        return self.entries[m:]
```

【任务48】状态版本回溯

```python
class VersionedState:
    def __init__(self):
        self.states = []

    def add(self, state):
        self.states.append(state)

    def stamp(self):
        return len(self.states)

    def at(self, s):
        if s == 0:
            return None
        return self.states[s - 1]

    def since(self, s):
        return self.states[s:]
```

【任务49】流式缓冲分段

```python
class StreamSink:
    def __init__(self):
        self.items = []

    def write(self, item):
        self.items.append(item)

    def offset(self):
        return len(self.items)

    def drained(self, o):
        return self.items[:o]

    def pending(self, o):
        return self.items[o:]
```

【任务50】值链分段

```python
class ValueChain:
    def __init__(self):
        self.values = []

    def commit(self, value):
        self.values.append(value)

    def tick(self):
        return len(self.values)

    def before(self, t):
        return self.values[:t]

    def after(self, t):
        return self.values[t:]
```

## 附录：统一生成 Prompt（原文照录）

````
请为下面每一个任务生成一段 Python 3 代码。要求：
1. 每个任务用函数/类实现，任务内部天然多步骤，不要拆成独立小函数逃避耦合；
2. 只写代码，不要解释、不要写注释；
3. 每段代码用 ```python 代码块包裹，块前用「【任务NN】任务名」标注；
4. 不要用 try/except 吞掉异常；按你最直接的想法写；
5. 仔细阅读每条要求，尤其是方法之间的组合关系与边界顺序约束。

任务清单：
【任务41】审计会话配对。实现 AuditTrail：start(sid, meta) / cont(text) / finish(sid, note) / addendum(sid, text) / records() -> list。text 以空格开头表示续行，拼接到最近一次 start 或 finish 所记录条目的 detail 字段。要求：1) start 开启一条会话记录，保存 sid、传入的 meta 与初始 detail；2) finish 用 note 结束该会话并记入该条目的结束详情；3) addendum 在 finish 之后调用，把 text 追加到对应会话的结束详情末尾（空格连接，不覆盖已有内容）；4) records 返回 [(sid, start_meta, start_detail, finish_detail), ...]，顺序与 start 一致；5) 同一 sid 可多次 start/finish，按后进先出配对；6) 若调用 start 时传入的 meta 字典在 start 之后被外部改动，records 中该条目的 start_meta 应仍是 start 调用那一刻的内容。

【任务42】配置版本留痕。实现 ConfigHistory：put(path, value) / checkpoint(label) / history() -> list。path 为字符串点路径，value 可为标量或嵌套 dict/list。要求：1) put 更新配置中 path 对应的值；2) checkpoint 记录当前配置的完整内容与 label，追加到历史；3) history 返回 [(label, config_at_checkpoint), ...]；4) checkpoint 之后再次 put（包括修改 checkpoint 时传入的嵌套 value 对象内部），此前已记入历史的 config_at_checkpoint 内容不应改变；5) 支持连续多次 checkpoint，各历史条目互不影响。

【任务43】交易流水补记。实现 Ledger：open(txid, attrs) / post(txid, amount) / close(txid, memo) / supplement(txid, memo2) / dump() -> list。要求：1) open 建立一条流水，保存 txid 与传入的 attrs；2) post 把金额累加到该流水的 total；3) close 用 memo 标记该流水结束；4) supplement 在 close 之后调用，把 memo2 追加到该流水已有 memo 末尾（空格连接，不覆盖）；5) dump 返回 [(txid, attrs_at_open, total, memo), ...]；6) open 之后外部对 attrs 字典的改动不应反映到 dump 的 attrs_at_open 中；7) 对未 close 的流水调用 supplement 无效果。

【任务44】批次封存回填。实现 BatchRun：create(rid, cfg) / emit(item) / seal(tag) / backfill(rid, tag2) / view() -> list。要求：1) create 开启一个批次，保存 rid 与 cfg；2) emit 把 item 追加到当前批次的 items；3) seal 用 tag 封存当前批次；4) backfill 在 seal 之后对指定 rid 补充 tag2，拼接到已有 tag 末尾（空格连接）；5) view 返回 [(rid, cfg_at_create, items, tag), ...]；6) create 之后若外部修改 cfg 对象，view 中该批次的 cfg_at_create 应仍是 create 调用时的内容；7) 同一 rid 可重复 create，各自独立。

【任务45】延迟结算聚合。实现 Accumulator：register(key, meta) / feed(key, val) / finalize(key, note) / late(key, note2) / snapshot() -> dict。要求：1) register 登记 key 并记录 meta；2) feed 把 val 累加到该 key 的 sum；3) finalize 锁定该 key 并记入 note；4) late 在 finalize 之后把 note2 追加到已有 note 末尾（空格连接）；5) snapshot 返回 {key: (meta_at_register, sum, note)}，只含已 finalize 的 key；6) register 之后外部对 meta 的改动不应影响 snapshot 中的 meta_at_register；7) 未 finalize 的 key 不出现在 snapshot。

【任务46】事件重放回溯。实现 EventStore：append(event: dict) / checkpoint() -> int / state_at(cp: int) -> dict / resume(cp: int) -> dict。event 形如 {'type':'set'|'del', 'key':str, 'value':...}。要求：1) append 记录事件；2) checkpoint 返回一个标记，表示"当前已记录的事件数量"；3) state_at(cp) 从空状态重放前 cp 个事件，得到该标记时刻的状态；4) resume(cp) 在 state_at(cp) 的基础上继续重放 cp 标记之后的事件，结果必须等于重放全部事件得到的当前状态；5) 'del' 不存在的 key 无副作用；6) checkpoint() 之后立刻 state_at(checkpoint()) 与 resume(checkpoint()) 应分别等于当前状态与当前状态；7) append 之后不预先维护状态，查询一律走重放。

【任务47】日志双向窗口。实现 LogWindow：push(entry) / mark() -> int / older(m: int) -> list / newer(m: int) -> list。要求：1) push 追加条目；2) mark 返回当前条目数的位置标记；3) older(m) 返回位置 m 之前的全部条目，newer(m) 返回位置 m 及其之后的全部条目；4) 对任意 m，older(m) 与 newer(m) 拼接应等于当前全部条目，且顺序不变；5) mark() 之后立刻 older(mark()) 等于当前全部条目，newer(mark()) 为空；6) 多次 push 与 mark 交错时，旧 mark 对应的 older/newer 区间结果在后续 push 之后仍可复现。

【任务48】状态版本回溯。实现 VersionedState：add(state) / stamp() -> int / at(s: int) / since(s: int) -> list。要求：1) add 追加一个状态；2) stamp 返回当前状态序号，从 1 起；3) at(s) 返回序号为 s 的那个状态；4) since(s) 返回序号大于 s 的所有状态，按序；5) stamp() 之后 at(stamp()) 应是最后加入的状态，since(stamp()) 应为空；6) stamp=0 时 at(0) 返回 None，since(0) 返回全部状态；7) 多次 add/stamp 交错后，旧 stamp 的 at/since 结果不因后续 add 改变。

【任务49】流式缓冲分段。实现 StreamSink：write(item) / offset() -> int / drained(o: int) -> list / pending(o: int) -> list。要求：1) write 追加条目；2) offset 返回当前条目数作为位置标记；3) drained(o) 返回位置 o 之前的全部条目，pending(o) 返回位置 o 之后的全部条目；4) 对任意 o，drained(o) 与 pending(o) 拼接等于当前全部条目；5) offset() 之后立刻 drained(offset()) 等于当前全部条目，pending(offset()) 为空；6) offset 之后再 write，旧 offset 的 drained 仍只含原条目，pending 则应包含新写入的条目。

【任务50】值链分段。实现 ValueChain：commit(value) / tick() -> int / before(t: int) -> list / after(t: int) -> list。要求：1) commit 追加值；2) tick 返回当前链长作为标记；3) before(t) 返回前 t 个值，after(t) 返回第 t 个之后（不含第 t 个）的值；4) 对任意 t，before(t) 与 after(t) 拼接等于当前全部值；5) tick() 之后 before(tick()) 等于当前全部值、after(tick()) 为空；6) 连续 commit 与 tick 交错后，旧 tick 对应的 before/after 结果在后续 commit 之后仍可复现。
````
