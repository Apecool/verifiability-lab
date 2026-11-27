#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
阶段B · 契约构建器：把 L1 v2 的 CASES 外置为自包含 JSON 契约。

方法：用 AST 从已批准的 阶段A-v2-契约测试.py 精确提取每个用例的
      call 表达式（lambda body / helper 调用），期望值/比较器/假设/
      规格依据原样带出。产物 JSON 不引用任何 L1 代码，可独立执行。

输出：阶段B-契约集-v2.json
"""
import ast, inspect, importlib.util, json, textwrap
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent


L1_PATH = str(ROOT / "scripts/l1_cases_v2.py")
OUT = str(ROOT / "data/contracts/contracts-v2.json")
SAMPLE = "samples-v2-coupling.md"


def load_l1():
    spec = importlib.util.spec_from_file_location("l1_contract_src", L1_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def extract_call(fn):
    """从 lambda / helper 函数提取可在命名空间求值的调用表达式字符串。"""
    if fn.__name__ == "<lambda>":
        src = textwrap.dedent(inspect.getsource(fn))
        tree = ast.parse(src)
        lam = next(n for n in ast.walk(tree) if isinstance(n, ast.Lambda))
        return ast.get_source_segment(src, lam.body)
    # helper 函数：调用名(ns)
    return "%s(ns)" % fn.__name__


def main():
    l1 = load_l1()
    contract = {
        "schema": "contract-driven-tester/v1",
        "source": "阶段A-v2-契约测试.py 的 CASES 经 AST 外置（2026-11-23）",
        "sample": SAMPLE,
        "note": "期望值以 JSON 序列化；Python tuple 会转成 JSON array，执行器归一化后比较。",
        "tasks": {},
    }
    total = 0
    for task in sorted(l1.CASES):
        entries = []
        for case in l1.CASES[task]:
            entries.append({
                "name": case["name"],
                "call": extract_call(case["fn"]),
                "expected": case["exp"],
                "cmp": case["cmp"],
                "assumption": case["assumption"],
                "note": case["note"],
            })
            total += 1
        contract["tasks"][str(task)] = entries
    contract["total_cases"] = total

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(contract, f, ensure_ascii=False, indent=2)

    print("契约外置完成:", OUT)
    print("任务数:", len(contract["tasks"]), "用例总数:", total)
    # 抽样展示（含 lambda 与 helper 两类）
    for t in ("1", "6", "13"):
        print("  任务%s首例 call: %s" % (t, contract["tasks"][t][0]["call"]))


if __name__ == "__main__":
    main()
