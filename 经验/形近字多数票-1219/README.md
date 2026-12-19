# 三国志 形近字多数票与冇/有（12-19，三国志线）
- 形近字：maj_pipeline.py scan/prep/agg（补丁版，u 可缺）→ 三路盲判 A/B/C → `feedback.majority --groups <授权组.txt> --batch R-sgz-near-majority-1219 --apply`：写 149 格；授权组外（p:全金 39、p:志忘 38、p:隷𨽻 7 等）与一路判人名的 76 格不写。注意 apply 命令后别接 `| head`（SIGPIPE 会让写入中断）。
- 冇/有：book-text 45 处冇（+待审 6 格里 4 格）三路盲判，多数＝有；批 R-sgz-mao-you-1219 写 45 条；book-text dev 284c180e（char_edits record/sync + bump_original text patch；16 册标点线也升）。
- 事件写后：`guji db sync --only feedback/events/<批>.jsonl` → `guji events route <批>`（缺包的先 pack fetch）→ `guji db sync`。
