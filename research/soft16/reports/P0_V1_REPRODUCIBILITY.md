# P0 V1.0 冻结策略复现

- approved_plan `3332ec739582f233555d95d78f0a5dd2a0c8350b`
- v1_origin `e9985689665436aa1b979562b3815bf59d599369`
- v1_v2_frozen_code `7e292412ab7dd4b5a650c55f73ca86d253002f15`
- v1_v2_archived_evidence `f1058dcdfc57b6278e658a47c3193d89a0f24a47`
- v3_locked_model `3cf0839e5c12c90bab933025c80f360186921add`
- v3_final_delivery `6701336f74d5c82e840ee0523594e7cac8ed345c`
- implementation `3ba2dc79683e7560a11c4f3d9ec03589f13d6c27`

## V1-A

输入校验通过数为执行前 409/409，执行后 409/409。
运行结果已比对 3 个数据表。 [完整日志](P0_EVIDENCE/20261211T112417006604Z/V1-A/execution.log) · [逐字段差异 CSV](P0_EVIDENCE/20261211T112417006604Z/V1-A/differences.csv.gz)

- `daily_nav` 通过=True，原档或对照行数=1255，执行行数=1255，最大绝对差=0E-16。
- `archive_trade` 通过=True，原档或对照行数=216，执行行数=216，最大绝对差=0E-19。
- `performance` 通过=True，原档或对照行数=86，执行行数=86，最大绝对差=0E-17。

## V1-B

输入校验通过数为执行前 409/409，执行后 409/409。
运行结果已比对 3 个数据表。 [完整日志](P0_EVIDENCE/20261211T112417006604Z/V1-B/execution.log) · [逐字段差异 CSV](P0_EVIDENCE/20261211T112417006604Z/V1-B/differences.csv.gz)

- `daily_nav` 通过=True，原档或对照行数=1255，执行行数=1255，最大绝对差=0E-16。
- `archive_trade` 通过=True，原档或对照行数=216，执行行数=216，最大绝对差=0E-19。
- `performance` 通过=True，原档或对照行数=86，执行行数=86，最大绝对差=0E-17。

A/B 归一哈希一致性为 True。
