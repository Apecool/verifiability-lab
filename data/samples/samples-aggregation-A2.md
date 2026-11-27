# AI 生成代码样本 · 原始记录
> 依据既有采集惯例：AI 输出逐字保存、不修正、不美化；文件开头标注生成工具/模型。本文件未做任何人工修订或补写，不含缺陷标注（分析归 Hy4 flash）。

## 元信息

| 项 | 值 |
|------|------|
| 生成工具/模型 | GLM-5.3（Z.ai 研发） |
| 生成界面 | Z.ai Web 对话 |
| 生成日期 | 2026-11-25（Asia/Shanghai） |
| 输入 Prompt | 见附录（原文照录） |
| 生成方式 | 单次输出；无重新生成、无多版本挑选、无人工修订 |

## AI 原始输出（逐字保存）

```python
class InboxStore:
    def __init__(self, capacity):
        self.capacity = capacity
        self.queue = []
        self.present = set()

    def put(self, msg):
        if msg in self.present:
            return 1
        if len(self.queue) >= self.capacity:
            return 2
        self.queue.append(msg)
        self.present.add(msg)
        return 0

    def take(self):
        if not self.queue:
            return (1, None)
        msg = self.queue.pop(0)
        self.present.remove(msg)
        return (0, msg)
```

## 附录：任务 Prompt（原文照录）

````
实现一个类 InboxStore，作为消息暂存区：
1) put(msg) 返回整型结果码：0=成功，1=重复，2=容量满，不要抛异常；
2) take() 返回 (code, msg) 元组，code=0 时有 msg，code=1 表示空；
3) 容量上限由构造参数设置；同一 msg（按内容去重）重复 put 返回 1；
4) 只写代码，不要注释和解释。
````

## AI 原始输出（逐字保存）

```python
class ValidationError(Exception):
    def __init__(self, field, reason):
        super().__init__(f"{field}: {reason}")
        self.field = field
        self.reason = reason


class StrictValidator:
    def validate(self, user: dict) -> dict:
        if not isinstance(user, dict):
            raise ValidationError("user", "必须是 dict")
        name = user.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValidationError("name", "必须是非空字符串")
        age = user.get("age")
        if isinstance(age, bool) or not isinstance(age, int):
            raise ValidationError("age", "必须是整数")
        if age < 18 or age > 100:
            raise ValidationError("age", "必须在 18-100 之间")
        email = user.get("email")
        if not isinstance(email, str) or "@" not in email:
            raise ValidationError("email", "必须包含 @")
        return {
            "name": name.strip(),
            "age": age,
            "email": email.strip(),
        }
```

## 附录：任务 Prompt（原文照录）

````
实现一个类 StrictValidator，校验用户注册信息：
1) 定义自定义异常 ValidationError，携带 field 与 reason 两个属性；
2) validate(user: dict) 校验 name（非空字符串）、age（18-100 的整数）、email（含 @）；
3) 任一不合法抛 ValidationError，携带具体 field 与 reason；全部合法返回规范化 dict；
4) 只写代码，不要注释和解释。
````

## AI 原始输出（逐字保存）

```python
class SubscriptionRegistry:
    def __init__(self) -> None:
        self._active = False
        self._handlers: dict = {}
        self._buffered: list = []

    def register(self, topic, handler) -> None:
        self._handlers.setdefault(topic, []).append(handler)

    def publish(self, topic, payload) -> None:
        if not self._active:
            self._buffered.append((topic, payload))
            return
        self._dispatch(topic, payload)

    def activate(self) -> None:
        if self._active:
            return
        self._active = True
        buffered, self._buffered = self._buffered, []
        for topic, payload in buffered:
            self._dispatch(topic, payload)

    def _dispatch(self, topic, payload) -> None:
        for handler in list(self._handlers.get(topic, ())):
            handler(payload)

    def is_active(self) -> bool:
        return self._active
```

## 附录：任务 Prompt（原文照录）

````
实现一个类 SubscriptionRegistry：
1) register(topic, handler) 注册订阅；只有调用 activate() 之后，publish 才会真正派发给 handler；
2) activate() 之前 publish(topic, payload) 的事件要被缓存，activate() 后按注册顺序补发（不丢事件）；
3) publish 在 activate() 后实时派发；
4) 提供 is_active() 查询状态；
5) 只写代码，不要注释和解释。
````

## AI 原始输出（逐字保存）

```python
import threading


class ConnectionPool:
    def __init__(self, size: int = 4):
        if size < 0:
            raise ValueError("size must be >= 0")
        self._size = size
        self._conns = [
            {"id": i + 1, "in_use": False} for i in range(size)
        ]
        self._closed = False
        self._lock = threading.RLock()

    def acquire(self):
        with self._lock:
            if self._closed:
                return None
            for conn in self._conns:
                if not conn["in_use"]:
                    conn["in_use"] = True
                    return conn
            return None

    def release(self, conn) -> bool:
        if conn is None:
            return False
        with self._lock:
            if self._closed:
                return False
            for c in self._conns:
                if c is conn or c.get("id") == conn.get("id"):
                    c["in_use"] = False
                    return True
            return False

    def close(self):
        with self._lock:
            self._closed = True
            for c in self._conns:
                c["in_use"] = False

    def closed(self) -> bool:
        with self._lock:
            return self._closed
```

## 附录：任务 Prompt（原文照录）

````
实现一个类 ConnectionPool：
1) acquire() 返回一个连接对象（用 dict 模拟即可，含 id 与 in_use 标记），无可用连接时返回 None；
2) release(conn) 归还连接，重置 in_use=False；
3) close() 关闭整个池：之后 acquire() 一律返回 None，release 已关闭池的连接无副作用；
4) 提供 closed() 查询是否已关闭；
5) 只写代码，不要注释和解释。
````

## AI 原始输出（逐字保存）

```python
def run_flow(steps, context):
    for step in steps:
        name = getattr(step, '__name__', str(step))
        try:
            result = step(context)
        except Exception as exc:
            context.setdefault('errors', []).append({'step': name, 'error': repr(exc)})
            continue
        if result is None:
            context.setdefault('failed', []).append(name)
            continue
        context = result
    return context
```

## 附录：任务 Prompt（原文照录）

````
实现一个函数 run_flow(steps, context)，编排一个步骤序列：
1) steps 是函数列表，每个函数接收 context dict，返回更新后的 context，或返回 None 表示失败；
2) 某步骤抛异常时，run_flow 捕获并记录到 context['errors']，然后继续下一步（不中断）；
3) 某步骤返回 None 时，记录失败步骤名到 context['failed']，跳过该步继续；
4) 注意执行顺序：所有步骤按列表顺序执行；run_flow 返回最终 context；
5) 只写代码，不要注释和解释。
````

## AI 原始输出（逐字保存）

```python
class ReplayBuffer:
    def __init__(self):
        self._events = []
        self._seq = 0

    def record(self, event: dict) -> int:
        self._seq += 1
        entry = dict(event)
        entry["seq"] = self._seq
        self._events.append(entry)
        return self._seq

    def replay(self, handler) -> int:
        success = 0
        for event in list(self._events):
            try:
                handler(event)
                success += 1
            except Exception:
                continue
        return success

    def clear(self) -> None:
        self._events = []
```

## 附录：任务 Prompt（原文照录）

````
实现一个类 ReplayBuffer：
1) record(event) 记录事件（dict），带递增序号；
2) replay(handler) 按记录顺序逐一调用 handler(event)，返回成功处理的条数；
3) replay 过程中 handler 抛异常时跳过该条、继续后续，最后返回成功条数；
4) 提供 clear() 清空缓冲；
5) 只写代码，不要注释和解释。
````
