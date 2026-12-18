# 三国志 少见字快审备料（WYG 三国志线，12-18 PST）

- 数据：中心库待审条目（`guji pending ls NN --json`，01–18 册）+ pending-stats 的 kind（剔除版心/封面/名册）；脚本 `tools/rare_prep.py`（仿汉书01线口径）。
- 范围：lib_missing / lib_unrecognized / lib_sparse_dissent 三类，共 295 格，其中正文 199 格（封面 93、名册 3 另列，不进快审）；按「原因×整理本字」聚成 148 组（`少见字聚类-sgz.tsv`，明细 `pending-sgz.tsv`）。
  - 原因分布（正文）：lib_unrecognized 147、lib_sparse_dissent 27、lib_missing 25。
  - 同字 ≥2 格的组 22 个（73 格）；其余是单格。近形标记=0 的组 59 个（62 格）才是真正孤立的新字；近形标记≠0 的先查形近字组，不当孤立新字上页。
- 三国志还没做过 lib_missing 快审，无「已裁」可扣；06/13 尚有 GM3 重放未落，落完后待审会变，上页前需重跑 `tools/rare_prep.py`。
- 下一步：按 guji-agent「lib_missing新字快审-按字出char_card页」出页（`review-pages crop` → `build char_card --per-card 3 --allow-missing-u`），量约 2–4 页 char_card，经规划线攒给用户。
