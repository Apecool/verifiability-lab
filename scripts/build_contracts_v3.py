#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
阶段B · 契约构建器 v3：把 阶段A-v3-契约测试.py 的 CASES 外置为自包含 JSON 契约。
沿用 v2 的 AST 提取逻辑，仅改源文件/输出路径与任务范围（16-30）。
"""
import ast, inspect, importlib.util, json, textwrap
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent


L1_PATH = str(ROOT / "scripts/l1_cases_v2.py")
OUT = str(ROOT / "data/contracts/contracts-v3.json")
SAMPLE = "samples-v3-state-timing.md"


def load_l1():
    spec = importlib.util.spec_from_file_location("l1_v3", L1_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def extract_call(fn):
    if fn.__name__ == "<lambda>":
        src = textwrap.dedent(inspect.getsource(fn))
        tree = ast.parse(src)
        lam = next(n for n in ast.walk(tree) if isinstance(n, ast.Lambda))
        return ast.get_source_segment(src, lam.body)
    return "%s(ns)" % fn.__name__


def main():
    l1 = load_l1()
    contract = {
        "schema": "contract-driven-tester/v1",
        "source": "阶段A-v3-契约测试.py 的 CASES 经 AST 外置（2026-11-24）",
        "sample": SAMPLE,
        "note": "期望值以 JSON 序列化；tuple 转 array。任务16-30。",
        "tasks": {},
    }
    total = 0
    for task in sorted(l1.CASES):
        entries = []
        for case in l1.CASES[task]:
            entries.append({
                "name": case["name"], "call": extract_call(case["fn"]),
                "expected": case["exp"], "cmp": case["cmp"],
                "assumption": case["assumption"], "note": case["note"],
            })
            total += 1
        contract["tasks"][str(task)] = entries
    contract["total_cases"] = total
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(contract, f, ensure_ascii=False, indent=2)
    print("契约外置完成:", OUT)
    print("任务数:", len(contract["tasks"]), "用例总数:", total)
    for t in ("16", "17", "30"):
        print("  任务%s首例 call: %s" % (t, contract["tasks"][t][0]["call"]))


if __name__ == "__main__":
    main()
