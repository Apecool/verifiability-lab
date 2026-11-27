# Manifest & redaction log / 文件清单与脱敏记录

## What was redacted (and nothing else)

For public release, only the classes of strings listed below were changed. No code logic, contract value, result number, or conclusion was altered.

| Redaction | Rule | Reason |
|---|---|---|
| Internal project/stage codes | `M001`→本项目; `P0a/b/c`→阶段A/B/C; `C001/C004`→验证层/聚合层 | Meaningless to external readers; internal tracking only |
| Internal absolute paths | internal ledger/tool directories → repository-relative (`data/...`, `./`) | Leaks internal layout; breaks portability |
| Identity strings | `创始人`→项目作者; `Hunyuan`→Hy4 flash | Author/role naming unified to the disclosed identity |
| Drive IDs | `file_id`/`dir_id` values → `[内部标识]` | Internal storage identifiers |

## What was deliberately KEPT

- `GLM-5.3 (Z.ai)` as the sample generator — required by the disclosure commitment.
- All sample code, verbatim, including the buggy implementations.
- All contract values, result JSON numbers, verdicts, and **overturned/historical conclusions**.
- Negative results (8/8 static miss, 7 tester errors, sealed detector route).
- Dates and the 37/168/49/60 counts — these are the evidence.

## File map (original → public)

| Public path | Origin (internal ledger) |
|---|---|
| `data/samples/samples-v1-baseline.md` | AI样本-原始.md |
| `data/samples/samples-v2-coupling.md` | AI样本-原始-v2.md |
| `data/samples/samples-v3-state-timing.md` | AI样本-原始-v3.md |
| `data/samples/samples-v4-snapshot-slicing.md` | AI样本-原始-v4.md |
| `data/samples/samples-v4b-dual-window.md` | AI样本-原始-v4b.md |
| `data/samples/samples-aggregation-A1/A2.md` | AI样本-原始-聚合A1/A2.md |
| `data/protocols/collection-v1/v2/v3.md` | 样本采集包.md / -v2 / -v3 |
| `data/contracts/contracts-v2/v3.json` | 阶段B契约集 v2/v3 |
| `data/results/*.json` | 各运行结果/差分/元验证结果 |
| `scripts/*` | 阶段A/B/C 脚本（路径改写） |
| `scripts/render_site.py` | 本轮新增：Markdown→HTML 渲染器（相对链接按页面层级解析，供 GitHub Pages 使用） |
| `.github/workflows/deploy-pages.yml` | 本轮新增：GitHub Actions Pages 部署配置 |
| `.nojekyll` | 本轮新增：阻止 Jekyll 过滤点开头文件 |
| `verdicts/*` | 出题方裁决 + 历史结论 |
| `docs/*` | L1报告、错误分布、结论、分类学、负面结论 |

## Audit trail

- Source ledger was read-only; the public subset is a derived copy.
- All 7 Python scripts passed `py_compile` after path rewriting (including the added `scripts/render_site.py`).
- `meta_verifier_v3.py` was executed and produced the expected conclusion.
- Redaction residue scan (internal codes/paths/IDs): **clean**.
