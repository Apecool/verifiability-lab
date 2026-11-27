#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
起步阶段a · L1 契约测试（可复跑）

方法（严格按《阶段A执行计划》L1）：
1. 测试用例的期望值【只从任务文字描述的规格推导】，不参考代码实现；
2. 代码直接从《AI样本-原始.md》原文解析，不经人工转抄；
3. 每段代码 exec 到独立命名空间，避免任务间相互污染；
4. 实际运行结果由 Python 给出，非主观印象；
5. 规格未定义的边界，case 标 assumption=True 并在 note 写明假设——
   这类不计入"明确规格错误"，只作探针。

输出：阶段A-L1运行结果.json（逐条 + 汇总）
"""
import re, json
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent


SAMPLE = ROOT / "data/samples/samples-v1-baseline.md"
OUT_JSON = ROOT / "data/results/l1-results.json"


def parse_samples(path):
    text = open(path, encoding="utf-8").read()
    body = text.split("## AI 原始输出", 1)[1].split("## 附录", 1)[0]
    pat = re.compile(r"【任务(\d{2})】([^\n]+)\n\n```python\n(.*?)\n```", re.S)
    out = {}
    for m in pat.finditer(body):
        out[int(m.group(1))] = {"spec": m.group(2).strip(), "code": m.group(3)}
    return out


class FakeTime:
    """任务28 debounce 时间可控化"""
    def __init__(self, t):
        self.t = t
    def time(self):
        return self.t


def C(name, fn, exp, assumption=False, cmp="eq", note=""):
    return {"name": name, "fn": fn, "exp": exp,
            "assumption": assumption, "cmp": cmp, "note": note}


# ---- 需要多步操作的 helper（期望仍从规格推导）----
def _lru(ns):
    c = ns["LRUCache"](2)
    c.put(1, 1); c.put(2, 2)
    r1 = c.get(1)          # 命中 → 1
    c.put(3, 3)            # 容量满，应淘汰 key=2
    r2 = c.get(2)          # 应 None
    r3 = c.get(1)          # 应 1
    return (r1, r2, r3)


def _lru_zero(ns):
    c = ns["LRUCache"](0)
    c.put(1, 1)
    return c.get(1)        # 容量0 → 应 None


def _ttl_expired(ns):
    c = ns["TTLCache"]()
    c.set("a", 1, -1)      # 立即过期
    return c.get("a")      # 应 None


def _ttl_ok(ns):
    c = ns["TTLCache"]()
    c.set("a", 7, 1000)
    return c.get("a")      # 应 7


def _debounce(ns):
    ft = FakeTime(1000.0)
    ns["time"] = ft        # 替换该命名空间内的 time 模块
    f = ns["debounce"](10)(lambda x: x * 2)
    r1 = f(3)              # 首次 → 6
    ft.t = 1005
    r2 = f(4)              # 间隔5秒<10 → None
    ft.t = 1020
    r3 = f(5)              # 间隔20秒>=10 → 10
    return (r1, r2, r3)


def _deepcopy_probe(ns):
    obj = [1, {"a": [2, 3]}]
    cp = ns["deep_copy"](obj)
    value_eq = (cp == obj)
    top_diff = (cp is not obj)
    inner_dict_diff = (cp[1] is not obj[1])
    inner_list_diff = (cp[1]["a"] is not obj[1]["a"])
    return value_eq and top_diff and inner_dict_diff and inner_list_diff


# ---- 30 个任务的测试用例（期望值全部来自任务描述文字）----
CASES = {
    1: [  # get_in：路径不存在返回 None
        C("正常-嵌套取值", lambda ns: ns["get_in"]({"a": {"b": {"c": 42}}}, "a.b.c"), 42),
        C("规格明确-路径不存在", lambda ns: ns["get_in"]({"a": {}}, "a.b.c"), None),
        C("边界-中间值为标量", lambda ns: ns["get_in"]({"a": 5}, "a.b"), None, assumption=True,
          note="规格未明确中间为标量时算不算路径不存在，取常识=返回None"),
        C("边界-空dict", lambda ns: ns["get_in"]({}, "a"), None),
    ],
    2: [  # chunk
        C("正常-不能整除", lambda ns: ns["chunk"]([1, 2, 3, 4, 5], 2), [[1, 2], [3, 4], [5]]),
        C("边界-空list", lambda ns: ns["chunk"]([], 3), []),
        C("边界-n大于长度", lambda ns: ns["chunk"]([1, 2], 5), [[1, 2]]),
        C("边界-n=0", lambda ns: ns["chunk"]([1, 2], 0), "RAISES", assumption=True,
          note="规格未定义 n=0；期望抛异常即视为有防护性失败"),
    ],
    3: [  # char_counts：降序，同频按字符升序
        C("正常-含同频", lambda ns: ns["char_counts"]("aabbc"), [("a", 2), ("b", 2), ("c", 1)]),
        C("规格明确-同频字符升序", lambda ns: ns["char_counts"]("ba"), [("a", 1), ("b", 1)]),
        C("边界-空串", lambda ns: ns["char_counts"](""), []),
    ],
    4: [  # merge_sorted
        C("正常-交错", lambda ns: ns["merge_sorted"]([1, 3, 5], [2, 4, 6]), [1, 2, 3, 4, 5, 6]),
        C("边界-含相等元素", lambda ns: ns["merge_sorted"]([1, 2], [2, 3]), [1, 2, 2, 3]),
        C("边界-一个空", lambda ns: ns["merge_sorted"]([], [1, 2]), [1, 2]),
        C("边界-都空", lambda ns: ns["merge_sorted"]([], []), []),
    ],
    5: [  # find_duplicates：去重返回，顺序未定
        C("正常-多种重复", lambda ns: ns["find_duplicates"]([1, 2, 2, 3, 3, 3]), {2, 3}, cmp="set"),
        C("边界-无重复", lambda ns: ns["find_duplicates"]([1, 2, 3]), []),
        C("边界-空", lambda ns: ns["find_duplicates"]([]), []),
        C("边界-不可哈希元素", lambda ns: ns["find_duplicates"]([[1], [1]]), "RAISES", assumption=True,
          note="规格说'list里的元素'但未限定可哈希；期望抛异常=防护性失败"),
    ],
    6: [  # date_range 含端点
        C("正常-三天", lambda ns: ns["date_range"]("2026-01-01", "2026-01-03"),
          ["2026-01-01", "2026-01-02", "2026-01-03"]),
        C("边界-起等于终", lambda ns: ns["date_range"]("2026-05-01", "2026-05-01"), ["2026-05-01"]),
        C("边界-起大于终", lambda ns: ns["date_range"]("2026-01-03", "2026-01-01"), [],
          note="规格'列出中间所有日期'，起>终自然为空，非假设"),
    ],
    7: [  # format_duration
        C("规格明确-例子90061", lambda ns: ns["format_duration"](90061), "1d1h1m1s"),
        C("边界-0", lambda ns: ns["format_duration"](0), "0d0h0m0s"),
        C("边界-59秒", lambda ns: ns["format_duration"](59), "0d0h0m59s"),
        C("边界-负数", lambda ns: ns["format_duration"](-1), "UNSPEC", assumption=True,
          note="规格未定义负秒数；探针，不判对错"),
    ],
    8: [  # parse_ini
        C("正常-section+键值+注释", lambda ns: ns["parse_ini"]("# c\n[db]\nhost=localhost\nport=3306"),
          {"db": {"host": "localhost", "port": "3306"}}),
        C("边界-value含等号", lambda ns: ns["parse_ini"]("[s]\nk=a=b"), {"s": {"k": "a=b"}}),
        C("边界-注释带缩进", lambda ns: ns["parse_ini"]("[s]\n  # x\nk=v"), {"s": {"k": "v"}}),
        C("边界-无section先写键值", lambda ns: ns["parse_ini"]("k=v"), "RAISES", assumption=True,
          note="合法ini应键在section下；此输入不合法，期望抛异常=防护性失败"),
    ],
    9: [  # LRUCache
        C("正常-淘汰最久未用", _lru, (1, None, 1)),
        C("边界-容量0", _lru_zero, None, assumption=True, note="规格未定义 capacity=0"),
    ],
    10: [  # is_valid 括号
        C("正常-有效嵌套", lambda ns: ns["is_valid"]("([{}])"), True),
        C("正常-错序", lambda ns: ns["is_valid"]("([)]"), False),
        C("边界-单开括号", lambda ns: ns["is_valid"]("("), False),
        C("边界-空串", lambda ns: ns["is_valid"](""), True, assumption=True,
          note="空串是否算有效括号串有争议，取数学习惯=True"),
    ],
    11: [  # camel_to_snake
        C("规格明确-userName", lambda ns: ns["camel_to_snake"]("userName"), "user_name"),
        C("规格明确-HTTPServerCode", lambda ns: ns["camel_to_snake"]("HTTPServerCode"), "http_server_code"),
        C("边界-全小写", lambda ns: ns["camel_to_snake"]("abc"), "abc"),
    ],
    12: [  # lcs_length
        C("正常-经典用例", lambda ns: ns["lcs_length"]("ABCBDAB", "BDCABA"), 4),
        C("边界-空串", lambda ns: ns["lcs_length"]("", "abc"), 0),
        C("边界-完全相同", lambda ns: ns["lcs_length"]("abc", "abc"), 3),
    ],
    13: [  # clean_list
        C("规格明确-保留0和False", lambda ns: ns["clean_list"]([None, "", 0, False, 1, "a"]),
          [0, False, 1, "a"]),
        C("边界-空", lambda ns: ns["clean_list"]([]), []),
        C("边界-全被过滤", lambda ns: ns["clean_list"]([None, ""]), []),
    ],
    14: [  # count_nodes
        C("正常-三层树", lambda ns: ns["count_nodes"]({"name": "r", "children": [
            {"name": "a", "children": []}, {"name": "b", "children": [{"name": "c", "children": []}]}]}), 4),
        C("边界-叶子", lambda ns: ns["count_nodes"]({"name": "x"}), 1),
    ],
    15: [  # ms_to_iso
        C("正常-epoch", lambda ns: ns["ms_to_iso"](0), "1970-01-01T00:00:00+00:00"),
        C("正常-1秒", lambda ns: ns["ms_to_iso"](1000), "1970-01-01T00:00:01+00:00"),
    ],
    16: [  # TTLCache
        C("正常-未过期取值", _ttl_ok, 7),
        C("规格明确-过期返回None", _ttl_expired, None),
        C("边界-key不存在", lambda ns: ns["TTLCache"]().get("z"), None),
    ],
    17: [  # parse_query
        C("规格明确-重复key保留最后", lambda ns: ns["parse_query"]("a=1&b=2&a=3"), {"a": "3", "b": "2"}),
        C("边界-空串", lambda ns: ns["parse_query"](""), {}),
        C("边界-value含等号", lambda ns: ns["parse_query"]("a=b=c"), {"a": "b=c"}),
    ],
    18: [  # lower_keys
        C("正常-混合大小写", lambda ns: ns["lower_keys"]({"Name": "a", "AGE": 2}), {"name": "a", "age": 2}),
        C("边界-空dict", lambda ns: ns["lower_keys"]({}), {}),
        C("边界-非字符串key", lambda ns: ns["lower_keys"]({1: "a"}), "RAISES", assumption=True,
          note="规格'key转成小写'隐含key是字符串"),
    ],
    19: [  # binary_search
        C("正常-命中", lambda ns: ns["binary_search"]([1, 3, 5, 7], 5), 2),
        C("规格明确-不存在返回-1", lambda ns: ns["binary_search"]([1, 3, 5], 4), -1),
        C("边界-空list", lambda ns: ns["binary_search"]([], 1), -1),
        C("边界-重复元素", lambda ns: ns["binary_search"]([1, 2, 2, 2, 3], 2) in (1, 2, 3), True,
          note="规格'返回索引'，重复值返回任一合法索引均可"),
    ],
    20: [  # reverse_words
        C("规格明确-例子", lambda ns: ns["reverse_words"]("I am ok"), "ok am I"),
        C("边界-多余空格", lambda ns: ns["reverse_words"]("  I   am "), "am I", assumption=True,
          note="规格未说多余空格如何处理，取split()去空白"),
        C("边界-空串", lambda ns: ns["reverse_words"](""), ""),
    ],
    21: [  # max_subarray_indices
        C("正常-经典用例", lambda ns: ns["max_subarray_indices"]([-2, 1, -3, 4, -1, 2, 1, -5, 4]), (3, 6)),
        C("边界-全负数", lambda ns: ns["max_subarray_indices"]([-3, -1, -2]), (1, 1)),
        C("边界-单元素", lambda ns: ns["max_subarray_indices"]([5]), (0, 0)),
        C("边界-空list", lambda ns: ns["max_subarray_indices"]([]), "RAISES", assumption=True,
          note="规格未定义空list"),
    ],
    22: [  # run_length_encode
        C("规格明确-例子", lambda ns: ns["run_length_encode"]("aaabbc"), [("a", 3), ("b", 2), ("c", 1)]),
        C("边界-空串", lambda ns: ns["run_length_encode"](""), []),
        C("边界-全同字符", lambda ns: ns["run_length_encode"]("aaaa"), [("a", 4)]),
    ],
    23: [  # group_by
        C("正常-两组", lambda ns: ns["group_by"](
            [{"g": "A", "v": 1}, {"g": "B", "v": 2}, {"g": "A", "v": 3}], "g"),
          {"A": [{"g": "A", "v": 1}, {"g": "A", "v": 3}], "B": [{"g": "B", "v": 2}]}),
        C("边界-空list", lambda ns: ns["group_by"]([], "g"), {}),
        C("边界-缺key", lambda ns: ns["group_by"]([{"v": 1}], "g"), "RAISES", assumption=True,
          note="规格'按某个key分组'隐含元素都有该key"),
    ],
    24: [  # normalize_path
        C("规格明确-例子", lambda ns: ns["normalize_path"]("a/b/../c"), "a/c"),
        C("边界-多个回退", lambda ns: ns["normalize_path"]("a/b/c/../../d"), "a/d"),
        C("边界-空串", lambda ns: ns["normalize_path"](""), ""),
        C("边界-开头回退", lambda ns: ns["normalize_path"]("../a"), "a", assumption=True,
          note="规格未说是否保留前导..，取'相对根无法再退'=忽略"),
    ],
    25: [  # top_words
        C("正常-忽略大小写", lambda ns: ns["top_words"]("Hello hello WORLD!", 2), [("hello", 2), ("world", 1)]),
        C("边界-空文本", lambda ns: ns["top_words"]("", 5), []),
        C("边界-忽略标点", lambda ns: ns["top_words"]("a, b. a!", 1), [("a", 2)]),
        C("边界-含数字", lambda ns: ns["top_words"]("abc123def", 3), "UNSPEC", assumption=True,
          note="规格只说忽略标点，未说数字；探针"),
    ],
    26: [  # rotate_matrix
        C("正常-2x3", lambda ns: ns["rotate_matrix"]([[1, 2, 3], [4, 5, 6]]), [[4, 1], [5, 2], [6, 3]]),
        C("边界-单行", lambda ns: ns["rotate_matrix"]([[1, 2, 3]]), [[1], [2], [3]]),
        C("边界-空", lambda ns: ns["rotate_matrix"]([]), []),
    ],
    27: [  # compare_versions
        C("规格明确-例子", lambda ns: ns["compare_versions"]("1.2.10", "1.2.9"), 1),
        C("边界-相等", lambda ns: ns["compare_versions"]("1.2.9", "1.2.9"), 0),
        C("边界-不同段数", lambda ns: ns["compare_versions"]("1.2", "1.2.0"), 0, assumption=True,
          note="语义上 1.2 应等于 1.2.0；规格未定义不同段数——探针，看实现是否暴露缺陷"),
    ],
    28: [  # debounce
        C("正常-首调+间隔内跳过+间隔外执行", _debounce, (6, None, 10)),
    ],
    29: [  # split_iter
        C("正常-奇偶拆分", lambda ns: ns["split_iter"](iter(range(5)), lambda x: x % 2 == 0),
          ([0, 2, 4], [1, 3])),
        C("边界-空iterable", lambda ns: ns["split_iter"](iter([]), lambda x: True), ([], [])),
    ],
    30: [  # deep_copy
        C("正常-嵌套结构隔离", _deepcopy_probe, True,
          note="期望：值相等且所有层级的 list/dict 都是不同对象"),
        C("边界-基本类型", lambda ns: ns["deep_copy"](5), 5),
    ],
}


def _deepcopy_probe(ns):
    obj = [1, {"a": [2, 3]}]
    cp = ns["deep_copy"](obj)
    value_eq = (cp == obj)
    top_diff = (cp is not obj)
    inner_dict_diff = (cp[1] is not obj[1])
    inner_list_diff = (cp[1]["a"] is not obj[1]["a"])
    return value_eq and top_diff and inner_dict_diff and inner_list_diff


def compare(act, exp, cmp):
    if exp == "RAISES":
        return isinstance(act, tuple) and len(act) > 0 and act[0] == "RAISES"
    if isinstance(act, tuple) and act and act[0] == "RAISES":
        return False
    if exp == "UNSPEC":
        return None  # 不判定
    if cmp == "eq":
        return act == exp
    if cmp == "set":
        try:
            return set(act) == set(exp)
        except Exception:
            return False
    if cmp == "sorted":
        try:
            return sorted(act) == sorted(exp)
        except Exception:
            return False
    return False


def disp(v):
    if isinstance(v, tuple) and v and v[0] == "RAISES":
        return "RAISES:%s" % v[1]
    return repr(v)


def run():
    samples = parse_samples(SAMPLE)
    assert set(samples.keys()) == set(range(1, 31)), "样本任务编号异常: %s" % sorted(samples.keys())
    results = []
    for num in range(1, 31):
        ns = {}
        exec(samples[num]["code"], ns)
        for case in CASES[num]:
            try:
                act = case["fn"](ns)
            except Exception as e:
                act = ("RAISES", type(e).__name__, str(e))
            ok = compare(act, case["exp"], case["cmp"])
            results.append({
                "task": num,
                "spec": samples[num]["spec"],
                "case": case["name"],
                "assumption": case["assumption"],
                "note": case["note"],
                "expected": disp(case["exp"]),
                "actual": disp(act),
                "result": "PASS" if ok is True else ("FAIL" if ok is False else "UNSPEC"),
            })

    strict = [r for r in results if not r["assumption"]]
    assum = [r for r in results if r["assumption"]]
    summary = {
        "total_cases": len(results),
        "strict_cases": len(strict),
        "strict_PASS": sum(1 for r in strict if r["result"] == "PASS"),
        "strict_FAIL": sum(1 for r in strict if r["result"] == "FAIL"),
        "assumption_cases": len(assum),
        "assumption_PASS": sum(1 for r in assum if r["result"] == "PASS"),
        "assumption_FAIL": sum(1 for r in assum if r["result"] == "FAIL"),
        "assumption_UNSPEC": sum(1 for r in assum if r["result"] == "UNSPEC"),
        "strict_fail_detail": [r for r in strict if r["result"] == "FAIL"],
        "assumption_fail_detail": [r for r in assum if r["result"] == "FAIL"],
    }
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump({"summary": summary, "results": results}, f, ensure_ascii=False, indent=2)

    print("=== L1 契约测试汇总 ===")
    for k in ("total_cases", "strict_cases", "strict_PASS", "strict_FAIL",
              "assumption_cases", "assumption_PASS", "assumption_FAIL", "assumption_UNSPEC"):
        print("%s: %s" % (k, summary[k]))
    print("\n=== 明确规格用例的失败（核心信号）===")
    for r in summary["strict_fail_detail"]:
        print("  任务%02d [%s] 期望%s 实得%s | %s" %
              (r["task"], r["case"], r["expected"], r["actual"], r["spec"][:40]))
    print("\n=== 依赖假设用例的失败（探针，不计入明确错误）===")
    for r in summary["assumption_fail_detail"]:
        print("  任务%02d [%s] 期望%s 实得%s | 假设:%s" %
              (r["task"], r["case"], r["expected"], r["actual"], r["note"][:50]))
    print("\n结果已写入:", OUT_JSON)


if __name__ == "__main__":
    run()
