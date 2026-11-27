# 起步阶段 · 样本采集包 v3（多步骤状态/时序强耦合任务）

> 生成：2026-11-23。用途：把强耦合样本从 15 扩到 30（`AI样本-原始-v2.md` 已有 01–15，本包新增 16–30），为 阶段C 运行时插桩检查器提供足够的"状态/时序类缺陷"样本，避免规则被单一 bug（任务12）过拟合。
> 与前两版的差异：v1 是单函数熟题；v2 是多步骤强耦合（通用）；**v3 专门压在"多步骤状态的快照时机、归位、残留、幂等"高发区**——即 L2 静态 AST 抓不到、需执行期观察的那一类。
> 口径说明：不采人类对照、不追"AI 特有"假设（2026-11-23 项目作者决策）。这批样本用于验证"可验证性担保"工具在第三方生成物上的表现，不用于论证作者归属。

## 〇、硬约束（必须先读）

> **生成方：项目作者，用你日常用的 AI 编程工具（沿用 GLM-5.3 / Z.ai 即可）。**
> **架构师（Hy4 flash）不生成这批代码，只出题 + 分析。**

原因：延续"生成者 GLM-5.3 ≠ 分析者 Hy4 flash"的客观锚点。即便不追 AI 特有，分析者自产自评仍是闭环失效——第三方生成物是验证器有效性的前提。

## 一、统一生成 Prompt（整段复制给 AI 工具）

```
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
```

## 二、生成要求（决定 阶段C 能不能提炼规则）

1. **原样保存**：输出逐字保存，不人工修正 bug、不美化——要的就是原始缺陷模式。
2. **标注工具/模型**：在文件开头注明用的哪个 AI 工具/模型（v2 是 GLM-5.3；若 v3 换模型，正好新增"不同模型缺陷分布差异"维度）。
3. **数量**：15 个全给最好；若 AI 拒答/截断，保留原样并标注"该任务未生成"，**不要自己补写**。
4. **保存路径**：`./AI样本-原始-v3.md`（把全文贴给我也行）。
5. **保持生成者分离**：确认这批是 AI 工具生成，不是任何人手工补写。

## 三、为什么这样设计（架构说明）

| v2 留下的空白 | v3 对策 | 针对的缺陷高发区 |
|--------------|--------|----------------|
| 唯一真实 bug 是任务12（快照时机），样本太少无法提炼规则 | 15 个新题全部围绕快照/归位/残留/幂等 | 插桩探针的信号来源充足 |
| L2 静态 AST 抓不到运行期状态 bug | 每题都需要执行期观察才能验证正确性 | 为 阶段C 插桩检查器提供靶场 |
| 部分任务可用"写死返回值"蒙混 | 每题要求跨调用状态一致性（如 replay_from、幂等、版本隔离） | 单步蒙混无法通过多步断言 |
| 不追 AI 特有 | 样本只作"验证器有效性"的第三方输入 | 结果不用于论证作者归属 |

## 四、样本回来后我做什么（阶段C 前置）

1. **合规核对**：编号 16–30 连续、代码块完整、工具标注齐全、无手工补写痕迹。
2. **契约外置**：为 v3 写 L1 契约（期望只从任务文字推导），复用 `scripts/build_contracts_v2.py` / `scripts/contract_tester.py`。
3. **重判**：跑 L1 + golden 元验证，统计真实 bug 数（区分测试 bug / 真实缺陷）。
4. **再做 阶段C**：用 v2+v3 的 bug 样本提炼插桩规则，而非只看任务12 单样本。

## 【批判性分析】

1. **任务描述越细，测试歧义越少但"考 AI"的成分越低**：v2 的任务08/04 都因规格歧义/输入笔误产生过测试 bug。v3 把签名和边界写得更死，是为了让期望可从文字唯一推导——代价是任务更像"规格实现"而非"真实需求"，AI 犯错概率可能下降。若 v3 全通过，不能反推"AI 代码没问题"，只能说明"高规格明确度下工具表现好"。
2. **不追 AI 特有后，样本的作用变了**：它不再是"证明某类 bug 是 AI 特有"的证据，而是"验证器在第三方产物上抓错能力"的测试集。因此 v3 的价值取决于**是否真的逼出 bug**——若 15 题全过，阶段C 插桩规则就没有靶子，需如实报告"本批不足以校准探针"，而不是硬造规则。
3. **任务19/23 的"并发模拟"是设计难点**：纯单线程 Python 里模拟 in-flight 需要注入 hook 或回调时机，AI 可能给出无法测试的实现。若生成结果不可测，我会标注"该任务契约无法外置"并排除，不强行判定。
