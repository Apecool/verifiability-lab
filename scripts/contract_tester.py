#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
阶段B · 通用契约测试器（Contract-Driven Tester）

输入：契约 JSON（期望值显式声明）+ 样本 MD（AI 生成代码）
输出：标准化报告 JSON + Markdown

方法：
1. 从样本原文解析代码，每段 exec 到独立命名空间；
2. 逐契约用例 eval call 表达式（在注入 helper 的命名空间），实际结果由 Python 给出；
3. 用契约里的 expected/cmp 判定；assumption 用例单列不计入明确错误；
4. 期望值从 JSON 读入，tuple 被序列化成 array——归一化比较器把实际 tuple 转成 list 对齐。

边界（诚实声明）：
- 契约的 call 表达式里可能引用 helper（如 _t06_all_ok），这些是"输入构造器"，
  从 阶段A-v2-契约测试.py 导入。它们只构造输入/收集调用序列，不含被测逻辑，
  也不决定期望——期望完全来自契约 JSON。helper 属于执行器的一部分。
- 命名空间注入是精确的：用 AST 提取每个 call 表达式真正引用的自由符号，
  只从 helper 模块注入这些符号；不把 C/compare/run/disp 等执行器内部函数
  误注入样本命名空间（当前样本无同名冲突，但该策略不依赖这一侥幸）。
- 本测试器不"发现"契约外的期望，覆盖度见报告。

用法：python3 阶段B-契约测试器.py [样本路径] [契约路径] [输出前缀]
"""
import re, json, sys, ast, builtins, importlib.util
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent


DEFAULT_SAMPLE = str(ROOT / "data/samples/samples-v2-coupling.md")
DEFAULT_CONTRACT = str(ROOT / "data/contracts/contracts-v2.json")
DEFAULT_PREFIX = str(ROOT / "data/results/contract-run-v2")
L1_PATH = str(ROOT / "scripts/l1_cases_v2.py")


def parse_samples(path):
    text = open(path, encoding="utf-8").read()
    body = text.split("## AI 原始输出", 1)[1].split("## 附录", 1)[0]
    pat = re.compile(r"【任务(\d{2})】([^\n]+)\n\n```python\n(.*?)\n```", re.S)
    return {int(m.group(1)): {"spec": m.group(2).strip(), "code": m.group(3)}
            for m in pat.finditer(body)}


def load_helpers(path):
    """导入 L1 里的输入构造器 helper（仅 call 表达式引用，非被测逻辑）。"""
    spec = importlib.util.spec_from_file_location("l1_helpers", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def free_names(expr):
    """用 AST 提取 call 表达式里真正自由引用的 Name（Load 上下文）。

    排除内建名与 ns（ns 通过自引用单独注入）。相比遍历 dir(helpers) 的宽泛注入，
    这里只注入表达式实际需要的符号，避免执行器内部函数污染样本命名空间。
    字符串字面量里的词（如 'He said "Hi"' 中的 Hi）不会被误当成符号。
    """
    try:
        tree = ast.parse(expr, mode="eval")
    except SyntaxError:
        return set()
    return {n.id for n in ast.walk(tree)
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)
            and n.id != "ns" and not hasattr(builtins, n.id)}


def to_jsonable(v):
    """把实际结果里的 tuple 递归转成 list，与 JSON 期望对齐；RAISES 保留 tuple 供识别。"""
    if isinstance(v, tuple) and v and v[0] == "RAISES":
        return v
    if isinstance(v, tuple):
        return [to_jsonable(x) for x in v]
    if isinstance(v, list):
        return [to_jsonable(x) for x in v]
    if isinstance(v, dict):
        # 契约 JSON 会把整数 dict key 序列化成字符串（如窗口 start {0:..}→{'0':..}），
        # 实际结果需做同样归一化才能比较。字符串 key 不变；v2 用例全为字符串 key，不受影响。
        return {str(k) if isinstance(k, int) else k: to_jsonable(x) for k, x in v.items()}
    return v


def compare(act, exp, cmp):
    if isinstance(exp, str) and exp.startswith("RAISES"):
        if not (isinstance(act, list) and act and act[0] == "RAISES") and not \
           (isinstance(act, tuple) and act and act[0] == "RAISES"):
            return False
        if exp == "RAISES":
            return True
        want = exp.split(":", 1)[1] if ":" in exp else None
        return want is None or (len(act) > 1 and act[1] == want)
    if isinstance(act, (tuple, list)) and act and act[0] == "RAISES":
        return False
    if cmp == "eq":
        return act == exp
    return False


def disp(v):
    if isinstance(v, (tuple, list)) and v and v[0] == "RAISES":
        return "RAISES:" + ":".join(str(x) for x in v[1:])
    return repr(v)


def run(sample_path, contract_path, prefix, helper_path=None):
    contract = json.load(open(contract_path, encoding="utf-8"))
    samples = parse_samples(sample_path)
    helpers = load_helpers(helper_path or L1_PATH)

    results = []
    for tkey in sorted(contract["tasks"], key=int):
        task = int(tkey)
        ns = {}
        exec(samples[task]["code"], ns)
        # 精确注入：只注入本任务契约 call 表达式真正引用的 helper 符号。
        # 不遍历 dir(helpers)，避免 C/compare/run/disp/parse_samples 等执行器函数
        # 误入样本命名空间覆盖被测符号。
        needed = set()
        for case in contract["tasks"][tkey]:
            needed |= free_names(case["call"])
        for name in sorted(needed):
            if hasattr(helpers, name):
                ns[name] = getattr(helpers, name)
            else:
                print("警告: 任务%d 的 call 引用了 helper 中不存在的符号 %s" % (task, name))
        # call 表达式由 lambda body 提取，形如 ns['func'](...)，需要 ns 自引用
        ns["ns"] = ns
        for case in contract["tasks"][tkey]:
            try:
                act_raw = eval(case["call"], ns)
                act = to_jsonable(act_raw)
            except Exception as e:
                act = ("RAISES", type(e).__name__, str(e))
            ok = compare(act, case["expected"], case["cmp"])
            results.append({
                "task": task,
                "spec": samples.get(task, {}).get("spec", ""),
                "case": case["name"],
                "call": case["call"],
                "assumption": case["assumption"],
                "note": case["note"],
                "expected": disp(case["expected"]),
                "actual": disp(act),
                "result": "PASS" if ok is True else ("FAIL" if ok is False else "UNSPEC"),
            })

    strict = [r for r in results if not r["assumption"]]
    assum = [r for r in results if r["assumption"]]
    summary = {
        "sample": sample_path,
        "contract": contract_path,
        "total_cases": len(results),
        "strict_cases": len(strict),
        "strict_PASS": sum(1 for r in strict if r["result"] == "PASS"),
        "strict_FAIL": sum(1 for r in strict if r["result"] == "FAIL"),
        "assumption_cases": len(assum),
        "assumption_PASS": sum(1 for r in assum if r["result"] == "PASS"),
        "assumption_FAIL": sum(1 for r in assum if r["result"] == "FAIL"),
        "strict_fail_detail": [r for r in strict if r["result"] == "FAIL"],
    }

    out_json = prefix + "-运行结果.json"
    out_md = prefix + "-报告.md"
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "results": results}, f, ensure_ascii=False, indent=2)

    lines = [
        "# 阶段B 契约测试报告", "",
        "> 生成：2026-11-23。契约驱动测试器输出；期望来自契约 JSON，非被测代码。", "",
        "| 项 | 值 |", "|----|----|",
        "| 样本 | %s |" % sample_path,
        "| 契约 | %s |" % contract_path,
        "| 总用例 | %d |" % summary["total_cases"],
        "| 明确规格 | %d（PASS %d / FAIL %d） |" %
        (summary["strict_cases"], summary["strict_PASS"], summary["strict_FAIL"]),
        "| 假设探针 | %d（PASS %d / FAIL %d） |" %
        (summary["assumption_cases"], summary["assumption_PASS"], summary["assumption_FAIL"]),
        "", "## 明确规格失败清单", "",
    ]
    if summary["strict_fail_detail"]:
        for r in summary["strict_fail_detail"]:
            lines.append("- 任务%02d [%s] 期望 %s，实得 %s｜规格：%s" %
                         (r["task"], r["case"], r["expected"], r["actual"], r["note"]))
    else:
        lines.append("- 无")
    lines += ["", "## 边界说明", "",
              "- 契约只判定已声明的期望；未声明行为不在判定范围（覆盖度另见构建说明）。",
              "- 输入构造器 helper 用 AST 精确提取自由符号后注入，只构造输入/收集调用序列，不决定期望。",
              "- 执行器内部函数（C/compare/run/disp 等）不注入样本命名空间，避免覆盖被测符号。", ""]
    with open(out_md, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print("=== 阶段B 契约测试汇总 ===")
    for k in ("total_cases", "strict_cases", "strict_PASS", "strict_FAIL",
              "assumption_cases", "assumption_PASS", "assumption_FAIL"):
        print("%s: %s" % (k, summary[k]))
    print("\n明确规格失败:")
    for r in summary["strict_fail_detail"]:
        print("  任务%02d [%s] 期望%s 实得%s" % (r["task"], r["case"], r["expected"], r["actual"]))
    print("\n报告已写入:", out_json, out_md)


if __name__ == "__main__":
    sample = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_SAMPLE
    contract = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_CONTRACT
    prefix = sys.argv[3] if len(sys.argv) > 3 else DEFAULT_PREFIX
    helper = sys.argv[4] if len(sys.argv) > 4 else None
    run(sample, contract, prefix, helper)
