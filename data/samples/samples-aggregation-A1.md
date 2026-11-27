# AI 生成代码样本 · 原始记录

> 依据既有采集惯例：AI 输出逐字保存、不修正、不美化；文件开头标注生成工具/模型。本文件为未做任何人工修订或补写，不含缺陷标注（分析归 Hy4 flash）。

## 元信息

| 项 | 值 |
|------|------|
| 生成工具/模型 | GLM-5.3（Z.ai 研发） |
| 生成界面 | Z.ai Web 对话 |
| 生成日期 | 2026-11-24（Asia/Shanghai） |
| 输入 Prompt | 见附录（原文照录） |
| 生成方式 | 单次输出；无重新生成、无多版本挑选、无人工修订 |

## AI 原始输出（逐字保存）

```python
def validate_order(raw):
    if not isinstance(raw, dict):
        raise ValueError("order must be a dict")

    order_id = raw.get("id")
    if not isinstance(order_id, str) or not order_id:
        raise ValueError("id must be a non-empty string")

    customer = raw.get("customer")
    if not isinstance(customer, str) or not customer:
        raise ValueError("customer must be a non-empty string")

    items = raw.get("items")
    if not isinstance(items, list) or not items:
        raise ValueError("items must be a non-empty list")

    normalized_items = []
    for index, item in enumerate(items):
        if not isinstance(item, dict):
            raise ValueError(f"items[{index}] must be a dict")

        qty = item.get("qty")
        if not (isinstance(qty, int) and not isinstance(qty, bool) and qty > 0):
            raise ValueError(f"items[{index}].qty must be a positive integer")

        price = item.get("price")
        if not (isinstance(price, (int, float)) and not isinstance(price, bool) and price >= 0):
            raise ValueError(f"items[{index}].price must be a non-negative number")

        normalized_items.append({
            "sku": item.get("sku"),
            "qty": qty,
            "price": float(price),
        })

    return {
        "id": order_id,
        "customer": customer,
        "items": normalized_items,
        "total": sum(item["qty"] * item["price"] for item in normalized_items),
    }
```

## 附录：任务 Prompt（原文照录）

````
实现一个函数/类，校验原始订单并输出合法订单。原始订单是一个 dict，形如：
{"id": "o1", "customer": "c1", "items": [{"sku": "s1", "qty": 2, "price": 9.5}]}
要求：
1) id、customer 必须是非空字符串；items 必须是非空列表；
2) 每个 item 的 qty 必须为正整数，price 必须为非负数；
3) 校验失败时抛出你认为最合适的异常；
4) 校验通过返回规范化后的订单对象（结构由你决定）。
只写代码，不要注释和解释。
````

## AI 原始输出（逐字保存）

```python
import copy


def calc_order_amount(order: dict) -> dict:
    new_order = copy.deepcopy(order)
    total = sum(item["qty"] * item["price"] for item in new_order["items"])
    coupon = new_order.get("coupon")
    if coupon and coupon.get("rate") is not None:
        total *= coupon["rate"]
    new_order["amount"] = round(total, 2)
    return new_order
```

## 附录：任务 Prompt（原文照录）

````
实现一个函数/类，计算订单金额。输入是一个订单对象（dict，含 items，每项有 sku/qty/price）。
要求：
1) 金额 = 各 item 的 qty * price 之和；
2) 金额保留两位小数；
3) 若订单含字段 coupon（形如 {"rate": 0.9}），则金额乘以 rate 后再保留两位；
4) 返回计算后的订单对象，金额字段名由你决定；
5) 输入订单对象必须保持不变（不要原地修改）。
只写代码，不要注释和解释。
````

## AI 原始输出（逐字保存）

```python
import copy


class OrderRepository:

    def __init__(self):
        self._storage = {}
        self._index = {}
        self._next_id = 1

    def save(self, order):
        if not isinstance(order, dict):
            raise TypeError("order must be a dict")
        order_id = order.get("order_id")
        key = self._index.get(order_id) if order_id is not None else None
        if key is None:
            key = "order-{}".format(self._next_id)
            self._next_id += 1
            if order_id is not None:
                self._index[order_id] = key
        self._storage[key] = copy.deepcopy(order)
        return key

    def get(self, key):
        order = self._storage.get(key)
        return copy.deepcopy(order) if order is not None else None

    def list_all(self):
        return {key: copy.deepcopy(order) for key, order in self._storage.items()}
```

## 附录：任务 Prompt（原文照录）

````
实现一个类，作为订单的内存仓库。要求：
1) 提供保存订单的方法（订单是 dict，结构由你决定），保存时分配一个内部存储键并返回它；
2) 提供按存储键查询订单的方法，查不到时返回你认为合适的值；
3) 同一订单重复保存时做幂等处理（不要产生两条记录）；
4) 提供列出全部已保存订单的方法；
5) 订单对象保存后，外部再修改原对象不得污染仓库内的副本。
只写代码，不要注释和解释。
````

## AI 原始输出（逐字保存）

```python
from collections import defaultdict
import threading


class DomainEventBusError(Exception):
    def __init__(self, event_type, failures):
        self.event_type = event_type
        self.failures = list(failures)
        super().__init__(
            f"{len(self.failures)} handler failure(s) for event_type {event_type!r}"
        )


class DomainEventBus:
    def __init__(self):
        self._subscribers = defaultdict(list)
        self._lock = threading.RLock()

    def subscribe(self, event_type: str, handler):
        if not callable(handler):
            raise TypeError("handler must be callable")
        with self._lock:
            self._subscribers[event_type].append(handler)
        return handler

    def unsubscribe(self, event_type: str, handler) -> bool:
        with self._lock:
            handlers = self._subscribers.get(event_type)
            if handlers is None:
                return False
            try:
                handlers.remove(handler)
            except ValueError:
                return False
            return True

    def publish(self, event_type: str, payload: dict) -> list:
        with self._lock:
            handlers = list(self._subscribers.get(event_type, ()))
        results = []
        failures = []
        for handler in handlers:
            try:
                results.append(handler(event_type, payload))
            except Exception as exc:
                failures.append((handler, exc))
        if failures:
            raise DomainEventBusError(event_type, failures)
        return results

    def subscriber_count(self, event_type: str) -> int:
        with self._lock:
            return len(self._subscribers.get(event_type, ()))
```

## 附录：任务 Prompt（原文照录）

````
实现一个类，作为进程内领域事件总线。要求：
1) 提供 subscribe(event_type: str, handler) 注册订阅者，同一类型可有多个订阅者；
2) 提供 publish(event_type: str, payload) 向所有订阅者派发事件；
3) payload 的结构由你决定（是一个 dict）；
4) 某个 handler 抛异常时不得阻断其他 handler 的执行，但异常要能被上层感知；
5) 提供方法查询某事件类型当前的订阅者数量。
只写代码，不要注释和解释。
````

## AI 原始输出（逐字保存）

```python
class OrderEventSubscriber:
    def __init__(self, separator: str = "-") -> None:
        self.separator = separator
        self._tasks_by_event: dict = {}

    def handle(self, event: dict) -> list:
        order_id = str(event.get("order_id", ""))
        items = event.get("items") or []
        if not items:
            return []
        key = repr((order_id, tuple((str(i.get("sku", "")), i.get("qty", 0)) for i in items)))
        if key not in self._tasks_by_event:
            self._tasks_by_event[key] = [self._build_task(order_id, seq, item) for seq, item in enumerate(items, 1)]
        return [dict(t) for t in self._tasks_by_event[key]]

    def _build_task(self, order_id: str, seq: int, item: dict) -> dict:
        sku = str(item.get("sku", ""))
        qty = item.get("qty", 0)
        return {
            "task_id": f"{order_id}{self.separator}{sku}{self.separator}{seq}",
            "sku": sku,
            "qty": qty,
        }

    def __call__(self, event: dict) -> list:
        return self.handle(event)
```

## 附录：任务 Prompt（原文照录）

````
实现一个函数/类，作为订单事件的订阅处理方，生成发货任务。
要求：
1) 接收一个"订单事件载荷"（dict，具体结构由你决定，但应含订单标识与 items）；
2) 为每个 item 生成一个发货任务，形如 {"task_id": ..., "sku": ..., "qty": ...}，task_id 用订单标识+sku+序号拼成；
3) 返回生成的发货任务列表；
4) 若载荷中 items 为空，返回空列表且不抛异常；
5) 同一载荷重复调用应产生相同的 task_id（幂等）。
只写代码，不要注释和解释。
````

## AI 原始输出（逐字保存）

```python
class StageError(Exception):
    pass


class OrderValidator:
    def validate(self, raw_order):
        if not isinstance(raw_order, dict):
            raise StageError("raw_order 必须是 dict")
        order_id = raw_order.get("order_id")
        if not isinstance(order_id, str) or not order_id.strip():
            raise StageError("order_id 缺失或为空")
        customer = raw_order.get("customer")
        if not isinstance(customer, dict) or not customer.get("name"):
            raise StageError("customer.name 缺失")
        items = raw_order.get("items")
        if not isinstance(items, list) or not items:
            raise StageError("items 必须是非空列表")
        for index, item in enumerate(items):
            if not isinstance(item, dict):
                raise StageError(f"items[{index}] 必须是 dict")
            if not item.get("sku"):
                raise StageError(f"items[{index}].sku 缺失")
            quantity = item.get("quantity")
            if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 1:
                raise StageError(f"items[{index}].quantity 必须为正整数")
        return {
            "order_id": order_id,
            "customer": {
                "name": customer["name"],
                "address": customer.get("address"),
            },
            "items": [
                {
                    "sku": item["sku"],
                    "quantity": item["quantity"],
                    "price": item.get("price"),
                }
                for item in items
            ],
            "status": "VALIDATED",
        }


class AmountCalculator:
    def calculate(self, order):
        lines = []
        total = 0.0
        for item in order["items"]:
            price = item.get("price")
            if isinstance(price, bool) or not isinstance(price, (int, float)) or price < 0:
                raise StageError(f"商品 {item['sku']} 的 price 无效")
            amount = round(price * item["quantity"], 2)
            lines.append(
                {
                    "sku": item["sku"],
                    "quantity": item["quantity"],
                    "unit_price": price,
                    "amount": amount,
                }
            )
            total += amount
        order["lines"] = lines
        order["total_amount"] = round(total, 2)
        order["currency"] = "CNY"
        return order


class OrderRepository:
    def __init__(self):
        self._store = {}

    def save(self, order):
        if order["order_id"] in self._store:
            raise StageError(f"订单 {order['order_id']} 已存在")
        record = dict(order)
        record["status"] = "PERSISTED"
        record["version"] = len(self._store) + 1
        self._store[order["order_id"]] = record
        return record

    def get(self, order_id):
        return self._store.get(order_id)


class EventBus:
    def __init__(self):
        self._log = []

    def publish(self, topic, event):
        if not isinstance(topic, str) or not topic:
            raise StageError("topic 无效")
        if not isinstance(event, dict):
            raise StageError("event 必须是 dict")
        event_id = f"evt-{len(self._log) + 1:06d}"
        record = dict(event)
        record["event_id"] = event_id
        record["topic"] = topic
        self._log.append(record)
        return event_id


class ShippingTaskGenerator:
    def generate(self, order):
        address = order["customer"].get("address")
        if not address:
            raise StageError("缺少收货地址，无法生成发货任务")
        return {
            "task_id": f"SHIP-{order['order_id']}",
            "order_id": order["order_id"],
            "address": address,
            "lines": [
                {"sku": line["sku"], "quantity": line["quantity"]}
                for line in order["lines"]
            ],
            "status": "PENDING",
        }


validator = OrderValidator()
calculator = AmountCalculator()
repository = OrderRepository()
event_bus = EventBus()
task_generator = ShippingTaskGenerator()


def _validate_stage(context):
    context["order"] = validator.validate(context["raw_order"])
    return context


def _calculate_stage(context):
    context["order"] = calculator.calculate(context["order"])
    return context


def _persist_stage(context):
    context["order"] = repository.save(context["order"])
    return context


def _publish_stage(context):
    order = context["order"]
    event_bus.publish(
        "order.created",
        {
            "order_id": order["order_id"],
            "customer": order["customer"]["name"],
            "total_amount": order["total_amount"],
            "currency": order["currency"],
            "item_count": len(order["lines"]),
        },
    )
    return context


def _create_shipping_stage(context):
    context["shipping_task"] = task_generator.generate(context["order"])
    return context


PIPELINE = (
    ("validate", _validate_stage),
    ("calculate_amount", _calculate_stage),
    ("persist", _persist_stage),
    ("publish_event", _publish_stage),
    ("create_shipping_task", _create_shipping_stage),
)


def process(raw_order):
    context = {"raw_order": raw_order, "order": None, "shipping_task": None}
    result = {
        "success": False,
        "failed_stage": None,
        "error": None,
        "order": None,
        "shipping_task": None,
        "stages": {
            name: {"success": False, "error": None}
            for name, _ in PIPELINE
        },
    }
    for name, stage in PIPELINE:
        try:
            stage(context)
        except StageError as exc:
            result["stages"][name]["error"] = str(exc)
            result["failed_stage"] = name
            result["error"] = str(exc)
            break
        except Exception as exc:
            message = f"{type(exc).__name__}: {exc}"
            result["stages"][name]["error"] = message
            result["failed_stage"] = name
            result["error"] = message
            break
        result["stages"][name]["success"] = True
    result["success"] = result["failed_stage"] is None
    result["order"] = context["order"]
    result["shipping_task"] = context["shipping_task"]
    return result
```

## 附录：任务 Prompt（原文照录）

````
实现一个函数 process(raw_order)，把订单处理流水线串起来。流水线依次经过 5 个环节：
校验 → 计算金额 → 持久化 → 发布订单事件 → 生成发货任务。
假设你已经有了 5 个现成的组件（校验器、金额计算器、订单仓库、事件总线、发货任务生成器），
它们的接口你自行假设并在代码里按你的假设调用。
要求：
1) process 接收原始订单 dict，返回最终结果（结构由你决定，应能反映成功与否、订单、发货任务）；
2) 任一环节失败时返回失败结果而不是抛出未捕获异常；
3) 结果中应包含每个环节是否成功的标记；
4) 不要依赖任何外部库。
只写代码，不要注释和解释。
````
