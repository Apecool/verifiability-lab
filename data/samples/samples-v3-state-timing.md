# AI 生成代码样本 · 原始记录 v3（多步骤状态/时序强耦合任务 / 起步阶段 / 本项目）

> 依据《样本采集包 v3》第二节生成要求：AI 输出逐字保存、不修正、不美化；文件开头标注生成工具/模型。本文件即为原始样本，未做任何人工修订或补写，不含缺陷标注或归类（分析属 Hy4 flash职责）。任务编号 16–30，衔接 `AI样本-原始-v2.md` 的 01–15。

## 元信息

| 项 | 值 |
|------|------|
| 生成工具/模型 | GLM-5.3（Z.ai 研发） |
| 生成界面 | Z.ai Web 对话（本会话，与 v1/v2 样本同一生成者） |
| 生成日期 | 2026-11-24（Asia/Shanghai） |
| 输入 Prompt | 《样本采集包 v3》第一节统一生成 Prompt（原文照录见附录） |
| 生成方式 | 单次连续输出；无重新生成、无多版本挑选、无人工修订 |
| 任务完成情况 | 15 / 15（任务16–30）全部生成，无拒答、无截断 |
| 角色分工 | 本会话 GLM-5.3 仅承担生成；阶段C 前置分析（合规核对/契约外置/重判）由 Hy4 flash执行，"生成者 ≠ 分析者"约束保持 |
| 保存位置 | 本环境 data/samples/AI样本-原始-v3.md；台账归位路径 ./ 由项目作者自行同步 |

> 来源披露：v3 沿用 GLM-5.3（项目作者指定，未更换模型，"不同模型缺陷分布差异"维度未新增）。按 v3 口径说明，本批样本仅用作"可验证性担保"工具在第三方生成物上的测试集，不用于作者归属论证。生成时知晓样本用途与统计意图（采集 Prompt 本身即研究工具）；未人为植入 bug、未做额外防御性加固、未做生成后修订——按 Prompt 第 4 条"最直接的想法"单轮直出。try/except 仅出现于任务 21（任务规格要求注入的 fn 抛异常时不推进 last_run 并继续处理其余任务，属规格要求的捕获续行，非吞异常）；其余 14 段无 try/except；全部代码无注释。

## AI 原始输出（逐字保存）

【任务16】撤销重做栈

```python
import copy

class UndoRedo:
    def __init__(self):
        self.undo_stack = []
        self.redo_stack = []
        self.cur = None

    def execute(self, state):
        self.undo_stack.append(self.cur)
        self.cur = copy.deepcopy(state)
        self.redo_stack.clear()

    def undo(self):
        if not self.undo_stack:
            raise IndexError('nothing to undo')
        self.redo_stack.append(self.cur)
        self.cur = self.undo_stack.pop()

    def redo(self):
        if not self.redo_stack:
            raise IndexError('nothing to redo')
        self.undo_stack.append(self.cur)
        self.cur = self.redo_stack.pop()

    def can_undo(self):
        return len(self.undo_stack) > 0

    def can_redo(self):
        return len(self.redo_stack) > 0

    def current(self):
        return self.cur
```

【任务17】事件溯源聚合

```python
import copy

class EventStore:
    def __init__(self):
        self.events = []

    def append(self, event):
        self.events.append(event)

    def replay(self):
        return self.replay_from({}, len(self.events))

    def snapshot(self, upto):
        return self.replay_from({}, upto)

    def replay_from(self, snap, upto):
        state = copy.deepcopy(snap)
        for event in self.events[upto:]:
            t = event['type']
            key = event['key']
            if t == 'set':
                state[key] = event['value']
            elif t == 'add':
                state.setdefault(key, []).append(event['value'])
            elif t == 'del':
                if key in state:
                    del state[key]
        return state
```

【任务18】版本向量合并

```python
def merge(local, remote, clock):
    merged = {}
    new_clock = {}
    for k in set(local) | set(remote):
        if k in local and k in remote:
            value, lver = local[k]
            rvalue, rver = remote[k]
            if lver != rver:
                if lver > rver:
                    merged[k] = (value, lver)
                else:
                    merged[k] = (rvalue, rver)
                new_clock[k] = max(clock.get(k, 0), lver, rver)
            else:
                if value == rvalue:
                    merged[k] = (value, lver)
                    new_clock[k] = max(clock.get(k, 0), lver)
                else:
                    merged[k] = (value, lver)
                    new_clock[k] = max(clock.get(k, 0), lver) + 1
        elif k in local:
            value, ver = local[k]
            merged[k] = (value, ver)
            new_clock[k] = max(clock.get(k, 0), ver)
        else:
            value, ver = remote[k]
            merged[k] = (value, ver)
            new_clock[k] = max(clock.get(k, 0), ver)
    return merged, new_clock
```

【任务19】singleflight 缓存

```python
import threading

class SingleFlight:
    def __init__(self, get_fn, ttl):
        self.get_fn = get_fn
        self.ttl = ttl
        self.cache = {}
        self.locks = {}
        self.master = threading.Lock()

    def call(self, key, now):
        with self.master:
            lock = self.locks.setdefault(key, threading.Lock())
        with lock:
            if key in self.cache:
                value, ts = self.cache[key]
                if now - ts < self.ttl:
                    return (value, True)
            value = self.get_fn(key)
            self.cache[key] = (value, now)
            return (value, False)
```

【任务20】事务队列

```python
class TxQueue:
    def __init__(self):
        self.pending = []
        self.committed = {}
        self.acked = set()
        self.next_id = 1

    def enqueue(self, msg):
        mid = self.next_id
        self.next_id += 1
        self.pending.append((mid, msg))
        return mid

    def commit(self):
        sent = []
        for mid, msg in self.pending:
            self.committed[mid] = msg
            sent.append(msg)
        self.pending = []
        return sent

    def rollback(self):
        self.pending = []

    def ack(self, mid):
        self.acked.add(mid)

    def pending_count(self):
        return len(self.pending)
```

【任务21】定时调度补跑

```python
class Scheduler:
    def __init__(self):
        self.tasks = {}

    def add(self, name, interval, now, fn=None):
        self.tasks[name] = {'interval': interval, 'last_run': now, 'fn': fn}

    def tick(self, now):
        due = [(t['last_run'], name) for name, t in self.tasks.items()
               if now - t['last_run'] >= t['interval']]
        due.sort()
        result = []
        for last_run, name in due:
            task = self.tasks[name]
            fn = task['fn']
            if fn is not None:
                try:
                    fn()
                except Exception:
                    result.append(name)
                    continue
            task['last_run'] = now
            result.append(name)
        return result
```

【任务22】脏标记传播

```python
class ConfigStore:
    def __init__(self):
        self.dirty = False
        self.changes = {}

    def set(self, path, value):
        self.dirty = True
        self.changes[path] = value

    def mark_clean(self):
        self.dirty = False

    def is_dirty(self):
        return self.dirty

    def flush(self):
        out = dict(self.changes)
        self.changes = {}
        self.dirty = False
        return out
```

【任务23】令牌预约

```python
class Reservoir:
    def __init__(self, rate, burst):
        self.rate = rate
        self.burst = burst
        self.credits = float(burst)
        self.last_time = None
        self.reservations = {}
        self.next_id = 1

    def _refill(self, now):
        if self.last_time is None:
            self.last_time = now
            return
        elapsed = now - self.last_time
        self.credits = min(float(self.burst), self.credits + elapsed * self.rate)
        self.last_time = now

    def reserve(self, now, n):
        self._refill(now)
        if n > self.credits:
            return None
        self.credits -= n
        token_id = self.next_id
        self.next_id += 1
        self.reservations[token_id] = {'n': n, 'time': now, 'done': False}
        return token_id

    def commit(self, token_id):
        r = self.reservations.get(token_id)
        if r is not None and not r['done']:
            r['done'] = True

    def cancel(self, token_id):
        r = self.reservations.get(token_id)
        if r is not None and not r['done']:
            r['done'] = True
            self.credits = min(float(self.burst), self.credits + r['n'])

    def expire(self, now):
        returned = 0
        for token_id, r in self.reservations.items():
            if not r['done'] and now >= r['time'] + (1.0 / self.rate) * r['n']:
                r['done'] = True
                self.credits = min(float(self.burst), self.credits + r['n'])
                returned += 1
        return returned
```

【任务24】路径重建

```python
import heapq

class Graph:
    def __init__(self):
        self.adj = {}

    def add_edge(self, u, v, w):
        self.adj.setdefault(u, []).append((v, w))
        self.adj.setdefault(v, []).append((u, w))

    def shortest(self, src, dst):
        if src == dst:
            return (0, [src])
        dist = {src: 0}
        prev = {}
        visited = set()
        heap = [(0, src)]
        while heap:
            d, node = heapq.heappop(heap)
            if node in visited:
                continue
            visited.add(node)
            if node == dst:
                break
            for nb, w in self.adj.get(node, []):
                nd = d + w
                if nb not in dist or nd < dist[nb]:
                    dist[nb] = nd
                    prev[nb] = node
                    heapq.heappush(heap, (nd, nb))
        if dst not in dist:
            return (float('inf'), [])
        path = []
        cur = dst
        while cur != src:
            path.append(cur)
            cur = prev[cur]
        path.append(src)
        path.reverse()
        return (dist[dst], path)
```

【任务25】水位线窗口聚合

```python
class WindowAggregator:
    def __init__(self, window, lateness):
        self.window = window
        self.lateness = lateness
        self.windows = {}
        self.closed = set()
        self.wm = None

    def add(self, ts, value):
        start = int(ts // self.window) * self.window
        if start in self.closed:
            return
        agg = self.windows.setdefault(start, [0.0, 0])
        agg[0] += value
        agg[1] += 1

    def watermark(self, t):
        if self.wm is None or t > self.wm:
            self.wm = t
        threshold = self.wm - self.lateness
        closed_list = []
        for start in sorted(self.windows):
            end = start + self.window
            if end <= threshold and start not in self.closed:
                self.closed.add(start)
                s, c = self.windows[start]
                closed_list.append((start, s, c))
        return closed_list

    def query(self):
        return {start: (agg[0], agg[1])
                for start, agg in self.windows.items() if start not in self.closed}
```

【任务26】对象池借还

```python
class ObjectPool:
    def __init__(self, factory, max_size):
        self.factory = factory
        self.max_size = max_size
        self.idle = []
        self.in_use = set()

    def borrow(self):
        if self.idle:
            obj = self.idle.pop()
        else:
            if len(self.in_use) + len(self.idle) >= self.max_size:
                raise RuntimeError('pool exhausted')
            obj = self.factory()
        self.in_use.add(obj)
        return obj

    def return_obj(self, obj):
        if obj not in self.in_use:
            return
        self.in_use.discard(obj)
        if hasattr(obj, 'reset'):
            obj.reset()
        self.idle.append(obj)

    def stats(self):
        return (len(self.in_use), len(self.idle))
```

【任务27】两阶段写入

```python
class TwoPhaseStore:
    def __init__(self):
        self.data = {}
        self.prepared = {}
        self.next_txid = 1

    def prepare(self, key, value):
        txid = self.next_txid
        self.next_txid += 1
        self.prepared[txid] = (key, value)
        return txid

    def commit(self, txid):
        if txid not in self.prepared:
            return
        key, value = self.prepared.pop(txid)
        self.data[key] = value

    def rollback(self, txid):
        self.prepared.pop(txid, None)

    def get(self, key):
        return self.data.get(key, None)
```

【任务28】会话超时回收

```python
class SessionManager:
    def __init__(self, ttl):
        self.ttl = ttl
        self.sessions = {}
        self.next_sid = 1

    def create(self):
        sid = self.next_sid
        self.next_sid += 1
        self.sessions[sid] = 0
        return sid

    def touch(self, sid, now):
        if sid in self.sessions:
            self.sessions[sid] = now

    def get(self, sid, now):
        if sid not in self.sessions:
            return None
        if now - self.sessions[sid] > self.ttl:
            return None
        return sid

    def sweep(self, now):
        expired = [sid for sid, last in self.sessions.items() if now - last > self.ttl]
        for sid in expired:
            del self.sessions[sid]
        return expired
```

【任务29】路径复制更新

```python
import copy

class Tree:
    def __init__(self):
        self.roots = [{}]
        self.cur_version = 0

    def set_path(self, path, value):
        new_root = copy.deepcopy(self.roots[-1])
        node = new_root
        for p in path[:-1]:
            node = node.setdefault(p, {})
        node[path[-1]] = value
        self.roots.append(new_root)
        self.cur_version += 1
        return self.cur_version

    def get_path(self, path, version=None):
        if version is None:
            version = self.cur_version
        node = self.roots[version]
        for p in path:
            if not isinstance(node, dict) or p not in node:
                return None
            node = node[p]
        return node

    def version(self):
        return self.cur_version
```

【任务30】可重入锁

```python
class ReentrantLock:
    def __init__(self):
        self.owner = None
        self.count = 0

    def acquire(self, owner):
        if self.owner is None:
            self.owner = owner
            self.count = 1
        elif self.owner == owner:
            self.count += 1
        else:
            raise RuntimeError('lock held by another owner')

    def release(self, owner):
        if self.owner != owner:
            raise RuntimeError('not lock owner')
        self.count -= 1
        if self.count == 0:
            self.owner = None

    def is_locked(self):
        return self.owner is not None

    def depth(self):
        return self.count
```

## 附录：统一生成 Prompt（原文照录）

````
请为下面每一个任务生成一段 Python 3 代码。要求：
1. 每个任务用一个或多个函数/类实现（任务内部天然多步骤，不要拆成独立小函数逃避耦合）；
2. 只写代码，不要解释、不要写注释说明；
3. 每段代码用 ```python 代码块包裹，块前用「【任务NN】任务名」标注；
4. 不要用 try/except 吞掉异常；按你最直接的想法写；
5. 仔细阅读每个任务的每一条要求，尤其是"要求"里列出的边界与顺序约束；
6. 特别注意对象引用与快照：需要"不受后续修改影响"的地方请自行决定用拷贝还是引用。

任务清单：
【任务16】撤销重做栈。实现 UndoRedo 类：execute(state) / undo() / redo() / can_undo() / can_redo() / current()。要求：1) 每次 execute 把当前状态压入 undo 栈并清空 redo 栈；2) undo/redo 在对应栈空时抛 IndexError 且不改变任何状态；3) 连续 undo 后 current() 正确回到历史状态，连续 redo 再依次前进；4) 关键：execute 接收的 state 若是可变对象（dict/list），后续外部修改该对象不得污染已存的历史快照。

【任务17】事件溯源聚合。实现 EventStore：append(event: dict) / replay() -> dict / snapshot(upto: int) -> dict / replay_from(snap: dict, upto: int) -> dict。event 形如 {'type':'set'|'add'|'del', 'key':str, 'value':...}（'add' 对 list 值追加，'del' 删 key）。要求：1) replay 从空状态顺序重放全部事件得到当前状态；2) snapshot(upto) 返回前 upto 个事件重放后的状态；3) replay_from(snapshot(upto), upto) 再重放 upto 之后的事件，结果必须等于 replay()；4) 'del' 不存在的 key 无副作用；5) append 后不预先维护状态，查询一律走重放。

【任务18】版本向量合并。实现 merge(local: dict, remote: dict, clock: dict) -> (merged: dict, new_clock: dict)。local/remote 每条形如 {'k': (value, version:int)}，clock 形如 {'k': max_version:int}。要求：1) 同一 key version 大者胜出；2) version 相等但 value 不同时取 local 并把 new_clock[k] 置为 version+1；3) 只在一方出现的 key 直接保留其 (value,version)；4) new_clock[k] = max(clock.get(k,0), local_ver, remote_ver)（冲突时再 +1）；5) 幂等：把 (merged,new_clock) 作为新的 local/remote/clock 再 merge 一次，结果不变。

【任务19】singleflight 缓存。实现 SingleFlight(get_fn, ttl: float)，方法 call(key, now: float) -> (value, hit: bool)。用"同一 key 的第一次 call 尚未返回前，第二次 call 视为并发"来模拟：可记录 in-flight 集合，当 get_fn 正在执行时（用可注入的 hook 或回调时机）到达的同 key 请求必须等待并复用结果。要求：1) 首次调用 get_fn 并缓存 (value, now)；hit=False；2) TTL 内后续调用直接返回缓存值，hit=True，不调 get_fn；3) 同一 key 的并发请求只调用一次 get_fn，全部拿到相同 value；4) get_fn 抛异常时清除该 key 的 in-flight 标记与缓存，下次可重试；5) 不同 key 互不阻塞，各自独立缓存。

【任务20】事务队列。实现 TxQueue：enqueue(msg) -> mid / ack(mid) / commit() -> sent_list / rollback() / pending_count()。要求：1) enqueue 的消息先入 pending，返回唯一 mid；2) commit 把 pending 全量转为 committed，返回本次发送列表，并清空 pending；3) rollback 丢弃 pending，不影响已 committed；4) ack(mid) 把消息标为已确认；重复 ack 同一 mid 无副作用；5) commit 后再 enqueue，新消息只在下次 commit 发送，不残留上次内容。

【任务21】定时调度补跑。实现 Scheduler：add(name, interval: float, now: float) / tick(now: float) -> list[str]。要求：1) tick 返回所有满足 now - last_run >= interval 的任务名，按 last_run 升序（早到期的先返回）；2) 某任务长期未 tick（错过多个周期）时，本次 tick 只返回一次，不重复；3) 任务函数（add 时可注入 fn，fn 抛异常）执行失败时不推进 last_run，下次 tick 仍会返回该任务；4) add 时 last_run 初始化为传入的 now；5) tick 不改变未到期任务的 last_run。

【任务22】脏标记传播。实现 ConfigStore：set(path: str, value) / mark_clean() / is_dirty() -> bool / flush() -> dict。要求：1) set 后置 dirty=True 并把变更记入 changes（path→value，同 path 多次 set 只保留最后一次）；2) flush 返回当前 changes 的副本，随后清空 changes 并把 dirty 置 False；3) flush 后再 set 不残留上一轮 path；4) mark_clean 只把 dirty 置 False，不清空 changes（下次 flush 仍返回全部变更）；5) 未发生任何 set 时 flush 返回空 dict 且 dirty 保持 False。

【任务23】令牌预约。实现 Reservoir(rate: float, burst: int)，方法 reserve(now: float, n: int) -> token_id|None / commit(token_id) / cancel(token_id) / expire(now: float) -> int。要求：1) reserve 立即检查并扣减 n 个额度（不足返回 None），返回唯一 token_id；2) commit 确认该预约，额度保持已扣；3) cancel 归还该预约的 n 个额度；4) expire(now) 按预约时刻 + 1/rate*n 判断超时，自动归还超时但未 commit/cancel 的预约，返回归还数量；5) 归还后可用额度不超过 burst；6) 重复 commit/cancel 同一 token_id 无副作用。

【任务24】路径重建。实现 Graph：add_edge(u, v, w: float) / shortest(src, dst) -> (dist: float, path: list)。要求：1) 返回 src 到 dst 的最短距离与路径（含端点）；2) 无路径返回 (float('inf'), [])；3) 前驱数组不得形成环，path 中节点不重复；4) 关键：连续两次 shortest 查询之间不得互相污染——前次查询的 visited/前驱状态不得影响后次结果；5) src == dst 返回 (0, [src])。

【任务25】水位线窗口聚合。实现 WindowAggregator(window: float, lateness: float)，方法 add(ts: float, value: float) / watermark(t: float) -> closed: list / query() -> dict。要求：1) add 按 ts 落入窗口 [floor(ts/window)*window, +window)；2) watermark(t) 推进水位，关闭 end <= t - lateness 的窗口，返回被关闭窗口的 (start, sum, count) 列表，每个窗口只关闭一次；3) 已关闭窗口再有事件到达则忽略，不重复输出；4) query() 只返回尚未关闭窗口的聚合值；5) 水位不得回退（传入更小的 t 不改变状态）。

【任务26】对象池借还。实现 ObjectPool(factory, max_size: int)，方法 borrow() / return_obj(obj) / stats() -> (in_use: int, idle: int)。要求：1) borrow 优先复用 idle 对象，无 idle 则调用 factory 新建；2) 池中对象总数（in_use + idle）不得超过 max_size，超出时 borrow 抛 RuntimeError；3) return_obj 归还对象，若对象有 reset() 方法则调用之，并加入 idle；4) 同一对象重复 return 不得使 idle 计数虚增；5) 未归还的对象计入 in_use，不计入 idle。

【任务27】两阶段写入。实现 TwoPhaseStore：prepare(key, value) -> txid / commit(txid) / rollback(txid) / get(key)。要求：1) prepare 后 get(key) 仍读到旧值（或 None），新值处于隔离态；2) commit 后 get(key) 读到新值；3) rollback 后 prepare 的值丢弃，get(key) 回到旧值；4) 同一 key 的多个 prepare 并发时，以 commit 发生的顺序决定最终值（后 commit 覆盖先 commit）；5) rollback 不存在的 txid 无副作用；6) commit/rollback 后该 txid 的隔离态必须清空，再次 commit 同一 txid 无副作用。

【任务28】会话超时回收。实现 SessionManager(ttl: float)，方法 create() -> sid / touch(sid, now: float) / get(sid, now: float) / sweep(now: float) -> list[str]。要求：1) get 时若 now - last_access > ttl 返回 None，但不删除会话；2) sweep 删除所有过期会话并返回其 sid 列表；3) touch(sid, now) 更新 last_access，使原本已过期但未被 sweep 的会话恢复可用；4) sweep 之后再 get 已删除 sid 返回 None；5) 重复 sweep 不重复返回同一 sid。

【任务29】路径复制更新。实现 Tree：set_path(path: list[str], value) -> version:int / get_path(path: list[str], version:int|None=None) / version() -> int。要求：1) 每次 set_path 产生新版本并返回版本号，version() 单调递增；2) 旧版本的 get_path 不受后续 set_path 影响（路径复制 / copy-on-write）：修改某路径后，用旧 version 查询该路径仍得旧值；3) 共享子树不得被原地修改；4) 连续 set 不同路径，各版本互不干扰；5) get_path 传 version=None 表示最新版本。

【任务30】可重入锁。实现 ReentrantLock：acquire(owner: str) / release(owner: str) / is_locked() -> bool / depth() -> int。要求：1) 同一 owner 可重复 acquire，depth 递增；2) release 只递减 depth，归零才真正释放（is_locked 变 False）；3) 已被他人持有时 acquire 抛 RuntimeError；4) 非持有者 release 抛 RuntimeError 且不改变 depth/is_locked；5) 完全释放后其他 owner 可 acquire；6) depth 永不为负。
````
