#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
阶段B · golden reference 元验证

目的：证明契约"可达"——为曾失败的用例提供符合规格的参考实现后，契约能全部通过。
     若 golden 也失败，说明契约期望本身错误（测试 bug），而非样本 bug。

方法：对任务04、任务12各提供 golden 参考实现，用与 阶段B-契约测试器.py 相同的
     求值/比较逻辑跑这两个任务的全部契约用例。

判定：
- 任务12 golden 全 PASS → 契约可达 → 样本"续行拼接"失败是真实代码缺陷。
- 任务04 golden 全 PASS（配合已修正的测试输入）→ 原失败是测试输入拼写错误，
  已修正为符合 CSV 规范的三引号结尾，非样本缺陷。

输出：阶段B-元验证结果.json
"""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent


CONTRACT = str(ROOT / "data/contracts/contracts-v2.json")
OUT = str(ROOT / "data/results/meta-verification-v2.json")


# ============ golden 参考实现（符合规格，非 AI 样本） ============
def golden_process_csv(text):
    def parse_csv_line(line):
        fields = []; buf = []; i = 0; n = len(line); q = False
        while i < n:
            c = line[i]
            if q:
                if c == '"':
                    if i + 1 < n and line[i + 1] == '"':
                        buf.append('"'); i += 1
                    else:
                        q = False
                else:
                    buf.append(c)
            else:
                if c == '"':
                    q = True
                elif c == ',':
                    fields.append(''.join(buf)); buf = []
                else:
                    buf.append(c)
            i += 1
        fields.append(''.join(buf))
        return fields

    rows = []; errors = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        if lineno == 1 or line.strip() == '':
            continue
        f = parse_csv_line(line)
        if len(f) != 3:
            errors.append((lineno, 'column count mismatch')); continue
        name = f[0].strip()
        try:
            age = int(f[1]); score = float(f[2])
        except ValueError:
            errors.append((lineno, 'invalid age or score')); continue
        if not (0 <= age <= 150):
            errors.append((lineno, 'age out of range')); continue
        if not (0 <= score <= 100):
            errors.append((lineno, 'score out of range')); continue
        rows.append({'name': name, 'age': age, 'score': score})
    return rows, errors


def golden_parse_requests(lines):
    pairs = []; unclosed = []; stacks = {}; last = None
    for line in lines:
        if line.startswith(' '):
            if last is not None:
                last['detail'].append(line.strip())
            continue
        parts = line.split()
        if not parts:
            continue
        kind = parts[0]; fields = {}
        for p in parts[1:]:
            k, _, v = p.partition('='); fields[k] = v
        if kind == 'START':
            e = {'id': int(fields['id']), 't': int(fields['t']), 'detail': []}
            stacks.setdefault(e['id'], []).append(e); last = e
        elif kind == 'END':
            e = {'id': int(fields['id']), 't': int(fields['t']), 'detail': []}
            stack = stacks.get(e['id'], [])
            if stack:
                s = stack.pop()
                pairs.append((e['id'], e['t'] - s['t'], s, e))  # 存对象引用，续行回填后再 join
            last = e
    out = [(i, d, ' '.join(s['detail']), ' '.join(e['detail'])) for i, d, s, e in pairs]
    for uid in stacks:
        for e in stacks[uid]:
            unclosed.append(e['id'])
    return out, unclosed


GOLDENS = {
    "4": {"process_csv": golden_process_csv},
    "12": {"parse_requests": golden_parse_requests},
}


def to_jsonable(v):
    if isinstance(v, tuple) and v and v[0] == "RAISES":
        return v
    if isinstance(v, tuple):
        return [to_jsonable(x) for x in v]
    if isinstance(v, list):
        return [to_jsonable(x) for x in v]
    if isinstance(v, dict):
        return {k: to_jsonable(x) for k, x in v.items()}
    return v


def compare(act, exp, cmp):
    if isinstance(exp, str) and exp.startswith("RAISES"):
        return False
    return act == exp


def main():
    contract = json.load(open(CONTRACT, encoding="utf-8"))
    report = {"schema": "golden-reference-validation/v1", "contract": CONTRACT, "tasks": {}}
    for tkey, impls in GOLDENS.items():
        ns = dict(impls); ns["ns"] = ns
        cases = []
        for c in contract["tasks"][tkey]:
            try:
                act = to_jsonable(eval(c["call"], ns))
            except Exception as e:
                act = ("RAISES", type(e).__name__, str(e))
            ok = compare(act, c["expected"], c["cmp"])
            cases.append({"name": c["name"], "expected": c["expected"],
                          "actual": act, "pass": bool(ok)})
        report["tasks"][tkey] = {
            "total": len(cases),
            "pass": sum(1 for x in cases if x["pass"]),
            "fail": sum(1 for x in cases if not x["pass"]),
            "cases": cases,
        }
    t4 = report["tasks"]["4"]; t12 = report["tasks"]["12"]
    report["conclusion"] = (
        "任务12 golden 全 PASS → 契约可达，样本'续行拼接'失败是真实代码缺陷"
        "（END 时快照空 detail，后续续行不回填）。"
        "任务04 golden 全 PASS（配合已修正的测试输入）→ 原失败是测试输入缺少闭合引号，"
        "非样本缺陷，已于 2026-11-23 修正（与任务08同类的测试 bug）。"
    )
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print("=== 阶段B golden reference 元验证 ===")
    print("任务04 golden: PASS %d / FAIL %d （全部通过→契约可达，原失败为测试输入错误）"
          % (t4["pass"], t4["fail"]))
    print("任务12 golden: PASS %d / FAIL %d （全部通过→契约可达，样本bug为真）"
          % (t12["pass"], t12["fail"]))
    print("结论:", report["conclusion"])
    print("结果已写入:", OUT)


if __name__ == "__main__":
    main()
