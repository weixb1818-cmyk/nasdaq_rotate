# SOFT 16 P1-A 证据要求

## 证据强度与使用边界

| 等级 | 最低要求 | 使用方式 |
|---|---|---|
| E1 直接证据 | 原始法定财报、监管决定、正式牌照或经核验的原始交易或买家观察。记录指标定义、覆盖、时点及原文定位 | 支持对应的观察事实。因果归因仍需满足识别条件 |
| E2 经核验披露 | 可定位的公司披露、数据商汇总或学术结果，公开方法与样本边界，且关键数值可从独立来源核对或与原始报表勾稽 | 在披露适用范围内使用。被研究公司以外的实证结论仅作为方法或外部证据 |
| E3 间接代理 | 来源明确但无法直接测量待证变量，如同店销量、品类市占或行业物价 | 单独记录，检查偏差方向和缺失机制。用来形成待检验假设 |
| E4 未核验或缺失 | 无方法的宣传、模糊口径、仅有二手转述、受限样本无法取得、无原文或无可比期间 | 原样标注或留空，禁止作为事实、填补为零或用于推断优势 |

采用可支持具体主张的最高等级。财务数值可以达到 E1，公司对增长原因的陈述仍需独立证据。购买面板须核对抽样权重、漏报和流失，财务数据须核对原申报与后续修订。复购或市占与某一动机之间的联系，需要直接机制证据或事前设定的识别设计。加总口径不一致时保持分开。公开说明书可用于记录数据能力，数据能否取得及字段覆盖须另行验证。 [NIQ Homescan 研究说明 S05](https://kiltsdata.chicagobooth.edu/docs/datasets/niq-homescan-panel/)

## 观察与溯源规则

- **购买与产品观察**。保存品类、品牌、公司归属有效期、商品规格、地区、渠道、队列进入日、观察窗、人数和样本权重。区分消费者退出、退出面板、缺货、季节性、促销前抢购和同一家庭多渠道购买。品牌选择测试须证明可比替代品在价格和地点上现实可及。样本只覆盖自选会员时单列。
- **财务与监管点时观察**。记录原始报告期、申报实体、原币、单位、文件版本或 accession、原文段落、首次公开时间及其时区、抓取时间、可用交易时点、来源 URL 和原文件哈希。日期可知且发布时间不可知时，从当地披露日之后的首个适用交易时段使用。已知分钟时刻也只用于随后可执行的时点。监管事实另记生效日、适用对象、法域和是否为生效规则、拟议措施、已裁决事实或未裁决指称。修订在公开后作为新记录，保留旧版本。 [SEC EDGAR 数据接口 S08](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
- **现金标准化**。保留 GAAP 或 IFRS 原值及现金流分类。给出季度现金流 YTD 差分的同口径版本，单列经营租赁、融资租赁和利息的现金分类差异。现金流表达式、现金税、并购款、法律赔付和必要资本开支建立明细桥。行业口径无法统一时分组呈现。
- **证券与基准观察**。公司、证券、上市地、币种、合并及拆股分别记录，保存公司行动生效日与 ADR 比率。现金分配以可验证的同类 USD 投资者口径处理。XLP 使用市场成交价格口径的股息再投资收益，按一致的时间和可交易日对照。历史费用和再投资的差异须披露。
- **有效性状态**。每条证据保存主张、假设 ID、指标 ID、直接或代理角色、证据等级、版本、公式、样本分母、可用时点及缺失原因。缺失可分为未披露、未取得、定义不可比和识别失败。可用于检验的样本须能独立追到原值。不发布受限或个人级数据。
- **消费者风险**。牌照与执法使用监管原文和裁决状态，健康机制使用公共卫生或临床资料。损害、严重财务困境及被排除客户指标使用匿名汇总和清晰分母。高风险客户收入集中度无法披露时保留缺口。牌照所限的市场进入与法规对获客、收费和销售的约束分别记录。 [英国博彩监管公示登记册 S16](https://www.gamblingcommission.gov.uk/public-register)

## 来源登记

外部资料用于定义、方法和证据路径。本阶段只核对公开内容或可访问摘要，未取得家庭交易微观样本，未抓取公司经营数据库。以下为来源定位。指标字典另列各变量实际获得的条件。

| ID | 用途与可核验范围 | 来源 |
|---|---|---|
| S01 | 习惯与稳定线索，综述正文 | [Wood 与 Rünger，2016](https://dornsife.usc.edu/wendy-wood/wp-content/uploads/sites/183/2023/10/wood.runger.2016.pdf) |
| S02 | SRBAI 自动性分量表，公开论文或摘要 | [Gardner 等，2012](https://pmc.ncbi.nlm.nih.gov/articles/PMC3552971/) |
| S03 | 品牌忠诚与简单重复，出版者摘要 | [Jacoby 与 Kyner，1973](https://journals.sagepub.com/doi/abs/10.1177/002224377301000101) |
| S04 | 状态依赖与固定偏好，出版者摘要 | [Dubé、Hitsch 与 Rossi，2010](https://onlinelibrary.wiley.com/doi/10.1111/j.1756-2171.2010.00106.x) |
| S05 | 家庭扫描面板覆盖及获取路径，公开说明 | [Chicago Booth Kilts 与 NIQ](https://kiltsdata.chicagobooth.edu/docs/datasets/niq-homescan-panel/) |
| S06 | 弹性、价格与收入，公开教科书 | [OpenStax](https://openstax.org/books/principles-economics-3e/pages/5-3-elasticity-and-pricing) |
| S07 | 价格指数口径，公开方法 | [BLS CPI Concepts](https://www.bls.gov/opub/hom/cpi/concepts.htm) |
| S08 | 申报文件及申报元数据，公开官方资料 | [SEC EDGAR](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) |
| S09 | FCF 定义及使用限制 §102.07，公开官方指引 | [SEC 非 GAAP 指引](https://www.sec.gov/rules-regulations/staff-guidance/corporation-finance-interpretations/non-gaap-financial-measures) |
| S10 | FCFE、FCFF 与估值，公开课程概要 | [CFA Institute](https://www.cfainstitute.org/insights/professional-learning/refresher-readings/2026/free-cash-flow-valuation) |
| S11 | XLP 产品定位与产品数据入口，公开官方产品信息 | [State Street](https://www.ssga.com/us/en/individual/etfs/state-street-consumer-staples-select-sector-spdr-etf-xlp) |
| S12 | 尼古丁的成瘾风险，公开官方资料 | [FDA](https://www.fda.gov/tobacco-products/health-effects-tobacco-use/nicotine-why-tobacco-products-are-addictive) |
| S13 | 酒精的健康及社会风险，公开官方资料 | [WHO](https://www.who.int/news-room/fact-sheets/detail/alcohol) |
| S14 | 博彩的健康与社会风险，公开官方资料 | [WHO](https://www.who.int/news-room/fact-sheets/detail/gambling) |
| S15 | 博彩监管口径 GGY，公开官方指引 | [UK Gambling Commission](https://www.gamblingcommission.gov.uk/guidance/regulatory-returns-guidance/rr-guidance-how-to-calculate-your-gross-gambling-yield-ggy) |
| S16 | 英国牌照和监管公示入口，公开登记册 | [UK Gambling Commission](https://www.gamblingcommission.gov.uk/public-register) |
| S17 | 分期事件的差分识别方法，出版者摘要 | [Callaway 与 Sant’Anna，2021](https://www.sciencedirect.com/science/article/abs/pii/S0304407620303948) |
