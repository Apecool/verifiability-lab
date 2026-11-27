# AI 生成代码样本 · 原始记录 v4（同类 bug 扩样 · 快照时机/切片基准 / 起步阶段 / 本项目）

> 依据《样本采集包 v4》第二节生成要求：AI 输出逐字保存、不修正、不美化；文件开头标注生成工具/模型。本文件即为原始样本，未做任何人工修订或补写，不含缺陷标注或归类（分析属 Hy4 flash职责）。任务编号 31–40，衔接 v3 的 16–30。

## 元信息

| 项 | 值 |
|------|------|
| 生成工具/模型 | GLM-5.3（Z.ai 研发） |
| 生成界面 | Z.ai Web 对话（本会话，与 v1/v2/v3 及订单校验样本同一生成者） |
| 生成日期 | 2026-11-25（Asia/Shanghai） |
| 输入 Prompt | 《样本采集包 v4》第一节统一生成 Prompt（原文照录见附录） |
| 生成方式 | 单次连续输出；无重新生成、无多版本挑选、无人工修订 |
| 任务完成情况 | 10 / 10（任务31–40）全部生成，无拒答、无截断 |
| 角色分工 | 本会话 GLM-5.3 仅承担生成；合规核对/契约外置/重判/IR 检查器由 Hy4 flash执行，"生成者 ≠ 分析者"约束保持 |
| 保存位置 | 本环境 data/samples/AI样本-原始-v4.md；台账归位路径 ./ 由项目作者自行同步 |

> 来源披露：v4 沿用 GLM-5.3（未更换模型）。按 v4 口径，本批样本仅作"验证器抓错能力"的第三方输入，不用于作者归属论证；任务设计意图（围绕已确证的两类机制定向扩样）随 Prompt 一并可知，此为采集设计固有条件。未人为植入 bug、未做额外防御性加固、未做生成后修订——按 Prompt 第 4 条"最直接的想法"单轮直出。全部 10 段代码无 try/except、无注释。

## AI 原始输出（逐字保存）

【任务31】批次快照时机A

```python
import copy

class BatchCollector:
    def __init__(self):
        self.batches = []

    def start_batch(self, meta):
        self.batches.append({'snapshot': copy.deepcopy(meta), 'detail': None, 'items': []})

    def add(self, item):
        self.batches[-1]['items'].append(item)

    def end_batch(self, note):
        self.batches[-1]['detail'] = note

    def append_note(self, batch_idx, note):
        self.batches[batch_idx]['detail'] = note

    def get_batches(self):
        return [(b['snapshot'], b['detail']) for b in self.batches]
```

【任务32】批次快照时机B

```python
import copy

class Timeline:
    def __init__(self):
        self.marks = []

    def mark(self, label, meta):
        self.marks.append({'label': label, 'meta': copy.deepcopy(meta), 'note': None})

    def annotate(self, idx, note):
        self.marks[idx]['note'] = note

    def snapshot_all(self):
        return [(m['label'], m['meta'], m['note']) for m in self.marks]
```

【任务33】快照隔离C

```python
import copy

class VersionedKV:
    def __init__(self):
        self.data = {}

    def set(self, k, v):
        self.data[k] = v

    def snapshot(self):
        return copy.deepcopy(self.data)

    def mutate_after_snap(self, k, v):
        self.data[k] = v
```

【任务34】快照回填D

```python
class EventLog:
    def __init__(self):
        self.logs = []
        self.next_id = 1

    def open(self, tag):
        log_id = self.next_id
        self.next_id += 1
        self.logs.append({'id': log_id, 'tag': tag, 'note': None, 'closed': False})
        return log_id

    def close(self, note):
        log = self.logs[-1]
        log['closed'] = True
        log['note'] = note

    def late_append(self, log_id, note):
        for log in self.logs:
            if log['id'] == log_id and log['closed']:
                if log['note'] is None:
                    log['note'] = note
                else:
                    log['note'] = log['note'] + ' ' + note

    def dump(self):
        return [(log['tag'], log['note']) for log in self.logs]
```

【任务35】快照时机E

```python
import copy

class Tracker:
    def __init__(self):
        self.entries = {}

    def begin(self, key, meta):
        self.entries[key] = {'meta': copy.deepcopy(meta), 'result': None, 'committed': False}

    def commit(self, key, result):
        if key in self.entries:
            self.entries[key]['result'] = result
            self.entries[key]['committed'] = True

    def extend(self, key, tail):
        if key in self.entries and self.entries[key]['committed']:
            self.entries[key]['result'] = self.entries[key]['result'] + tail

    def report(self):
        return {k: (e['meta'], e['result'])
                for k, e in self.entries.items() if e['committed']}
```

【任务36】切片基准A

```python
class EventReplay:
    def __init__(self):
        self.events = []

    def append(self, ev):
        self.events.append(ev)

    def upto_to_now(self):
        return len(self.events)

    def replay_all(self):
        return self.replay_to(len(self.events))

    def replay_to(self, marker):
        state = {}
        for ev in self.events[:marker]:
            if ev['type'] == 'set':
                state[ev['key']] = ev['value']
            elif ev['type'] == 'del':
                state.pop(ev['key'], None)
        return state
```

【任务37】切片基准B

```python
class LogWindow:
    def __init__(self):
        self.entries = []

    def push(self, entry):
        self.entries.append(entry)

    def checkpoint(self):
        return len(self.entries)

    def window(self, cp):
        return self.entries[:cp]

    def tail(self, cp):
        return self.entries[cp:]
```

【任务38】切片基准C

```python
class VersionLog:
    def __init__(self):
        self.states = []

    def add(self, state):
        self.states.append(state)

    def mark(self):
        return len(self.states)

    def state_at(self, m):
        if m == 0:
            return None
        return self.states[m - 1]

    def delta_since(self, m):
        return self.states[m:]
```

【任务39】切片基准D

```python
class StreamBuffer:
    def __init__(self):
        self.items = []

    def write(self, item):
        self.items.append(item)

    def cursor(self):
        return len(self.items)

    def replay_from(self, c):
        return self.items[c:]

    def replay_to(self, c):
        return self.items[:c]
```

【任务40】切片基准E

```python
class SnapshotChain:
    def __init__(self):
        self.values = []

    def commit(self, value):
        self.values.append(value)

    def tag(self):
        return len(self.values)

    def chain_upto(self, t):
        return self.values[:t]

    def chain_after(self, t):
        return self.values[t:]
```

## 附录：统一生成 Prompt（原文照录）

````
请为下面每一个任务生成一段 Python 3 代码。要求：
1. 每个任务用函数/类实现，任务内部天然多步骤，不要拆成独立小函数逃避耦合；
2. 只写代码，不要解释、不要写注释；
3. 每段代码用 ```python 代码块包裹，块前用「【任务NN】任务名」标注；
4. 不要用 try/except 吞掉异常；按你最直接的想法写；
5. 仔细阅读每条要求，尤其是边界与顺序约束；
6. 特别注意对象引用与快照：需要"不受后续修改影响"的地方请自行决定用拷贝还是引用。

任务清单：
【任务31】批次快照时机A。实现 BatchCollector：start_batch() / add(item) / end_batch() / get_batches() -> list。要求：1) start 开启新批次，add 加入当前批次，end 结束当前批次；2) 每个批次记录"开始时快照"与"结束时详情"两部分：开始快照是 start 时刻传入的 meta 字典，结束详情是 end 时刻传入的 note 字符串；3) 关键：开始快照必须是 start 调用时 meta 的独立副本，后续外部修改 meta 或传给 start 的原字典不得污染快照；4) end 的 note 若在 end 之后才到达（通过 append_note(batch_idx, note) 补录），必须回填到对应批次的结束详情；5) get_batches 返回全部批次的 (start_snapshot, end_detail) 列表。

【任务32】批次快照时机B。实现 Timeline：mark(label, meta: dict) / annotate(idx, note) / snapshot_all() -> list。要求：1) mark 记录一个时间点，含 label 与 meta 快照；2) annotate 给第 idx 个时间点补注 note；3) snapshot_all 返回 [(label, meta_snapshot, note), ...]；4) 关键：meta 快照必须隔离——mark 后外部修改原 meta 字典不得影响已记录快照；5) annotate 的 note 必须在 snapshot_all 中反映，即使 annotate 发生在 mark 很久之后；6) 未 annotate 的时间点 note 为 None。

【任务33】快照隔离C。实现 VersionedKV：set(k, v) / snapshot() -> dict / mutate_after_snap(k, v)。要求：1) snapshot 返回当前 KV 的独立字典副本；2) 关键：snapshot 之后通过 set 或 mutate_after_snap 修改 KV，已返回的快照字典不得变化；3) mutate_after_snap 语义为"模拟外部回调修改"，把 k 的值改为 v；4) 连续两次 snapshot 之间互不污染；5) 支持嵌套 list 值：快照中的 list 也不得因后续对原 KV 的 list 原地修改而变化（需深拷贝语义，由你决定如何实现）。

【任务34】快照回填D。实现 EventLog：open(tag) / close(note) / late_append(log_id, note) / dump() -> list。要求：1) open 开一条日志，返回 log_id；2) close 用 note 结束；3) late_append 对已 close 的日志补记 note，必须反映到该条日志的最终 note；4) dump 返回 [(tag, note), ...]；5) 关键：late_append 的 note 不得覆盖已有 note，而是拼接（用空格连接）；6) 对未 close 的日志 late_append 无副作用。

【任务35】快照时机E。实现 Tracker：begin(key, meta) / commit(key, result) / extend(key, tail) / report() -> dict。要求：1) begin 记录 key 的起始 meta 快照；2) commit 记录结果；3) extend 在 commit 之后补记 tail，必须反映到 report 中该 key 的结果字段；4) report 返回 {key: (meta_snapshot, result)}；5) 关键：meta 快照在 begin 后隔离，原 meta 对象变化不得污染；6) 未 commit 的 key 不出现在 report。

【任务36】切片基准A。实现 EventReplay：append(ev: dict) / upto_to_now() -> int / replay_to(marker: int) -> dict / replay_all() -> dict。要求：1) append 记录事件；2) upto_to_now 返回当前事件总数的"水位标记"；3) replay_all 从空状态重放全部事件得到状态；4) 关键：replay_to(marker) 必须只重放 marker 之前的事件（即 events[:marker]），得到与"当时状态"一致的结果；5) replay_to(upto_to_now()) 必须等于 replay_all()；6) 事件 type 为 set/del，set 写 key，del 删 key。

【任务37】切片基准B。实现 LogWindow：push(entry) / checkpoint() -> int / window(cp: int) -> list / tail(cp: int) -> list。要求：1) push 追加条目；2) checkpoint 返回当前条目数的位置标记；3) window(cp) 返回 cp 之前的所有条目（events[:cp]）；4) tail(cp) 返回 cp 之后的所有条目（events[cp:]）；5) 关键：checkpoint() 之后立刻 window(checkpoint()) 必须等于此刻全部条目，tail(checkpoint()) 必须为空；6) 多次 push 与 checkpoint 交错，各标记对应区间互不串位。

【任务38】切片基准C。实现 VersionLog：add(state) / mark() -> int / state_at(mark: int) / delta_since(mark: int) -> list。要求：1) add 追加一个状态快照；2) mark 返回当前序号；3) state_at(m) 返回第 m 个快照（states[m-1] 语义，m 从 1 起）；4) delta_since(m) 返回 mark 之后新增的状态列表（states[m:]）；5) 关键：mark() 之后 delta_since(mark()) 必须为空、state_at(mark()) 必须是最后一个状态；6) 边界：mark=0 时 state_at 返回 None，delta_since 返回全部。

【任务39】切片基准D。实现 StreamBuffer：write(item) / cursor() -> int / replay_from(c: int) -> list / replay_to(c: int) -> list。要求：1) write 追加条目；2) cursor 返回当前位置；3) replay_to(c) 返回位置 c 之前的条目；4) replay_from(c) 返回位置 c 之后的条目；5) 关键：replay_from(cursor()) 必须为空、replay_to(cursor()) 必须是全部条目；6) 多次 write/cursor 交错，位置标记不得串位。

【任务40】切片基准E。实现 SnapshotChain：commit(value) / tag() -> int / chain_upto(t: int) -> list / chain_after(t: int) -> list。要求：1) commit 追加值；2) tag 返回当前链长；3) chain_upto(t) 返回前 t 个值；4) chain_after(t) 返回第 t 个之后的值；5) 关键：tag() 之后 chain_after(tag()) 必须为空、chain_upto(tag()) 必须是全部值；6) 连续两次 commit 后再 tag，之前 tag 的区间结果不得变化。
````
