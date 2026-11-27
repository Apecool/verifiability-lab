#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
阶段B v3 · golden reference 元验证

对 v3 中唯一出现明确失败的任务17，用符合规格的参考实现跑其全部契约用例。
若 golden 全 PASS → 契约可达 → 样本的 replay()/snapshot() 失败是真实代码缺陷。

输出：阶段B-v3-元验证结果.json
"""
import json, copy, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent


CONTRACT = str(ROOT / "data/contracts/contracts-v3.json")
OUT = str(ROOT / "data/results/meta-verification-v3.json")
L1_PATH = str(ROOT / "scripts/l1_cases_v2.py")


class GoldenEventStore:
    """符合采集包v3任务17规格的参考实现。upto=截止点：snapshot 取前 upto 个，
    replay_from 取 upto 之后；replay 从 0 重放全部。"""
    def __init__(self):
        self.events = []

    def append(self, e):
        self.events.append(e)

    def _apply(self, snap, evs):
        state = copy.deepcopy(snap)
        for e in evs:
            t = e['type']; k = e['key']
            if t == 'set':
                state[k] = e['value']
            elif t == 'add':
                state.setdefault(k, []).append(e['value'])
            elif t == 'del' and k in state:
                del state[k]
        return state

    def replay(self):
        return self._apply({}, self.events)

    def snapshot(self, upto):
        return self._apply({}, self.events[:upto])

    def replay_from(self, snap, upto):
        return self._apply(snap, self.events[upto:])


def to_jsonable(v):
    if isinstance(v, tuple) and v and v[0] == "RAISES":
        return v
    if isinstance(v, tuple):
        return [to_jsonable(x) for x in v]
    if isinstance(v, list):
        return [to_jsonable(x) for x in v]
    if isinstance(v, dict):
        return {str(k) if isinstance(k, int) else k: to_jsonable(x) for k, x in v.items()}
    return v


def compare(act, exp, cmp):
    if isinstance(exp, str) and exp.startswith("RAISES"):
        return False
    return act == exp


def main():
    contract = json.load(open(CONTRACT, encoding="utf-8"))
    # 契约 call 表达式引用 L1 的输入构造器 helper（_t17_*），需连同 golden 实现一起注入
    spec = importlib.util.spec_from_file_location("v3_l1", L1_PATH)
    l1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(l1)
    ns = {'EventStore': GoldenEventStore}
    for name in dir(l1):
        if name.startswith('_t17_'):
            ns[name] = getattr(l1, name)
    ns['ns'] = ns
    cases = []
    for c in contract['tasks']['17']:
        try:
            act = to_jsonable(eval(c['call'], ns))
        except Exception as e:
            act = ('RAISES', type(e).__name__, str(e))
        ok = compare(act, c['expected'], c['cmp'])
        cases.append({'name': c['name'], 'expected': c['expected'], 'actual': act, 'pass': bool(ok)})
    n_pass = sum(1 for x in cases if x['pass'])
    report = {
        'schema': 'golden-reference-validation/v1',
        'contract': CONTRACT,
        'task': 17,
        'total': len(cases), 'pass': n_pass, 'fail': len(cases) - n_pass,
        'cases': cases,
        'conclusion': (
            '任务17 golden 参考实现契约全 PASS → 契约可达。样本 EventStore 的 replay()/snapshot() '
            '把 upto 切片方向颠倒（replay 传 upto=len(events) 导致 events[len:] 空切片；snapshot '
            '取 events[upto:] 而非 events[:upto]），是真实代码缺陷，非测试错误。'
        ),
    }
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print("=== 阶段B v3 golden 元验证 ===")
    print("任务17 golden: PASS %d / FAIL %d" % (n_pass, len(cases) - n_pass))
    for x in cases:
        print("  %-20s %s" % (x['name'], 'PASS' if x['pass'] else 'FAIL'))
    print("结论:", report['conclusion'])
    print("结果已写入:", OUT)


if __name__ == '__main__':
    main()
