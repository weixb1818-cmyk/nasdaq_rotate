# SOFT 16 — Better-XLP
# P1–P7 整体研究与工程执行计划书

**项目名称：** SOFT 16 — Better-XLP  
**项目仓库：** weixb1818-cmyk/nasdaq_rotate  
**开发分支：** research/soft16  
**前置条件：** P0 Engineering Foundation 验收通过  
**研究对象：** Habit-Driven Consumer Businesses  
**核心基准：** XLP  
**项目负责人：** 用户  
**研究经理与验收负责人：** ChatGPT  
**工程执行工具：** Codex CLI  
**项目原则：** Stage-Gate、可复现、可证伪、失败可停止

---

# 一、项目使命

建立一个长期有机会超越 XLP 的主动消费品投资组合。

利用消费者习惯性、重复性和持续性需求所形成的商业经济特征，寻找具有以下特点的公司：

1. 稳定的重复购买需求。
2. 可持续的定价权。
3. 强品牌和竞争壁垒。
4. 高质量自由现金流。
5. 良好的资本配置能力。
6. 合理的股票估值。

项目不是寻找消费者依赖程度最高的企业，而是寻找能够将持续消费需求转化为长期股东价值的优秀企业。

博彩、烟草、酒精等领域必须单独评估监管、诉讼、健康外部性和消费者保护风险。

不得将消费者伤害直接作为商业竞争优势。

# 二、项目成功定义

SOFT 16 的最终成功不是历史回测收益最高，而是建立一套：

- 可解释；
- 可执行；
- 可追溯；
- 可复现；
- 无前视偏差；
- 能够公平比较 XLP；
- 经过独立样本验证；

的长期投资方法。

## 2.1 主要评价指标

| 指标 | 研究目标 |
|---|---|
| CAGR | 长期优于 XLP |
| Sharpe | 风险调整收益优于 XLP |
| Sortino | 下行风险调整收益优于 XLP |
| 最大回撤 | 不显著劣于 XLP |
| 超额收益 | 长期为正 |
| 滚动三年表现 | 不能依赖单一特殊时期 |

以上为研究方向，不是预先保证的结果。

项目最终是否通过，以冻结前另行批准的数值门槛、置信区间和独立样本标准为准。

不能因为回测结果不理想而事后降低门槛。

---

# 三、总体阶段安排

| 阶段 | 名称 | 预计工作日 |
|---|---|---:|
| P1 | 投资假设与股票池审查 | 4–5 |
| P2 | 公司质量数据库 | 5–7 |
| P3 | 选股与估值模型 | 4–6 |
| P4 | 组合构建 | 3–4 |
| P5 | Better-XLP 历史回测 | 5–7 |
| P6 | 独立技术审计 | 3–5 |
| P7 | 冻结与独立验证 | 2–3 |
| 合计 | 不含返工 | 26–37 |

每个阶段只允许在前置阶段通过后启动。

任何阶段失败，都不能通过跳过测试、修改验收标准或提前进行下一阶段来掩盖。

---

# 四、统一工程管理规则

## 4.1 Codex 工作权限

Codex 允许：

- 阅读仓库和文件；
- 分析数据；
- 编写研究代码；
- 编写自动化测试；
- 执行回测；
- 生成报告；
- 创建阶段性 Git Commit；
- 运行独立代码审查。

Codex 不允许：

- 修改冻结的 V1/V2/V3-Risk 文件；
- 修改已锁定的历史研究结果；
- 自行改变研究假设；
- 自行修改验收门槛；
- 自行宣布阶段通过；
- 自行宣布策略升级；
- 未经批准 Push、Merge 或覆盖历史分支；
- 使用未来数据；
- 删除失败实验和原始证据。

## 4.2 每个阶段的固定工作流程

每个阶段必须执行四个回合。

**Round A：Discovery**

只读仓库，了解现状和依赖，不修改文件。

**Round B：Planning**

提交实施计划、风险清单、预计改动文件和测试方案。

**Round C：Execution**

只有计划通过审核后，才允许修改代码和运行实验。

**Round D：Verification**

生成测试结果、Git Diff、输入哈希、输出哈希和阶段报告。

每阶段完成后停止，等待验收。

## 4.3 失败处理规则

每个阶段最多两轮实施。

第一次不合格：

- 明确失败原因；
- 制定针对性修复方案；
- 不扩大研究范围；
- 不修改验收标准。

第二次不合格：

- 停止当前阶段；
- 提交失败报告；
- 判断是工程失败、数据失败还是投资假设失败；
- 由项目负责人决定是否停止整个项目。

投资假设被证伪，不允许通过增加模型复杂度继续掩盖。

## 4.4 每阶段强制交付物

所有阶段必须提供：

1. 阶段实施报告。
2. 代码变更清单。
3. 数据来源清单。
4. 测试结果。
5. Git Commit SHA。
6. 输入 SHA-256。
7. 输出 SHA-256。
8. 未解决问题清单。
9. PASS / REWORK / FAIL 建议。

---

# 五、P1：投资假设与股票池审查

**预计时间：4–5个工作日**

## 5.1 目标

确认 SOFT 的核心投资假设是否具有可验证的商业经济基础。

核心问题：

消费者习惯性和重复性消费，是否能够持续转化为企业定价权、现金流和股东回报？

## 5.2 工作内容

### A. 建立商业经济学研究框架

研究以下变量：

- 消费频率；
- 客户留存；
- 产品替代成本；
- 定价能力；
- 价格弹性；
- 销量增长；
- 品牌溢价；
- 渠道壁垒；
- 现金流稳定性；
- 资本回报。

区分消费者习惯、重复购买和临床意义上的成瘾，不能将三者直接等同。

### B. 研究四个原有行业

1. 咖啡因；
2. 尼古丁；
3. 酒精；
4. 博彩。

分别研究：

- 市场结构；
- 竞争壁垒；
- 商业模式；
- 监管风险；
- 现金流来源；
- 资本密集度；
- 长期增长机会。

### C. 开放股票池

现有15只股票全部作为候选研究对象。

允许引入四个原有行业以外的消费品公司。

候选股票必须具有可解释的 Better-XLP 商业逻辑。

### D. 建立排除机制

排除或限制：

- 长期自由现金流为负且无法解释的公司；
- 依赖持续举债维持股东回报的公司；
- 商业优势无法通过公开证据验证的公司；
- 面临不可接受监管或法律风险的公司；
- 无法获得足够历史数据的公司。

## 5.3 必须交付

```text
reports/P1_INVESTMENT_THESIS.md
reports/P1_INDUSTRY_RESEARCH.md
reports/P1_UNIVERSE_REVIEW.csv
reports/P1_BUSINESS_EVIDENCE.csv
reports/P1_EXCLUSION_LOG.csv
reports/P1_ACCEPTANCE_REPORT.md
```

## 5.4 验收标准

- 投资假设具有明确的可证伪性。
- 每家公司都有纳入或排除理由。
- 每个商业优势有对应证据。
- 每个数据指标有明确来源。
- 能解释 SOFT 与 XLP 的区别。
- 能说明消费者重复购买如何转化为股东价值。
- 能明确哪些风险可能摧毁商业模式。

## 5.5 失败处理

允许一次修改研究框架或缩小研究范围。

如果核心商业假设无法被公开数据验证，停止该投资假设，不进入 P2。

---

# 六、P2：公司质量数据库

**预计时间：5–7个工作日**

## 6.1 目标

建立可追溯、可复现、具有历史时间戳的公司质量数据库。

数据库必须能够回答：

在历史任意一个交易日，投资者当时究竟能够知道哪些信息？

## 6.2 数据字段

### 经营数据

- Revenue；
- Organic Revenue Growth；
- Volume Growth；
- Price/Mix Growth；
- Gross Margin；
- Operating Margin；
- Market Share；
- Customer Retention；
- Customer Acquisition Cost；
- Repeat Purchase Metrics。

### 财务数据

- Free Cash Flow；
- FCF Margin；
- Net Debt；
- Interest Coverage；
- ROIC；
- ROE；
- Share Count；
- Dividends；
- Buybacks；
- Capital Expenditure。

### 风险数据

- Regulatory Risk；
- Litigation Risk；
- Tax Exposure；
- Product Concentration；
- Customer Concentration；
- Health Externality Exposure。

并非所有公司都公开全部经营数据。缺失数据必须标记，不允许通过猜测填补。

## 6.3 数据来源优先级

1. SEC 官方申报；
2. 公司正式年报及季度报告；
3. 公司投资者关系披露；
4. 监管机构资料；
5. 可信第三方数据；
6. 其他公开研究资料。

每个字段必须记录：

- 公司；
- 财务期间；
- 公布日期；
- 数据取得日期；
- 数据来源；
- 原始值；
- 标准化值；
- 计算公式；
- 置信度。

## 6.4 历史数据规则

必须防止：

- 财务发布日期前使用数据；
- 后续修订数字污染历史；
- 退市公司缺失；
- ADR 和普通股身份混淆；
- 拆股与股息重复调整；
- 不同公司的会计口径直接混用。

## 6.5 必须交付

```text
data/company_fundamentals.parquet
data/company_operating_metrics.parquet
data/company_events.csv
data/source_registry.csv
data/point_in_time_manifest.json
reports/P2_DATA_QUALITY_REPORT.md
reports/P2_ACCEPTANCE_REPORT.md
```

## 6.6 验收标准

- 关键字段可追溯。
- 历史发布日期正确。
- 数据标准化规则完整。
- 缺失值明确标记。
- 原始数据 SHA-256 完整。
- 数据重复运行结果一致。
- 能识别历史股票身份变化。
- 幸存者偏差得到明确处理。

若历史数据不足以支持可信的点时研究，停止正式历史回测。

---

# 七、P3：选股与估值模型

**预计时间：4–6个工作日**

## 7.1 目标

将商业研究转化为可执行的公司评价和选股规则。

## 7.2 建立三个独立模型

### A. Business Quality

衡量：

- 重复购买；
- 品牌壁垒；
- 定价权；
- 消费习惯稳定性；
- 客户留存；
- 市场地位。

### B. Financial Quality

衡量：

- FCF 稳定性；
- FCF 转换率；
- ROIC；
- 负债；
- 盈利质量；
- 股东回报质量。

### C. Valuation

衡量：

- FCF Yield；
- EV/EBIT；
- EV/FCF；
- 历史估值；
- 盈利增长与估值关系；
- 资本回报率与估值关系。

估值必须独立于商业质量。

优秀公司不等于任何价格都值得买入。

## 7.3 实验对照

- M0：原始 SOFT 15；
- M1：SOFT 12；
- M2：Business Quality；
- M3：Business Quality + Financial Quality；
- M4：Business Quality + Financial Quality + Valuation。

M2–M4 为研究候选，不允许提前根据历史表现挑选最终模型。

## 7.4 必须交付

```text
config/scoring_rules.yaml
config/valuation_rules.yaml
src/business_quality.py
src/financial_quality.py
src/valuation.py
src/security_selection.py
tests/test_scoring.py
reports/P3_MODEL_SPECIFICATION.md
reports/P3_CANDIDATE_RANKING.csv
reports/P3_ACCEPTANCE_REPORT.md
```

## 7.5 验收标准

- 评分公式明确。
- 所有评分能够解释。
- 相同输入产生相同输出。
- 不存在未来数据。
- 缺失数据不会自动变成高分。
- 评分参数预先锁定。
- 能够在不同公司和不同历史时期重复应用。

如果评分结果主要由主观判断驱动，停止当前模型。

---

# 八、P4：组合构建

**预计时间：3–4个工作日**

## 8.1 目标

研究如何将优秀公司转化为真正可执行的组合。

不再强制四个行业保持固定资本权重。

但必须保留行业集中度、个股集中度和监管风险约束。

## 8.2 三个组合实验

### P4-A：固定基准

原 SOFT 15 权重。

### P4-B：基本面质量权重

按照 Business Quality 和 Financial Quality 分配权重。

### P4-C：质量与估值联合权重

综合：

- 公司质量；
- 财务质量；
- 估值吸引力；
- 个股上限；
- 行业上限；
- 流动性约束。

## 8.3 必须输出

```text
config/portfolio_rules.yaml
src/portfolio_builder.py
tests/test_portfolio.py
reports/P4_PORTFOLIO_SPEC.md
reports/P4_TARGET_WEIGHTS.csv
reports/P4_ACCEPTANCE_REPORT.md
```

## 8.4 验收标准

- 权重合计正确。
- 不存在意外杠杆。
- 个股和行业上限得到执行。
- 权重可以追溯。
- 再平衡时间明确。
- 成本按实际交易金额计算。
- 现金处理规则明确。
- 组合可以完整复现。

如果复杂权重无法比简单权重产生稳定、可解释的改善，保留简单模型。

---

# 九、P5：Better-XLP 历史回测

**预计时间：5–7个工作日**

## 9.1 目标

正式验证 SOFT 16 是否有能力成为 Better-XLP。

## 9.2 对照模型

- SOFT 15；
- SOFT 12；
- SOFT 16-A；
- SOFT 16-B；
- SOFT 16-C；
- XLP。

必要时加入 SPY 作为市场背景对照，但 XLP 始终是主要评价基准。

## 9.3 统一回测口径

- 美元总回报；
- 股息再投资；
- 拆股处理；
- 成交时间；
- 交易成本；
- 现金利率；
- 无风险利率；
- 再平衡日期；
- 可交易历史；
- 证券身份。

信号生成与交易执行必须严格分离。

禁止使用当日收盘信号获得当日完整收盘到收盘收益。

## 9.4 主要绩效指标

| 指标 | 用途 |
|---|---|
| CAGR | 长期复利 |
| Annual Excess Return | 相对 XLP 超额收益 |
| Sharpe | 风险调整收益 |
| Sortino | 下行风险调整收益 |
| Maximum Drawdown | 最大损失 |
| Calmar | 回撤与复利 |
| Tracking Error | 相对基准波动 |
| Information Ratio | 超额收益效率 |
| Turnover | 交易活动 |
| Dividend Contribution | 股息贡献 |

## 9.5 统计检验

- 配对区块 Bootstrap；
- 超额收益置信区间；
- Sharpe 差异；
- Sortino 差异；
- 滚动三年表现；
- 逐股剔除；
- 逐年剔除；
- 成本敏感性；
- 参数敏感性；
- 多重检验说明。

必须防止通过大量试验挑选历史表现最好的模型。

## 9.6 必须交付

```text
data/daily_nav.csv
data/daily_weights.csv
data/monthly_returns.csv
data/trades.csv
data/attribution.csv
data/benchmark_comparison.csv
reports/P5_PERFORMANCE_REPORT.md
reports/P5_STATISTICAL_REPORT.md
reports/P5_ACCEPTANCE_REPORT.md
```

## 9.7 验收标准

- XLP 与 SOFT 口径一致。
- 历史 NAV 可以复现。
- 交易成本完整。
- 股息完整。
- 超额收益计算正确。
- 不存在前视偏差。
- 统计结果有置信区间。
- 能解释收益来源。
- 能识别主要风险来源。

如果 SOFT 16 无法在预先规定的比较标准下表现出足够的 Better-XLP 潜力，不进入策略升级阶段。

允许保留有研究价值的商业发现，但停止无效的参数优化。

---

# 十、P6：独立技术审计

**预计时间：3–5个工作日**

## 10.1 目标

独立验证 P1–P5 的全部研究结果。

开发 Codex 不得单方面验收自己生成的代码和报告。

使用独立 Codex 审查任务，从冻结 Commit 开始审查。

## 10.2 审计范围

1. 数据发布日期；
2. 历史股票池；
3. 幸存者偏差；
4. 前视偏差；
5. 股票身份；
6. ADR；
7. 股息；
8. 拆股；
9. 交易执行；
10. 交易成本；
11. 现金收益；
12. XLP 总回报；
13. 组合权重；
14. Bootstrap；
15. 多重检验；
16. 历史 NAV；
17. 数据哈希；
18. Git 版本一致性。

## 10.3 必须交付

```text
reports/P6_INDEPENDENT_AUDIT.md
reports/P6_FINDINGS.csv
reports/P6_REPRODUCIBILITY.md
reports/P6_HASH_MANIFEST.json
reports/P6_ACCEPTANCE_REPORT.md
```

## 10.4 验收标准

- 不存在未解决 P0 缺陷。
- P1 缺陷已经修复或有充分证据说明不影响结论。
- 干净 Git 检出后结果一致。
- 输入文件哈希一致。
- 关键绩效指标可以独立重算。
- 独立审查未发现重大数据或统计问题。

失败后返回原阶段修复，不允许在最终报告中直接覆盖错误结果。

---

# 十一、P7：模型冻结与独立验证

**预计时间：2–3个工作日完成冻结协议，独立观察期另计。**

## 11.1 目标

冻结一个真正可验证的 Better-XLP 候选策略。

## 11.2 冻结内容

- 投资假设；
- 股票池；
- 公司评分；
- 估值规则；
- 组合权重；
- 再平衡；
- 交易成本；
- 数据来源；
- 现金利率；
- 风险指标；
- Git Commit；
- SHA-256。

## 11.3 独立样本

SOFT 16 必须独立设置未参与研发的验证区间。

此前 SOFT 12 已锁定的2027年独立样本不得被 SOFT 16 用于调参或选择模型。

必须在打开新独立样本前冻结：

- 唯一候选模型；
- 参数；
- 对照基准；
- 统计方法；
- 验收门槛；
- 验证窗口。

如果无法建立足够长的独立样本，则保持 INCONCLUSIVE，不得把开发样本重新命名为独立样本。

## 11.4 最终交付

```text
reports/P7_FROZEN_STRATEGY.md
reports/P7_OUT_OF_SAMPLE_PROTOCOL.md
reports/P7_ACCEPTANCE_REPORT.md
config/frozen_parameters.yaml
config/frozen_inputs.json
```

## 11.5 最终结果

PASS：
允许进入正式策略升级讨论。

INCONCLUSIVE：
继续保持研究候选，不升级。

FAIL：
停止 SOFT 16 策略升级，保留历史研究资产。

---

# 十二、最终项目停止机制

项目可以因为以下原因停止：

### 工程原因

- 数据无法稳定复现；
- 测试连续失败；
- 历史数据存在无法修复的严重缺陷；
- 交易执行无法合理模拟。

### 投资假设原因

- 重复购买与股东价值缺乏可验证联系；
- 商业质量评分无法形成可靠排序；
- 估值无法产生合理买入纪律；
- 组合无法形成足够的相对 XLP 优势；
- 历史超额收益完全依赖少数偶然赢家；
- 独立样本不能支持投资假设。

项目停止不意味着 V1/V2 失败。

V1/V2 继续冻结和保留，SOFT 16 的失败结果也必须归档。

---

# 十三、Codex 每阶段标准指令

每个阶段采用同一套任务模板：

```text
你正在执行 SOFT 16 Better-XLP 项目。

当前阶段：[P1-P7]

请严格读取：
1. research/soft16/AGENTS.md
2. research/soft16/PROJECT_CHARTER.md
3. 当前阶段实施计划
4. 当前阶段验收标准

执行规则：

第一步：Discovery
只读检查，不修改任何文件。

第二步：Planning
提交实施方案、修改文件清单、测试方案和风险清单。

第三步：等待人工批准。

第四步：Execution
只执行当前阶段获批任务。
不得提前执行后续阶段。

第五步：Verification
运行测试，核对 Git Diff，保存输入输出哈希。

第六步：交付
生成完整阶段报告，包括：
- 实际执行内容；
- 修改文件；
- 测试结果；
- 未解决问题；
- 失败实验；
- Commit SHA；
- SHA-256；
- PASS/REWORK/FAIL 建议。

完成后立即停止。
不得自行修改验收标准。
不得自行进入下一阶段。
不得自行 Push 或 Merge。
```

---

# 十四、项目管理责任划分

| 工作 | Codex | ChatGPT | 用户 |
|---|---|---|---|
| 代码阅读 | 执行 | 审查 | — |
| 数据处理 | 执行 | 验证逻辑 | — |
| 商业研究 | 辅助整理 | 独立分析 | 提供投资理念 |
| 策略设计 | 实现 | 研究审核 | 最终决定 |
| 回测 | 执行 | 检查方法 | — |
| 技术审计 | 提供证据 | 独立审核 | — |
| 阶段验收 | 提交报告 | 提出结论 | 批准 |
| 策略升级 | 不得自行决定 | 提出建议 | 最终批准 |
| 项目停止 | 提交失败证据 | 提出停止建议 | 最终决定 |

---

# 十五、最终项目原则

SOFT 16 不以完成代码为成功。

不以完成回测为成功。

不以历史 Sharpe 最高为成功。

真正的成功是找到一套能够证明自身商业逻辑、能够公平超越 XLP、能够长期复现、能够通过独立验证的投资方法。

如果最终没有找到这样的策略，就停止项目。

**不允许为了证明 SOFT 值得存在，而不断调整实验规则。**

项目应该接受证据，而不是要求证据服从项目。

**最终目标：Better Business → Better Valuation → Better Portfolio → Better XLP。**
