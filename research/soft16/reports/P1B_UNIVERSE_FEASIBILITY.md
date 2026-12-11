# SOFT 16 P1-B 美国上市消费企业候选宇宙可行性

**Round A · Discovery · 2026-12-11**

基准是 GitHub `research/soft16` 的最新提交 `807f3dee23d27e58b0a4ee8fdff3d1289d23734c`。已读治理规则、修订章程、门禁和 P1-A 四份冻结文档。章程与机器门禁一致，P0 和 P1-A 已通过，正式 P1-B 执行授权为空，P1-C/P1-D 和 P2–P7 均阻塞。验收报告保留早于最新门禁变更的审阅记录，当前批准状态由后续章程与门禁记录。本轮用户授权 Discovery、Planning 和少量可行性核验。 [基准提交](https://github.com/weixb1818-cmyk/nasdaq_rotate/commit/807f3dee23d27e58b0a4ee8fdff3d1289d23734c) · [章程](../PROJECT_CHARTER.md) · [门禁](../config/stage_gates.json) · [治理规则](../AGENTS.md)

当前基准分支保有 P0、P1-A 和原纳指 ETF 研究材料，未发现正式消费候选宇宙。先前本机的 `025c637ee139ce0d737a0e9aa4a26ed44bd56776` 为四行业规划支线。本研究以修订章程为准，未将该支线的行业限制或拟议工作包带入新基准。

## 候选宇宙定义与身份规则

建立两层记录。企业层以报告主体、主营业务、消费需求传导路径和有效日期为键。证券层保留交易场所、交易代码、原证券名、份额类别、与标的的比例、挂牌生效或终止时点及关联发行人。CIK 是报告主体线索，证券级身份还须核对申报封面、交易所与公司行动。当前仅试读快照，历史资格需另行验证。 [Nasdaq Trader 字段定义](https://www.nasdaqtrader.com/Trader.aspx?id=SymbolDirDefs) · [SEC 映射说明](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data)

| 情形 | 建议范围与处理 |
|---|---|
| 美国上市经营企业 | 候选起点为当前美国全国性证券交易所目录中的经营性普通股或 ADS。消费必需、可选消费用于拓宽入口。用业务分部和客户证据复核分类，纳入其他行业中可说明消费者付费或消费需求传导的业务 |
| ADR/ADS 和海外发行人 | 首批仅考虑美国交易所挂牌证券。核对存托协议、发行人、经济权益、比例、费用、标的交易地和历史事件。OTC 另立覆盖记录。原研究的 IMBBY 和 JAPAY 各有存托证据，均在本次交易所主目录未命中 |
| 双重上市、多类股份 | 保留全部相关证券标识，企业研究只计一次。BF.A 和 BF.B 为两类；旧 BF-B 经映射为 BF.B。DEO 的目录文本标作普通股，发行人披露是 ADS，证实需要查原文。FLUT 的英国退出日期作为身份变化样例 |
| ETF、基金、债券及 SPAC | 把现存 ETF、基金、优先股、债券、认股权证、单位及壳公司保留在排除记录。SPAC 在完成合并、交易资格生效和公开经营报告可用后才重新评价。目录标志与申报封面交叉核验 |
| 退市、并购、改名或转板 | 当期发现仅用当期版本，后续历史重建需保存证券生效起止、原代码、前后主体与交易资格。用 Form 25、8-K Item 2.01、外资适用披露、交易所与发行人公告对账。若无法同时恢复退市与旧证券身份，不提出历史覆盖或无幸存者偏差结论 |
| 美国交易地与消费地区 | 美国上市和美国消费者收入是不同字段。外资、地区混合、渠道和企业客户占比未能验证时保留 UNKNOWN。行业分类以业务可核查范围为准 |

身份例证来源 [Brown-Forman 股份类别](https://investors.brown-forman.com/investors/stock-information/stock-quote/default.aspx) · [Diageo 存托份额](https://www.diageo.com/en/investors/shareholder-centre/adr-shares/adr-shares-faqs) · [Flutter 退市公告](https://flutter.com/investors/shareholder-information/london-stock-exchange-listing/) · [Imperial Brands ADR](https://www.imperialbrandsplc.com/investor-hub/shareholder-centre/managing-your-shares) · [BNY JAPAY 存托资料](https://www.adrbny.com/directory/dr-details.471105205.html) · [SEC Form 25](https://www.sec.gov/files/form25.pdf) · [SEC Form 8-K](https://www.sec.gov/about/form8-k.pdf) · [SEC SPAC 披露指引](https://www.sec.gov/rules-regulations/staff-guidance/disclosure-guidance/disclosure-special-purpose-acquisition)

## 有限样本实际核验

- Nasdaq Trader 两份文件从主机成功读取，尾标均为 `1211202609:31`，保留原格式。共 13,330 条目录行，其中 5,604 条 Nasdaq、7,726 条其他交易所目录记录。原行包含基金、股份类别及其他证券，不能解释成上市经营公司数量，也不是历史挂牌档案。
- 从冻结 V1 `7e292412ab7dd4b5a650c55f73ca86d253002f15:config/universe.csv` 读取全部 26 条候选线索，仅取名称、旧代码和旧类目。24 条可与交易所目录匹配，IMBBY 和 JAPAY 作为 OTC 边界对照。另加入 6 个预先点名的披露或商业模式示例及 2 个证券身份对照，共 34 行，目录命中 32 行。样本是流程验证，编辑选例、覆盖不完整，没有随机性、评级、排序或入池资格。 [样本及原始目录行](P1B_CANDIDATE_UNIVERSE.csv)
- SEC 全市场证券关联 JSON 主机返回 403，浏览渠道可以验证公开内容和接口说明。单公司 `data.sec.gov` 两个请求成功。从 Costco 的 `submissions` 验证 CIK、交易所与 `0000909832-26-000093`，报告期末 2026-08-30，申报日 2026-10-07，接收时间 `2026-10-07T01:13:15.000Z`。同 accession 的经营现金流与资本开支标签均有字段。此试验确认点时原值路径，不证明全市场映射、本地批量请求或分部字段可用。 [SEC 接口说明](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) · [示例申报](https://data.sec.gov/submissions/CIK0000909832.json) · [示例结构化字段](https://data.sec.gov/api/xbrl/companyfacts/CIK0000909832.json)

## 持续需求如何落到可研究的商业模式

| 模式入口 | 要问的经济问题 | 优先寻找的可复核锚点 | 无法据此推断 |
|---|---|---|---|
| 可标准化消耗品或耗材 | 习惯停留在品类还是留在品牌？提价后标准销量和利润如何？ | 同范围量价桥、可替代品、促销及贡献利润；日用品、重复补货产品和原四行业分别适用 | 出货频仍、名义收入上涨不足以证明同户留存与定价力 |
| 付费会员及订阅 | 同一队列是否续费？收费增加是否由客户选择与价值提供支撑？ | 明确定义、观察窗和分母的续费或存量客户桥，再对照收费、取消条件、营销和现金 | 活跃账户、自动续费、总会员收入无法单独度量可自由退出后的忠诚 |
| 定期服务和必要更换 | 自愿重复合同、质量、网络便利如何影响续签？B2B 或渠道经营能否拆分？ | 合同到期与条款、客户构成、复购分母、服务成本及维持资本开支 | 合同短期锁定、车龄或住宅存量只能说明潜在需求 |
| 分销渠道与复购零售 | 可及性或服务便利能否吸引并保住客户，以及利润流向哪一层？ | 店型、渠道费用、库存和分部现金桥，验证同条件替代与比较边界 | 同店销售、网点数或品牌知名度不能识别切换意愿 |
| 强监管与潜在伤害业务 | 收入在正常合规经营和消费者保护下是否可持续？ | 法规时点、牌照条件、赔付及财务敞口，同法域可比较分母 | 依赖、脆弱消费者收入及阻碍退出不得算竞争优势 |

首轮文档发现三个不同的披露锚点。Costco 报告中的会员续费有可查定义，包含观察滞后和排除项，覆盖该公司的会员口径。Chewy 的 Autoship 客户销售涵盖符合其定义的客户的其他订单，不能重建成熟队列留存。P&G 申报同时有量、价和产品或地理结构叙述，未见足以重建厂商同 SKU 净价的原始交易。这些都是对披露存在及口径的核验，独立验证与因果推断尚未完成。 [Costco 10-K](https://www.sec.gov/Archives/edgar/data/909832/000090983226000093/cost-20260830.htm) · [Chewy 10-K](https://www.sec.gov/Archives/edgar/data/1766502/000176650226000034/chwy-20260201.htm) · [P&G 10-Q](https://www.sec.gov/Archives/edgar/data/80424/000008042426000011/pg-20251231.htm)

## 数据边界、遗漏与证据资格

[数据可得性矩阵](P1B_DATA_AVAILABILITY.csv)逐条列十项指标的定义、来源、核验、跨度、频率、发布时点、费用和代理偏差。公开财报对公司级基础现金流的支持较强，对标准化 ROIC 需要财务桥和附注。长期家庭级品牌复购、真实选择集、厂商净价、价格弹性和同规格品牌净溢价在本轮均未取得合格公开数据，保持 UNKNOWN。短期家庭调查可描述购买事件。NIQ 文档显示存在长期家庭面板和零售扫描数据，两者需要资格及许可，且零售价格通常不足以推断厂商返利。 [P1-A 证据要求](P1A_EVIDENCE_REQUIREMENTS.md) · [FoodAPS 背景](https://www.ers.usda.gov/data-products/foodaps-national-household-food-acquisition-and-purchase-survey/background) · [NIQ Homescan](https://kiltsdata.chicagobooth.edu/docs/datasets/niq-homescan-panel/) · [NIQ RMS](https://kiltsdata.chicagobooth.edu/docs/datasets/niq-rms-scanner/)

GICS 公开方法有助于理解消费分类，项目未确认免费全市场标签授权。NAICS 是经营活动口径；SEC 的 SIC 或原申报文本可用于可重复的初筛线索，分部和多业务集团仍要复核，不能依赖单一代码。目录漏掉 OTC、早已退市的公司及历史版本，披露丰富者也会更易出现。对遗漏用来源挑战流程检查，如以事先定义的同义词、非核心分类和旧名单复核调查入口。记录无匹配、业务拆分失败、披露不足及真正排除，避免把静态清单回填过去。 [GICS 方法入口](https://www.msci.com/indexes/index-resources/gics) · [NAICS 2022](https://www.census.gov/naics/reference_files_tools/2022_NAICS_Manual.pdf)

消费者保护、监管状态及许可数据延用 P1-A 证据等级。E1 原始证据只证明实际被测对象。公司依法申报的报表与经营陈述必须分开，后者要经独立核对或原表勾稽才可提升证据等级。间接变量留在相应观察层，缺数据保持 UNKNOWN，不计作质量分。公司 现金流、ROIC、品牌和行业增长均无法在本轮推出合理估值、股票回报或组合超额。 [P1-A 投资假设](P1A_INVESTMENT_HYPOTHESES.md) · [指标字典](P1A_METRIC_DICTIONARY.csv) · [证伪条件](P1A_FALSIFICATION_CRITERIA.md)

## 自动化边界

| 路径 | 能做与前提 |
|---|---|
| 自动化 | 下载或从已批准缓存读取当期目录，检测全量、文件尾标、ETF/测试标志和代码别名；核 CIK 唯一性、时间戳、accession、币种与单位；抽取公司层 XBRL 可重算项目，记录失配。全国 SEC 映射的可重复接入仍待验证 |
| 半自动 | 从年报项定位业务与财务附注，摘录原定义、页表和实际公开时间，提出跨报表勾稽。监管变动采用同法域原文。访问受限时选公开合规路径或保留失败 |
| 人工判断 | 搞清重复购买原因、有效替代集、品牌偏好与渠道壁垒、定价导致的销量变化、经营口径及消费者伤害。对照失败时应留未验证，不用自动关键词完成实质分类 |
| 成本与权限 | 当前证券目录、官方报表和文档验证无数据采购。需公网公开访问与足够磁盘存放小样本。NIQ、完整历史证券主档、SKU 扫描或品牌队列如需外部权限须另行批准；当前没有许可证，也未核实采购报价 |

## 来源和原始证据

除特别标明，本机探测于 2026-12-11 14:47:19–14:47:21 UTC 启动，检索和交叉核对在同日 14:47–14:49 UTC。记录的 HTTP 状态是本机结果。浏览证据仅表示实际看到公开内容。URL、重定向、错误、时间、范围及响应哈希保存在本地归档 `soft16-p1b-universe-evidence-nubge5pg/network_checks.json`。完整保存 U01、U02、U05、U06 的响应字节；网页浏览核对保留来源、读到的内容要点和定位，未保存完整网页正文。样本行内保存对应目录原行。 [实施建议](P1B_RECOMMENDATION.md)

| ID | 来源 | 结果及限度 |
|---|---|---|
| U01 | [Nasdaq 上市文件](https://www.nasdaqtrader.com/dynamic/SymDir/nasdaqlisted.txt) | 主机 200。目录原文可读 |
| U02 | [其他美国交易所目录](https://www.nasdaqtrader.com/dynamic/SymDir/otherlisted.txt) | 主机 200。目录原文可读 |
| U03 | [SEC 证券映射文件](https://www.sec.gov/files/company_tickers_exchange.json) | 主机 403。浏览可读JSON，主机403；全量映射未拉取 |
| U04 | [Nasdaq Trader 字段定义](https://www.nasdaqtrader.com/Trader.aspx?id=SymbolDirDefs) | 主机 200。检索和主机可读 |
| U05 | [SEC Costco submissions](https://data.sec.gov/submissions/CIK0000909832.json) | 主机 200。主机可读，保留JSON |
| U06 | [SEC Costco Company Facts](https://data.sec.gov/api/xbrl/companyfacts/CIK0000909832.json) | 主机 200。主机可读，保留JSON |
| U07 | [Costco FY2026 10-K](https://www.sec.gov/Archives/edgar/data/909832/000090983226000093/cost-20260830.htm) | 主机 403。浏览核对续费定义；主机403 |
| U08 | [Chewy FY2025 10-K](https://www.sec.gov/Archives/edgar/data/1766502/000176650226000034/chwy-20260201.htm) | 主机 403。浏览核对 Autoship 定义；主机403 |
| U09 | [P&G FY2026 10-Q](https://www.sec.gov/Archives/edgar/data/80424/000008042426000011/pg-20251231.htm) | 主机 403。浏览核对量价结构叙述；主机403 |
| U10 | [NIQ Homescan 说明](https://kiltsdata.chicagobooth.edu/docs/datasets/niq-homescan-panel/) | 主机 200。主机可读，微观数据未取 |
| U11 | [NIQ 许可与订阅](https://www.chicagobooth.edu/research/kilts/research-data/nielseniq/pricing) | 主机 200。主机可读，仅查访问条件 |
| U12 | [USDA FoodAPS 文档](https://www.ers.usda.gov/data-products/foodaps-national-household-food-acquisition-and-purchase-survey/documentation) | 主机 200。主机可读，未入户级数据文件 |
| U13 | [BLS 消费支出公共使用指南](https://www.bls.gov/cex/pumd-getting-started-guide.htm) | 主机 403。浏览核对两周日记，主机403 |
| U14 | [BLS 平均价方法镜像](https://blsmon1.bls.gov/cpi/factsheets/average-prices.htm) | 主机 RemoteDisconnected。主机断开，浏览核对BLS官方方法 |
| U15 | [Census 行业集中度表](https://data.census.gov/table/ECNSIZE2022.EC2200SIZECONCEN) | 主机 403。公开索引可定位官方表号；浏览正文依赖 JavaScript，未读取数据表 |
| U16 | [SEC EDGAR API 文档](https://www.sec.gov/search-filings/edgar-application-programming-interfaces) | 主机 403。浏览核对；SEC主站主机403，数据接口见U05/U06 |
| U17 | [SEC Form 25](https://www.sec.gov/files/form25.pdf) | 主机 403。浏览定位原表；主机403 |
| U18 | [SEC ADR 公告](https://www.sec.gov/files/investor/alerts/adr-bulletin.pdf) | 主机 403。浏览定位，主机403 |
| U19 | [Imperial Brands ADR 页](https://www.imperialbrandsplc.com/investor-hub/shareholder-centre/managing-your-shares) | 主机 200。浏览核对身份，主机200但正文标记未命中 |
| U20 | [美国 Census NAICS 手册](https://www.census.gov/naics/reference_files_tools/2022_NAICS_Manual.pdf) | 主机 200。主机PDF成功，分类定义而非证券成员表 |
| U21 | [MSCI GICS 方法说明](https://www.msci.com/indexes/index-resources/gics) | 主机 200。浏览核对，主机200但正文标记未命中 |
| U22 | [SEC 财务报表数据目录](https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets) | 主机 403。浏览有季度数据表，主机403 |
| U23 | [Japan Tobacco 备用发行人入口](https://www.jt.com/investors/stock/adr/index.html) | 主机 403。主机403，路径有效性UNKNOWN；身份另以U26/U30核对 |
| U24 | [SEC Form 8-K](https://www.sec.gov/about/form8-k.pdf) | 主机 403。浏览定位 Item 2.01，主机403 |
| U25 | [SEC EDGAR 检索说明](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data) | 主机 403。浏览确认证券关联档案说明，主机403 |
| U26 | [Citi 非赞助存托列表](https://depositaryreceipts.citi.com/adr/guides/unsponlink.aspx?Link=PDF&region=ASIA#page=15) | 浏览确认 JAPAY 1:2，存托没有构成美国交易所挂牌 |
| U27 | [Flutter 英国上市退出披露](https://flutter.com/investors/shareholder-information/london-stock-exchange-listing/) | 浏览确认公告所列有效日和继续纽约挂牌 |
| U28 | [Diageo ADS 官方FAQ](https://www.diageo.com/en/investors/shareholder-centre/adr-shares/adr-shares-faqs) | 浏览确认 DEO 对应 ADS、1:4 |
| U29 | [Brown-Forman 股份类别](https://investors.brown-forman.com/investors/stock-information/stock-quote/default.aspx) | 浏览验证 BF.A 和 BF.B 同一企业 |
| U30 | [BNY Japan Tobacco 存托条目](https://www.adrbny.com/directory/dr-details.471105205.html) | 浏览确认 OTC 身份；历史挂牌记录不在此表 |
| U31 | [NIQ RMS Scanner 文档](https://kiltsdata.chicagobooth.edu/docs/datasets/niq-rms-scanner/) | 浏览核对周级原观测、年更新与订阅，底表未取得 |
| U32 | [USDA FoodAPS 历史背景](https://www.ers.usda.gov/data-products/foodaps-national-household-food-acquisition-and-purchase-survey/background) | 浏览核对入户时间和家庭七日观察 |
| U33 | [消费者惯性识别方法](https://onlinelibrary.wiley.com/doi/10.1111/j.1756-2171.2010.00106.x) | 公开摘要区分习惯与固定偏好，用作方法而非个股结果 |
| U34 | [SEC 非GAAP 财务指引](https://www.sec.gov/rules-regulations/staff-guidance/corporation-finance-interpretations/non-gaap-financial-measures) | 公开指引§102.07路径用于FCF口径，沿用P1-A已核来源 |
| U35 | [BLS 平均价官方方法](https://www.bls.gov/cpi/factsheets/average-prices.htm) | 浏览核对规格与零售均价用途 |
| U36 | [其他披露筛查样例](https://www.sec.gov/edgar/search/) | PLNT、ROL、ORLY 只定位原申报链接，逐项URL见样本，未做公司实证 |

共探测 25 个主机入口，9 个命中正文标记。其余含访问错误或标记未命中。固定原件 SHA-256 可用于重算样本。

- `U01.raw` · `aab6dc97d4eba8b3a7bbcde5c9c07cc3fb53f82c5430f002ab3e41b3776ace99`
- `U02.raw` · `02251f8c42c3cedf4c42d7244cd81dac0a7c7f25a3f6528db7afc27c9c5c5f75`
- `U05.raw` · `687e8bc66a80df9ad5445668d5d8e2b0063bd6b436cd994501be5ec713c3dbb3`
- `U06.raw` · `e0cc414720f9520adb0923bc4e49b1b023236faed6245a4c10ac50b161ebf32a`
- V1 原候选配置 `legacy-universe.csv` · `cfea815ce9a68627cf5e861e61fc00bf804606b96aa7d0db5065b8472e9e20a5`
