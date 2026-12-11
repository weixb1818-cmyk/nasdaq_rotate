# SOFT 16 P0 验收材料

本目录收录本地证据提交 `df8c81459f33a98d0ae12da1473658e8e00cccd6` 中的 46 份验收材料。技术建议为 PASS，项目经理独立验收仍待确认，P1 保持冻结。

- [验收报告](P0_ACCEPTANCE_REPORT.md) · [执行环境](P0_ENVIRONMENT.json) · [冻结基准](P0_BASELINE_MANIFEST.json)
- [输入哈希](P0_INPUT_HASHES.json) · [输出和日志哈希](P0_OUTPUT_HASHES.json) · [保护审计](P0_PROTECTED_FILES_AUDIT.md)
- [V1 复现](P0_V1_REPRODUCIBILITY.md) · [V2 复现](P0_V2_REPRODUCIBILITY.md)
- V2 重建账本各 432 条。 [V2-A CSV](P0_EVIDENCE/20261211T112417006604Z/V2-A/outputs/v2_reconstructed_trades.csv) · [V2-B CSV](P0_EVIDENCE/20261211T112417006604Z/V2-B/outputs/v2_reconstructed_trades.csv)
- [首轮失败日志](P0_EVIDENCE/20261211T112226687386Z/failure.log) · [IPv6 探测调用栈](P0_EVIDENCE/20261211T112226687386Z/socket_probe_diagnosis.log) · [修订后禁网预检](P0_EVIDENCE/20261211T112417006604Z/preflight.log) · [系统调用跟踪](P0_EVIDENCE/20261211T112417006604Z/preflight_network.log) · [测试日志](P0_EVIDENCE/20261211T112417006604Z/tests.log)

原报告中的实现 Git Diff、历史原始缓存、完整策略输出和本地实现提交留存于 Ubuntu 归档。公开材料按原字节发布，输出哈希清单仍可用于核验已发布的文件。
