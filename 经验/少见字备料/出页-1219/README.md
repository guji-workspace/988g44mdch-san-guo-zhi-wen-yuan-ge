# 三国志 少见字快审出页（WYG 三国志线 12-19 PST）
- 备料：tools/rare_prep.py 重跑，正文 190 格（lib_unrecognized 145／lib_sparse_dissent 26／lib_missing 19）；近形标记=1 的 119 格不上本页（机器首选是形近字，归形近字组线/3a）。
- 上页 71 格：A（机器首选＝整理本字，51 格 45 卡，per-card 3）、B（机器首选≠整理本字，20 格 18 卡，per-card 1）。items_A/B.jsonl、card_A/B.cards.json（读回展开要用）。
- 页：char_card 1.6.9，越过切分硬闸只判字形（seg-hardgate/skipped.log 已记）。Artifact 已声明 db，未做实点读回（云会话无浏览器点页）。
- 裁图：review-pages crop，cell_shrink 字框，missing 0；原图用书仓 data_full/NN。
- 读回：db_list review（limit 1000）→ 每份 data 存成 json → guji review-pages expand --cards card_X.cards.json --results res/ --out dec.jsonl → char ingest（book 写册号、--level human）。
