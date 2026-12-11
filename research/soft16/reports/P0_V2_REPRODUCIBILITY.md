# P0 V2.0 冻结策略复现

- approved_plan `3332ec739582f233555d95d78f0a5dd2a0c8350b`
- v1_origin `e9985689665436aa1b979562b3815bf59d599369`
- v1_v2_frozen_code `7e292412ab7dd4b5a650c55f73ca86d253002f15`
- v1_v2_archived_evidence `f1058dcdfc57b6278e658a47c3193d89a0f24a47`
- v3_locked_model `3cf0839e5c12c90bab933025c80f360186921add`
- v3_final_delivery `6701336f74d5c82e840ee0523594e7cac8ed345c`
- implementation `3ba2dc79683e7560a11c4f3d9ec03589f13d6c27`

## V2-A

输入校验通过数为执行前 89/89，执行后 89/89。
运行结果已比对 6 个数据表。 [完整日志](P0_EVIDENCE/20261211T112417006604Z/V2-A/execution.log) · [逐字段差异 CSV](P0_EVIDENCE/20261211T112417006604Z/V2-A/differences.csv.gz)

- `daily_nav` 通过=True，原档或对照行数=1255，执行行数=1255，最大绝对差=0E-16。
- `archive_trade` 通过=True，原档或对照行数=6，执行行数=6，最大绝对差=0E-20。
- `performance` 通过=True，原档或对照行数=75，执行行数=75，最大绝对差=0E-18。
- `v2_trade_vs_v1_original` 通过=True，原档或对照行数=6，执行行数=6，最大绝对差=4.4E-16。
- `frozen_weights` 通过=True，原档或对照行数=334，执行行数=334，最大绝对差=0E-16。
- `reconstructed_trade_ledger` 通过=True，原档或对照行数=432，执行行数=432，最大绝对差=0E-32。

## V2-B

输入校验通过数为执行前 89/89，执行后 89/89。
运行结果已比对 6 个数据表。 [完整日志](P0_EVIDENCE/20261211T112417006604Z/V2-B/execution.log) · [逐字段差异 CSV](P0_EVIDENCE/20261211T112417006604Z/V2-B/differences.csv.gz)

- `daily_nav` 通过=True，原档或对照行数=1255，执行行数=1255，最大绝对差=0E-16。
- `archive_trade` 通过=True，原档或对照行数=6，执行行数=6，最大绝对差=0E-20。
- `performance` 通过=True，原档或对照行数=75，执行行数=75，最大绝对差=0E-18。
- `v2_trade_vs_v1_original` 通过=True，原档或对照行数=6，执行行数=6，最大绝对差=4.4E-16。
- `frozen_weights` 通过=True，原档或对照行数=334，执行行数=334，最大绝对差=0E-16。
- `reconstructed_trade_ledger` 通过=True，原档或对照行数=432，执行行数=432，最大绝对差=0E-32。

`archive_trade` 是 V2.0 保存的 V1.0 最终15只目标权重的六条再平衡。`v2_trade_vs_v1_original` 再与 V1.0 完整原档中对应六条对账。
`reconstructed_trade_ledger` 是本次重建的 432 条 V2.0 组合级交易。每次独立核对原生执行器与另一套求根及持仓演算。重建账本并非发行时的原始逐笔档。

A/B 归一哈希一致性为 True。

## Round D 交易证据解释

六条历史原档与各次生成的同名记录数值差为 0，再与 V1.0 原始 10 bps 归档对比时最大差 4.4e-16。补建表的归一哈希衡量 A/B 输出一致性，独立求根与冻结执行器对账的差异以两份 `execution.log` 末尾的 JSON 和账本数值列为准。两次重建各 432 条，成交金额、费用最大差 9.43689570931383e-16，日净值最大差 3.9968028886505635e-15。容差为 1e-12。
