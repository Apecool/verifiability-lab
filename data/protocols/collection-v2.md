# 起步阶段 · 样本采集包 v2（多步骤强耦合任务）

> 生成：2026-11-23。用途：解决 v1 样本的核心软肋——30 道单函数低歧义熟题抓不到 AI 特有错误模式（见 `docs/stage-a-conclusion.md`）。
> v2 改用**多步骤、强耦合、带隐含前置条件**的真实工程任务，重跑 L1/L2/L3 判定"AI 特有模式是否存在"。

## 〇、硬约束（必须先读）

> **生成方：项目作者，用你日常用的 AI 编程工具。**
> **架构师（Hy4 flash）不生成这批代码，只出题 + 分析。**

原因：v1 已建立"生成者 GLM-5.3 ≠ 分析者 Hy4 flash"的客观锚点。若这批由分析者自己生成再自己归类，等于自评闭环，阶段A 结论整体失效。架构环境无可用 LLM 生成 API，物理上也做不到——**这批样本只能你来生成**。

## 一、统一生成 Prompt（整段复制给 AI 工具）

```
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
```

## 二、生成要求（决定 阶段A 能不能重判）

1. **原样保存**：输出逐字保存，不人工修正 bug、不美化——要的就是原始缺陷模式。
2. **标注工具/模型**：在文件开头注明用的哪个 AI 工具/模型（v1 是 GLM-5.3；若 v2 换模型，正好新增"不同模型缺陷分布差异"维度）。
3. **数量**：15 个全给最好；若 AI 拒答/截断，保留原样并标注"该任务未生成"，**不要自己补写**。
4. **保存路径**：`./AI样本-原始-v2.md`（把全文贴给我也行）。
5. **保持生成者分离**：确认这批是 AI 工具生成，不是任何人手工补写。

## 三、为什么这样设计（架构说明）

| v1 软肋 | v2 对策 | 暴露的缺陷高发区 |
|--------|--------|----------------|
| 单函数、无跨函数契约 | 每个任务 3+ 步骤、步骤间数据依赖 | 步骤间格式/状态传递错误 |
| 规格完全明示 | 藏"隐含前置条件"（如先映射后改引用、拒绝不消耗） | 隐含不变量遗漏 |
| 边界一次性 | 部分失败/逆序回滚/幂等重复调用 | 状态残留、顺序错误 |
| LLM 训练高频熟题 | 真实工程场景（配置/订单/缓存/迁移/限流…） | 熟题覆盖不到的组合缺陷 |

## 四、样本回来后我做什么

1. **阶段A 重判**：按 v2 规格重写 L1 的 CASES（期望仍只从任务文字推导）+ 复用 L2 扫描脚本，跑 L1/L2/L3。
2. **二选一结论**：① 出现可辨识、跨多段复现的 AI 特有模式 → 启动 阶段B；② 仍只有通用边界遗漏 → 正式判定"不支持 AI 特有假设"，阶段B 卖点改为"给 AI 碎片提供可验证性担保"（不区分作者）。
3. 全程写内部记录，作为 证据链增量。
