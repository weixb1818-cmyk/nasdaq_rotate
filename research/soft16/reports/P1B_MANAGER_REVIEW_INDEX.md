# SOFT 16 P1-B 独立验收审查索引

**结论 PASS。审查材料完整，可以交项目经理独立验收。**

本次复核日期为 2026-12-11 UTC。原网络探测时点保留到秒。维持原 Discovery 的技术 PASS 和「申请方案 C 限量验证」建议。证据支持评估候选发现的可行性。是否批准正式 P1-B 由项目经理决定。

## 1. Git 状态与交付范围

| 项目 | 核验结果 |
|---|---|
| 原工作区 | Ubuntu 独立工作树，执行只读核验 |
| 分支 | `research/soft16-p1b-universe` |
| 审查对象 | [`7c37c64eaba499f63fc2df59fae6933301b8d8a2`](https://github.com/weixb1818-cmyk/nasdaq_rotate/commit/7c37c64eaba499f63fc2df59fae6933301b8d8a2) |
| 父提交 | `807f3dee23d27e58b0a4ee8fdff3d1289d23734c` |
| 工作区与索引 | `git status --short --branch --untracked-files=all` 只显示 `## research/soft16-p1b-universe`。Porcelain、未暂存及已暂存差异均为空 |
| Commit 变更 | 仅新增下列四个既定交付文件，共 200 行，零删除。`git diff --check` 通过，重生成的完整 Diff 与已有 Patch 逐字节一致 |
| 冻结保护 | 七份基准输入哈希通过。P0、P1-A、章程和门禁均未改动。SOFT 15 原工作区仍在 `6701336f74d5c82e840ee0523594e7cac8ed345c`，已跟踪文件无变更 |
| GitHub 归档 | 原审查基准与四份交付文件逐字节保留。后续独立归档提交增加本索引和证据。 |

```text
 research/soft16/reports/P1B_CANDIDATE_UNIVERSE.csv |  35 +++++++
 research/soft16/reports/P1B_DATA_AVAILABILITY.csv  |  11 +++
 research/soft16/reports/P1B_RECOMMENDATION.md      |  46 +++++++++
 .../soft16/reports/P1B_UNIVERSE_FEASIBILITY.md     | 108 +++++++++++++++++++++
 4 files changed, 200 insertions(+)
```

[完整 Git Diff](P1B_REVIEW_EVIDENCE/P1B_UNIVERSE_GIT_DIFF.patch) · [七份输入 SHA-256](P1B_REVIEW_EVIDENCE/P1B_INPUT_SHA256SUMS.txt) · [四份输出 SHA-256](P1B_REVIEW_EVIDENCE/P1B_OUTPUT_SHA256SUMS.txt) · [发布索引及证据 SHA-256](P1B_REVIEW_EVIDENCE/P1B_REVIEW_SHA256SUMS.txt)

## 2. 四份完整原件

以下是从指定 Commit 直接导出的文件，每份均与原 Ubuntu 工作区和已归档的 SHA-256 一致。

| 原件 | SHA-256 |
|---|---|
| [P1B_UNIVERSE_FEASIBILITY.md](P1B_UNIVERSE_FEASIBILITY.md) | `799210f2f88711b8e03ee2bf457d9c688afa6523d7b8333bf61512781428b3d4` |
| [P1B_CANDIDATE_UNIVERSE.csv](P1B_CANDIDATE_UNIVERSE.csv) | `93a2efa27550d304ab2739a9385ec3bb5875687cfe18fca7792092f0a20b3456` |
| [P1B_DATA_AVAILABILITY.csv](P1B_DATA_AVAILABILITY.csv) | `1226678d0d5a6aca0156d7b020681af1eee4b6562291d8189a3f7690df51d972` |
| [P1B_RECOMMENDATION.md](P1B_RECOMMENDATION.md) | `e0a787b3ea87fe226e882e308afd62156111120075393ced00dac790a4c19870` |

## 3. 原始目录、统计与样本

| ID | 获取 UTC | HTTP 与字节 | 原件 SHA-256 |
|---|---|---|---|
| [U01](P1B_REVIEW_EVIDENCE/U01.raw) | 2026-12-11T14:47:19+00:00 | 200 · 347,641 | `aab6dc97d4eba8b3a7bbcde5c9c07cc3fb53f82c5430f002ab3e41b3776ace99` |
| [U02](P1B_REVIEW_EVIDENCE/U02.raw) | 2026-12-11T14:47:19+00:00 | 200 · 546,205 | `02251f8c42c3cedf4c42d7244cd81dac0a7c7f25a3f6528db7afc27c9c5c5f75` |
| [U05](P1B_REVIEW_EVIDENCE/U05.raw) | 2026-12-11T14:47:19+00:00 | 200 · 157,943 | `687e8bc66a80df9ad5445668d5d8e2b0063bd6b436cd994501be5ec713c3dbb3` |
| [U06](P1B_REVIEW_EVIDENCE/U06.raw) | 2026-12-11T14:47:19+00:00 | 200 · 3,699,715 | `e0cc414720f9520adb0923bc4e49b1b023236faed6245a4c10ac50b161ebf32a` |

两份证券目录的尾标均为 `1211202609:31`，按原字符串保留。剔除每个文件的表头和尾标，使用 U01 的 `Symbol` 与 U02 的 `ACT Symbol` 做逐字比较。重算得到 U01 5,604 行、U02 7,726 行，文件内重复代码和跨文件交集均为零，共 13,330 个本次快照中的目录代码。统计保留 `ETF=Y` 的 5,892 行及 `Test Issue=Y` 的 38 行，标志计数分别统计。多类股、存托证券等亦保留，计数单位为证券记录。 [Nasdaq 字段定义](https://www.nasdaqtrader.com/Trader.aspx?id=SymbolDirDefs) · [U01 来源](https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt) · [U02 来源](https://www.nasdaqtrader.com/dynamic/SymDir/otherlisted.txt)

[原 SOFT 15 候选配置](P1B_REVIEW_EVIDENCE/legacy-universe.csv) 与冻结 Commit `7e292412ab7dd4b5a650c55f73ca86d253002f15:config/universe.csv` 逐字节一致，SHA-256 为 `cfea815ce9a68627cf5e861e61fc00bf804606b96aa7d0db5065b8472e9e20a5`。只用其中 26 条原候选名称、代码和旧类目。数据源中新加的 6 条由编辑指定，COST、PG、CHWY 用于披露口径，PLNT、ROL、ORLY 仅用于格式和业务线索。BF.A 和 SPY 是同发行人及 ETF 测试对照。合计 **34 行，32 行匹配目录**。材料可以重放样本匹配，六条新增例子没有独立的事前抽样记录或随机抽样证明。

### 26 条原线索逐条核验

原件行号从 1 起算，包含表头。证券类型为目录初核，独立法律分类证据另列。目录所列市别为快照有效范围。

| 原线索 | 匹配代码 | 原件行或场外依据 | 类型及限制 |
|---|---|---|---|
| KO | KO | [U02](P1B_REVIEW_EVIDENCE/U02.raw) 第 3,937 行 | 普通股，目录原标签 |
| MNST | MNST | [U01](P1B_REVIEW_EVIDENCE/U01.raw) 第 3,206 行 | 普通股，目录原标签 |
| SBUX | SBUX | [U01](P1B_REVIEW_EVIDENCE/U01.raw) 第 4,410 行 | 普通股，目录原标签 |
| CELH | CELH | [U01](P1B_REVIEW_EVIDENCE/U01.raw) 第 1,018 行 | 普通股，目录原标签 |
| KDP | KDP | [U01](P1B_REVIEW_EVIDENCE/U01.raw) 第 2,769 行 | 普通股，目录原标签 |
| PEP | PEP | [U01](P1B_REVIEW_EVIDENCE/U01.raw) 第 3,839 行 | 普通股，目录原标签 |
| BROS | BROS | [U02](P1B_REVIEW_EVIDENCE/U02.raw) 第 940 行 | 普通股子类别，目录原标签 |
| PM | PM | [U02](P1B_REVIEW_EVIDENCE/U02.raw) 第 5,285 行 | 普通股，目录原标签 |
| MO | MO | [U02](P1B_REVIEW_EVIDENCE/U02.raw) 第 4,433 行 | 纽交所代码匹配。CSV 类型为 UNKNOWN，本轮补核 10-K 为普通股 |
| BTI | BTI | [U02](P1B_REVIEW_EVIDENCE/U02.raw) 第 980 行 | 交易所 ADR，目录原标签 |
| IMBBY | 无交易所匹配 | U01/U02 均无；[存托依据](https://www.imperialbrandsplc.com/investor-hub/shareholder-centre/managing-your-shares) | OTCQX，有赞助 ADR，1:1 |
| TPB | TPB | [U02](P1B_REVIEW_EVIDENCE/U02.raw) 第 6,754 行 | 普通股，目录原标签 |
| JAPAY | 无交易所匹配 | U01/U02 均无；[存托依据](https://depositaryreceipts.citi.com/adr/guides/unsponlink.aspx?Link=PDF&region=ASIA#page=15) | OTC，非赞助 ADR，1 ADR 对应 0.5 股普通股 |
| DEO | DEO | [U02](P1B_REVIEW_EVIDENCE/U02.raw) 第 1,682 行 | 交易所 ADS，另有原始披露 |
| BUD | BUD | [U02](P1B_REVIEW_EVIDENCE/U02.raw) 第 988 行 | 交易所 ADR，目录原标签 |
| STZ | STZ | [U02](P1B_REVIEW_EVIDENCE/U02.raw) 第 6,467 行 | 普通股，目录原标签 |
| BF-B | BF.B | [U02](P1B_REVIEW_EVIDENCE/U02.raw) 第 716 行 | B 类普通股，发行人资料核对 |
| TAP | TAP | [U02](P1B_REVIEW_EVIDENCE/U02.raw) 第 6,526 行 | 普通股子类别，目录原标签 |
| ABEV | ABEV | [U02](P1B_REVIEW_EVIDENCE/U02.raw) 第 31 行 | 交易所 ADS，另有原始披露 |
| FLUT | FLUT | [U02](P1B_REVIEW_EVIDENCE/U02.raw) 第 2,552 行 | 普通股，目录与发行人资料一致 |
| DKNG | DKNG | [U01](P1B_REVIEW_EVIDENCE/U01.raw) 第 1,423 行 | 普通股子类别，目录原标签 |
| LVS | LVS | [U02](P1B_REVIEW_EVIDENCE/U02.raw) 第 4,177 行 | 普通股，目录原标签 |
| MGM | MGM | [U02](P1B_REVIEW_EVIDENCE/U02.raw) 第 4,327 行 | 普通股，目录原标签 |
| WYNN | WYNN | [U01](P1B_REVIEW_EVIDENCE/U01.raw) 第 5,442 行 | 普通股，目录原标签 |
| PENN | PENN | [U01](P1B_REVIEW_EVIDENCE/U01.raw) 第 3,838 行 | 普通股，目录原标签 |
| CHDN | CHDN | [U01](P1B_REVIEW_EVIDENCE/U01.raw) 第 1,066 行 | 普通股，目录原标签 |

- BF-B 的旧代码映射到 BF.B。BF.A 和 BF.B 是同一发行人的两类证券，两份目录行并存。FLUT 为纽约挂牌普通股。公司公告记录其英国挂牌和交易自 2026-08-03 07:00 英国时间取消。两例说明保留证券层历史关联的必要性。 [Brown-Forman 股份类别](https://investors.brown-forman.com/investors/stock-information/stock-quote/default.aspx) · [Flutter 公告](https://flutter.com/investors/shareholder-information/london-stock-exchange-listing/)
- DEO 的目录标签写作 Common Stock，发行人确认纽约线为 ADS，每份对应 4 股普通股。BUD 的发行人及 ABEV 的 20-F 与目录分类一致。BTI 目录明确含 ADR，基础股与存托条件不从目录标签推断。MO 原证券类型留为 UNKNOWN，本轮从其 10-K 封面核对为纽约挂牌普通股，原 CSV 保持原样。 [Diageo ADS](https://www.diageo.com/en/investors/shareholder-centre/adr-shares/adr-shares-faqs) · [AB InBev ADR](https://www.ab-inbev.com/investors/share-information/adr-program-for-us-investors) · [Ambev 20-F](https://www.sec.gov/Archives/edgar/data/1565025/000129281426000640/abevform20f_2025.htm) · [Altria 10-K](https://www.sec.gov/Archives/edgar/data/764180/000076418026000017/mo-20251231.htm)
- IMBBY 和 JAPAY 均确认为 OTC 存托证券。IMBBY 每份对应 1 股普通股、JAPAY 每份对应 0.5 股普通股。两个美国交易所文件对这两个代码均无匹配。这组证据仅确认本次快照及存托路径，未审计 ADR 历史比例、费用、股息、流动性或主市场历史。 [Imperial Brands OTCQX 项目](https://www.imperialbrandsplc.com/investor-hub/shareholder-centre/managing-your-shares) · [Citi 非赞助存托清单](https://depositaryreceipts.citi.com/adr/guides/unsponlink.aspx?Link=PDF&region=ASIA#page=15) · [BNY JAPAY 资料](https://www.adrbny.com/directory/dr-details.471105205.html)

## 4. SEC 请求、时点与可复算原值

U05 与 U06 都是无需登录的 GET，响应为 HTTP 200 JSON。用 U05 的 `cik`、`tickers`、`exchanges`、`filings.recent` 核实 Costco 的 `0000909832`、`COST`、Nasdaq 和 accession。相同下标读取 `form`、`reportDate`、`filingDate`、`acceptanceDateTime`、`primaryDocument`。U06 从 `facts.us-gaap.<tag>.units.USD` 取财务记录，用 accession、`start`、`end`、`filed` 和表单交叉匹配。三个年度的比较行共享同一 accession 及 `fy=2026`，仅按 `fy` 会误选。 [U05 实际请求](https://data.sec.gov/submissions/CIK0000909832.json) · [U06 实际请求](https://data.sec.gov/api/xbrl/companyfacts/CIK0000909832.json) · [SEC 接口说明](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)

| 时点或标识 | 核验值 |
|---|---|
| accession、表单和主文件 | `0000909832-26-000093` · 10-K · `cost-20260830.htm` |
| 样本财务期间 | 2025-09-01 至 2026-08-30 |
| 申报日期 `filingDate` 与事实值的 `filed` | 2026-10-07 |
| API 接收时刻 | `2026-10-07T01:13:15.000Z`，转换为美东为 2026-10-06 21:13:15 EDT，等于 SEC 索引显示的接收时钟 |
| 点时限制 | 期末只标识测量窗口。此处保留申报与接收时间，未核更早收入公告、历史可用性或全市场的原申报归档。进入历史研究前须为每项证据验证首次公开时点及 P1-A 可交易时点 |

[SEC 正式申报索引](https://www.sec.gov/Archives/edgar/data/909832/000090983226000093/0000909832-26-000093-index.htm)

| 科目 | US GAAP Tag | 当期 Company Facts，美元 | 同一份 10-K 的现金流表，百万美元 |
|---|---|---:|---:|
| 经营活动现金净流入 | `NetCashProvidedByUsedInOperatingActivities` | 15,817,000,000 | 15,817 |
| 购置物业、厂房及设备现金流出 | `PaymentsToAcquirePropertyPlantAndEquipment` | 6,435,000,000 | (6,435) |

资本开支的 Facts 记录为支出金额，报表现金流列以负号表示。两字段抽取结果与同一份 10-K 对上，最早期末 2008-08-31 是归档 JSON 的表内极值，不能证明中间每个时点都有完整的原始可用快照。两个字段仅提供公司现金流口径的证据。独立客户留存、定价效率和 ROIC 均未由此得到验证。 [Costco 10-K 现金流量表](https://www.sec.gov/Archives/edgar/data/909832/000090983226000093/cost-20260830.htm)

## 5. 十项指标与证据状态

「已实际验证」表示可重算的保存原件，或已定位阅读的原申报定义。当只有浏览核读时，仅确认披露的原文和口径。「官方来源、底表未验」用于调查、方法和统计入口。「推测」用于未来方法的有效性和工时。「数据无法取得」在本包表示未从目前有权访问的来源取得，保留 UNKNOWN。

| 指标 | 来源索引 | 实际核验结果 | 未核或不可得 |
|---|---|---|---|
| M01 家庭级复购 | U10/U11/U12/U13/U32 | 调查窗与面板授权条件已核 | 家庭长期品牌交易队列未取。短窗购买分布不能替代相同家庭长期复购 |
| M02 客户留存 | U07/U08/U10/U11 | 读过 Costco 会员续费的观察滞后和排除项、Chewy 将部分非订阅交易计入 Autoship 客户销售的定义 | 发行人定义的存在已核，客户底表、独立跨公司验证和品牌留存 UNKNOWN |
| M03 替代品可及性 | U10/U12/U31/U32 | 核对调查地理与零售周样本的文件能力 | 同买家、同时间、同地点和同规格的替代集合未取 |
| M04 标准单位成交净价 | U09/U11/U14/U31/U35 | 公开均价与价格量价叙述有来源，U14 主机断开后核对 BLS 官方方法 | 厂商返点后成交净价、同时匹配规格与渠道的数据未取 |
| M05 销量与价格增长拆分 | U09/U16/U22 | 读到 P&G 季报中的量、价、结构及外汇说明 | 同 SKU 独立量价桥、因果归因、跨公司覆盖 UNKNOWN |
| M06 价格弹性 | U14/U31/U33/U35 | 数据源和识别方法文档已定位 | 可信对照、事件变动及所需交易明细未取，未估计弹性 |
| M07 市场份额 | U15/U20/U31 | NAICS 手册原入口通过，官方经济普查表号可定位 | Census 网页底表未读，未核全国品牌份额和匹配分母 |
| M08 自由现金流 | U05/U06/U16/U22/U34 | 已从固定 JSON 复算一个同期间同 accession 的经营现金和 PP&E 支出字段，并与原报对照 | 分部自由现金流、租赁与维持性资本开支调整、全公司覆盖待核 |
| M09 ROIC | U05/U06/U16/U22 | 部分组成字段有固定原始数据 | 可比税后利润、调整后投入资本及分部历史未核，未计算 ROIC |
| M10 品牌溢价 | U10/U11/U14/U31/U35 | 零售价格与扫描档案说明可定位 | 同规格、同渠道、同期间和折扣后的品牌净价未取，未计算溢价 |

M02 和 M05 的申报定义可直接浏览复核。其余 U 编号及 URL 见可行性报告的来源表。 [Costco 10-K](https://www.sec.gov/Archives/edgar/data/909832/000090983226000093/cost-20260830.htm) · [Chewy 10-K](https://www.sec.gov/Archives/edgar/data/1766502/000176650226000034/chwy-20260201.htm) · [P&G 10-Q](https://www.sec.gov/Archives/edgar/data/80424/000008042426000011/pg-20251231.htm) · [十项数据矩阵](P1B_DATA_AVAILABILITY.csv)

## 6. 原失败记录及对建议的影响

[25 项原始探测日志](P1B_REVIEW_EVIDENCE/network_checks.json)保留 URL、请求起始 UTC、最终 URL、HTTP 或错误、正文标记及试读摘要。9 项 200 且命中正文标记，16 项失败或缺标记，其中 13 项 403、2 项 200 未命中、1 项连接断开。以下按影响列出全部 16 项。网页浏览可读时只复核所见内容，对缺存档正文的页面保留重读依赖。

| 探测 ID | 失败与结论影响 |
|---|---|
| U03、U16、U22、U25 | 主机 403。SEC 公开映射与文档可浏览，当前不能据此签署全市场自动接入或覆盖。U05/U06 的单公司成功路径不受影响 |
| U07、U08、U09 | 主机 403。三份申报通过浏览核对定义。本地自动获取、全集覆盖和独立运营数据未验证 |
| U13、U14 | U13 主机 403，U14 连接断开。公开指南及 BLS 正式均价方法可查，缺长期品牌底表和可识别净价 |
| U15 | 主机 403，浏览受 JavaScript 限制。可定位表号，行业表值及品牌份额未核 |
| U17、U18、U24 | 主机 403。浏览能定位正式表和 ADR 公告，本轮未取得足以复建历史身份的事件库 |
| U19、U21 | 响应 200 但正文标记未命中。浏览核实 IMBBY OTCQX 身份和 GICS 说明；自动取证未复现 |
| U23 | 主机 403，发行人备用路径有效性 UNKNOWN。JAPAY 改以 Citi/BNY 存托资料核证 |

本轮补查 BTI 的三个浏览入口有访问失败记录，目录证券标签仍可复核。该现象不影响 24 条目录匹配的复算，也未被用于宣称存托条款完整。 [SEC BTI 申报入口](https://www.sec.gov/Archives/edgar/data/1303523/000130352326000017/bti-20251231.htm) · [BAT FAQ](https://www.bat.com/investors-and-reporting/shareholder-information/faq) · [BAT 20-F PDF](https://www.bat.com/content/dam/batcom/global/main-nav/investors-and-reporting/reporting/combined-annual-and-sustainability-report/BAT_Form_20-F_2025.pdf)

## 7. 三方案比较和 A–G 风险检查

| 方案 | 已验证的比较依据 | 未验证判断 |
|---|---|---|
| A 原四行业 | 冻结旧清单和 24+2 分流可重放 | 能否在限定四行业内发现足够可独立核对的经济机制未知，4–8 小时是估算 |
| B 全市场扩张 | 双目录可取得，SEC 全量映射自动下载尚受阻，不能据此建立完整的发行人、分类或历史宇宙 | 较高覆盖和至少 16 小时准备时间是规划判断，未完成全市场实测 |
| C 经营模式优先 | 存在不同可检查的经营披露和单公司现金流数据路径。原名单、外部样本与证券控制可复算 | 发现真实优势、减少漏检、克服披露偏差及 6–9 小时工作量仍需获批后验证 |

| 检查项 | 复核发现及待审查问题 |
|---|---|
| A 证券与企业 | 原报告、原始复算均以证券目录行为单位。38 个测试标志及 5,892 个 ETF 标志进一步说明不能用该数作为公司数。 |
| B ADR、OTC 与普通股 | 两条 OTC 证据足够分流，DEO 标签冲突已有发行人说明。BF 双类别和 FLUT 普通股可核。部分 CIK 字段仍未知，MO 的原类型留空待核是证据边界。本次补核的普通股证据进入本索引。 |
| C SEC 时点 | 样本按实际期间和 accession 同时匹配，财期、申报、接收三者分离。原简表缺时区对照，本索引补齐。未来必须核更早正式公开的时点。 |
| D 现金与商业归因 | 经营现金流和资本开支可核到原报。原文未将两者推作忠诚或定价证据。 |
| E 样本选择 | 26 条为历史先验，6 条为编辑选择，2 条为功能对照。具有知名度、披露及存活偏差，无法推断市场机会频率或方案召回率。 |
| F 申报与宣传 | 核验了「披露怎么定义」，原始运营分母多未取得。下一轮的优势判断须提供独立证据或与原表可审计的勾稽，宣传仍不得升级。 |
| G 可得性偏差 | 当前样本并没有对候选打分或优先入池。若发现流程把容易取证等同于优质，后续会系统性漏掉低披露企业。经理宜要求分别记录来源可得性和业务潜力，并审查非核心类别与低披露挑战样本。 |

待项目经理重点确认方案 C 的预算上限、以交易所经营证券为核心并保留 OTC 留档、抽查遗漏与低披露样本的办法，以及多大证据缺口应停止。尚无可复核的长期家庭级品牌交易、标准单位厂商净价、独立可及性或因果弹性。本轮 PASS 只表示原件、复算和证据限制足够供独立验收。
