# SOFT 16 P1-A 验收报告（归档修订版）

| 项目 | 记录 |
|---|---|
| 日期与工作分支 | 2026-12-11 · `research/soft16` |
| 授权依据 | 项目经理确认 P0 已完成独立技术验收，并仅授权 P1-A 投资假设研究与文档 |
| 本地研究输入快照 | `df8c81459f33a98d0ae12da1473658e8e00cccd6` |
| 首次公开验收报告 | [`9f8b076f97dfed224febb7c5461a9cd15c7258be`](https://github.com/weixb1818-cmyk/nasdaq_rotate/blob/9f8b076f97dfed224febb7c5461a9cd15c7258be/research/soft16/reports/P1A_ACCEPTANCE_REPORT.md) |
| GitHub 研究正文 Commit | [`894b5aec5009e15242006dcb9cca115c910d3bed`](https://github.com/weixb1818-cmyk/nasdaq_rotate/commit/894b5aec5009e15242006dcb9cca115c910d3bed) |
| 本次修订结果 | 两项归档问题已修正并重新校验 |
| 项目经理验收 | 研究内容通过，正式验收为 **REWORK**。归档修订待最终审批 |

## 交付文件与变更

| 文件 | 内容 |
|---|---|
| [P1A_INVESTMENT_HYPOTHESES.md](P1A_INVESTMENT_HYPOTHESES.md) | 四类行为定义、H1–H5、量价利与现金转换、股东回报、消费者风险 |
| [P1A_METRIC_DICTIONARY.csv](P1A_METRIC_DICTIONARY.csv) | 48 项指标，各含定义、单位、层级、来源、可得性、局限和检验方法 |
| [P1A_EVIDENCE_REQUIREMENTS.md](P1A_EVIDENCE_REQUIREMENTS.md) | 17 条公开来源定位、证据等级、点时版本、财务勾稽及消费者保护证据 |
| [P1A_FALSIFICATION_CRITERIA.md](P1A_FALSIFICATION_CRITERIA.md) | H1–H5 反证和经济意义不足条件、识别失败、风险和停止规则 |
| [P1A_ACCEPTANCE_REPORT.md](P1A_ACCEPTANCE_REPORT.md) | 本报告 |
| [P1A_SHA256SUMS.txt](P1A_SHA256SUMS.txt) | 五份交付文件与两份恢复的治理输入的 SHA-256 |

本次按项目经理 REWORK 结论执行一次归档修正。研究正文以 GitHub 公布的提交为准，四份研究文件逐字节与首次公开版本一致。首次验收报告保存在原提交，可从上表打开。

## 输入来源与哈希

外部研究和监管资料由证据文档定位。它们用于定义和方法，部分仅核对公开摘要或产品说明。没有将外部网页正文保存为冻结数据，外部来源只有 URL 与可见性记录。下表记录研究启动时实际使用的治理输入。两份缺失文件从本地研究输入快照中的 Git 对象逐字节恢复，Git blob ID 和 SHA-256 均与原对象一致。项目章程和 P0 验收报告已在远程，其内容也与该快照一致。阶段状态文件保留当时的原值，本次 P1-A 授权依据为项目经理的明确指令。

| 输入文件 | SHA-256 | 原始 Git blob ID |
|---|---|---|
| [AGENTS.md](../AGENTS.md) | `138e779454960ed3a4c86814995f25d60a5626d45eb4947e8cb50467c27dfcf9` | `b7a6cdc6cf24b82a6adb42ccf4da12e07c6655d0` |
| [PROJECT_CHARTER.md](../PROJECT_CHARTER.md) | `a6b05a1fc061b52d6dd04837674310ecf0ba49d573c2630a5d8a8fc0488c01cd` | `7504f34a0f46193fe671a1629ffa529105771037` |
| [stage_gates.json](../config/stage_gates.json) | `f67740dc7c17f67b4afaed1a799838c21f32713d6be2b0562691d2e7fb906578` | `501188ae8861fac78060830575387540d91e6455` |
| [P0_ACCEPTANCE_REPORT.md](P0_ACCEPTANCE_REPORT.md) | `949376478356c0dde175350b180d108e04e1d1eddcfae1381c9bd70f24046390` | `1de2f117c43a13562faf97a55f4a085f5c5d6032` |

## 检查结果

| 检查 | 结果 |
|---|---|
| CSV 结构与完整性 | 12 列，48 个唯一指标 ID，576 个字段非空 |
| 指标与来源引用 | 17 个唯一来源 ID，字典及正文引用均可在文档内找到定义 |
| 假设与证伪规则 | H1–H5 逐一对应，反证、经济意义不足及证据不足分别处理 |
| 范围与冻结保护 | 本次修订只改验收报告及校验清单，并恢复两份缺失的治理输入。研究正文及原始研究结果的 Git 对象保持一致 |
| 输出检查 | 五份交付文件及两份恢复文件的 SHA-256、报告内链接和 Git 差异均已校验 |
| 实证范围 | 未获取研究用公司面板，未运行新策略回测，因此没有实证通过或失败结论 |

在本目录执行 `sha256sum -c P1A_SHA256SUMS.txt` 可校验交付。

## 待审批与待验证

- 核心指标的可用性尚未证实，尤其是成熟队列留存、替代品可及性、标准单位成交净价和伤害相关收入。后续如无法获得合格的直接证据，应按证伪规则记录未验证，避免用份额、留存宣传或经营摘要替代机制证据。
- H2 和 H3 的利润及现金桥可能因企业披露颗粒度、租赁分类和维持性开支信息不足而只能建立区间。对因果效应的结论取决于可识别的比较条件。
- 效应大小、时窗、实际数据可用门槛和相对 XLP 的验收阈值须在未来批准的实证阶段、打开研究结果之前锁定。
- 本次为唯一一次定向返工。提交后等待项目经理最终审批。若再次不合格，按项目约定停止该研究方向。
