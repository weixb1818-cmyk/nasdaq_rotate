"""Generate the Chinese research report from the actual cached run outputs."""
from pathlib import Path

import pandas as pd


def percent(value):
    return "缺失" if pd.isna(value) else f"{100*value:.2f}%"


def multiple(value):
    return "缺失" if pd.isna(value) else f"{value:.2f}"


def table(headers, rows):
    return "\n".join(["| " + " | ".join(headers) + " |",
                      "| " + " | ".join("---" for _ in headers) + " |",
                      *("| " + " | ".join(map(str,row)) + " |" for row in rows)])


def write_report(metrics, card, coverage):
    output=Path("reports")
    index=metrics.set_index(["model","cost_bps"])
    lead=index.loc[("selected_B",10)]
    replace=card[card.replacement_for.notna()]
    attr=pd.read_csv(output/"sector_attribution.csv").query("model == 'selected_B' and cost_bps == 10")
    stocks=pd.read_csv(output/"stock_attribution.csv").query("model == 'selected_B' and cost_bps == 10")
    stresses=pd.read_csv(output/"stress_tests.csv").query("model == 'selected_B'")
    rolling=pd.read_csv(output/"rolling_returns.csv").query("model == 'selected_B' and cost_bps == 10")
    draw=pd.read_csv(output/"drawdowns.csv").query("model == 'selected_B' and cost_bps == 10").iloc[0]
    approved=card[card.selected]
    kinds={"Caffeine":"咖啡因","Nicotine":"尼古丁","Alcohol":"酒精","Gaming":"博彩","Trading costs":"交易成本"}
    def performance(models):
        rows=[]
        for label,key,cost in models:
            m=index.loc[(key,cost)]
            rows.append([label,percent(m.cagr),percent(m.total_return),percent(m.max_drawdown),
                         percent(m.annual_volatility),multiple(m.sharpe)])
        return table(["组合","CAGR","累计回报","最大回撤","年化波动","Sharpe"],rows)
    variants=[("最终A 等权","selected_A",10),("最终B 目标权重","selected_B",10),
              ("最终C 板块等权","selected_C",10),("初始14只B 去FLUT","baseline_exFLUT_B",10)]
    long_comparisons=variants+[(t,f"{t}_{lead.start}",0) for t in ["SPY","XLP","SCHD"]]
    common=[
        ("初始A","baseline_A",10),("初始B","baseline_B",10),("初始C","baseline_C",10),
        ("最终A","selected_common_A",10),("最终B","selected_common_B",10),("最终C","selected_common_C",10),
        ("初始14只B 去FLUT","baseline_exFLUT_common_B",10),
        *[(t,f"{t}_2024-01-29",0) for t in ["SPY","XLP","SCHD"]],
    ]
    text=f"""# SOFT 15 投资研究报告

研究基准日 **2026-12-10，北京时间**。行情截至当时最近一个已完成的美国交易日 **{lead.end}**。所有回测结果以美元计价。

**最终15只目标权重组合在五年样本中年化 {percent(lead.cagr)}，最大回撤 {percent(lead.max_drawdown)}。跑赢 XLP，落后 SPY 与 SCHD。** 组合在两段指定下跌窗口里较抗跌，但最大收益来源是烟草，去掉整个尼古丁板块后年化降至 {percent(stresses.loc[stresses.case.eq("剔除整个尼古丁板块"),"cagr"].iloc[0])}。这段历史支持把它当作具有行业集中风险的卫星组合来研究。尚无证据支持用它长期替代宽基。

## 1. 公司筛选与最终权重

使用研究日已公开的财报做横截面筛选，任何历史表现均未作为评分或入选条件。四个板块分别保留4、4、4、3只。B模型继承用户的板块权重和原持仓权重，新入选公司承接同板块落选公司的权重。A为15只等权，C为板块各25%、板块内等权。这些权重不是回测优化结果。

{table(["板块","代码","权重","评分","接替"],[[kinds[r.sector],t,percent(r.target_weight),r.score,r.replacement_for if pd.notna(r.replacement_for) else "原有"] for t,r in approved.iterrows()])}

- **KDP替换CELH。** 咖啡胶囊和分销网络支持复购。按最近完整财年的盈利计算，KDP约23.5倍PE，CELH约83.5倍。CELH能量饮料纯度更高，且并购费用影响报告利润。KDP与PEP分数相同，按主题纯度胜出。KDP于2026年完成JDE Peet’s并购，评分里的FY2025现金流和资产负债表均为并购前口径，适用性较弱。新债务、整合与分拆进度需要按并购后报表复核。[KDP三季报](https://www.keurigdrpepper.com/keurig-dr-pepper-reports-q3-results-and-reaffirms-guidance-for-2026/)
- **BF.B替换DEO。** 两者均有知名烈酒品牌。Brown-Forman报告期营业利润率约25.5%、FCF收益率约6.7%，Diageo报告营业利润率约16.1%、公司口径FCF收益率约5.5%。Diageo FY26有机净销售下降2%，异常费用也压低报表利润。Brown-Forman应继续观察主品牌集中度、关税和经销库存。[Diageo FY26 年报](https://www.sec.gov/Archives/edgar/data/835403/000162828026057529/deo-20260630.htm)
- **MGM替换FLUT。** MGM在本口径下现金流占市值更高，具备实体牌照和场地网络。FLUT仍有线上规模和用户优势，但扣除资本化软件和购买无形资产后，FY2025 FCF约4.07亿美元、占收入约2.5%。MGM的FCF未扣融资租赁本金，也不等于可分配现金，估值不能仅凭表面的FCF收益率。这一替换属于研究假设。[Flutter Form 10-K](https://www.sec.gov/Archives/edgar/data/1635327/000163532726000005/flut-20251231.htm)

### 26家公司统一筛选

财务为最近可核实的完整财年，金额以报表本币计，收入单位为十亿。估值以基准日附近的美元市值和最近财年数据估算，并非实时TTM或前瞻倍数。空白项在CSV中保留缺失。全量表含收入增长、毛利率、现金流及资本开支、股息、回购、股本变化、净债务及估值，来源表记录原始标签和披露日期。

{table(["代码","市场","财年末","币种","收入","营业利润率","FCF率","FY PE","FCF收益率","评分","研究依据"],[[t,r.exchange,r.fiscal_end,r.currency,f"{r.revenue/1e9:.2f}",percent(r.operating_margin),percent(r.fcf_margin),multiple(r.pe_fy),percent(r.fcf_yield_fy),r.score,r.thesis] for t,r in card.iterrows()])}

公司披露口径的有机变化包括KO收入 +5%、PM剔除汇率及收并购后的收入 +6.5%、DEO有机净销售 −2%。IMBBY和JAPAY分别披露烟草及新型产品固定汇率收入 +2.1% 和固定汇率核心收入 +13.9%。这些数字所涵盖业务不同。详细来源见[有机增长记录](../config/organic_growth.csv)。

满分100。主题纯度15、复购15、壁垒15、定价权10为有明确业务依据的主观打分，KO、PEP、KDP按混合业务折分。FCF率20、净债务/EBITDA 10、股东回报5、FCF收益率10按代码中的固定规则计分。FCF原则上为经营现金流减现金资本开支，已识别的软件资本开支也扣除。个别公司用原报告定义，已在来源表注明。ROIC仅在年末投入资本与税率可解释时使用简化估算。未确认的债务、收购会计、非控股权益、租赁和准现金科目会影响估值可比性。打分对相邻候选，尤其KDP、PEP、CELH，存在判断误差。

**好企业也有买价约束。** KO、MNST的品牌和渠道得分高，但本口径FCF收益率只有约1.3%、2.3%，估值余量有限。CELH接近84倍历史盈利，增长和现金流转化都要继续验证。SBUX约49倍FY盈利、约3.0% FCF收益率，较依赖利润率和同店修复。以上是估值警示，无法仅凭年报和倍数断言股票绝对不值买。MO和BTI的现金回报较高，需要结合烟草销量、监管、诉讼及新品投入判断持续性。

### 博彩业务与现金流

- Flutter FY2025 体育博彩投注额约538.2亿美元，合并营业收入163.8亿美元，调整后EBITDA 28.45亿美元，平均月度玩家约1,590万。调整后EBITDA与扣软件和无形资产开支后的FCF存在明显差距。FanDuel及国际业务牌照是进入壁垒，税率、促销效率、体育赛果和并购融资则能改变盈利。[Flutter Form 10-K](https://www.sec.gov/Archives/edgar/data/1635327/000163532726000005/flut-20251231.htm)
- DraftKings FY2025 Sportsbook Handle约535.5亿美元，Sportsbook净收入率7.1%，合并营业收入60.55亿美元，调整后EBITDA 6.20亿美元、GAAP净利371万美元。销售及营销费用13.80亿美元，约占收入22.8%，含资本化软件后的FCF约5.16亿美元。月均付费用户400万，管理层把用户增长归于留存及获客，未披露可直接转成同口径留存率或CAC的数字。净收入率已经按公司定义反映促销等因素，不可把投注额乘一个统一费率直接当作可复核GGR。[DraftKings Form 10-K](https://www.sec.gov/Archives/edgar/data/1883685/000188368526000013/dkng-20251231.htm)
- LVS、MGM、WYNN偏线下综合度假村，赌场收入、客房和非博彩业务分开理解。CHDN有赛事品牌、赛马和历史赛马机业务。PENN FY2025资本开支约6.48亿美元，超过经营现金流约5.08亿美元。零售赌场没有与线上同口径的Handle、GGR、CAC、促销及留存序列，未强填为零。VICI、GLPI为产业链物业观察对象。[PENN Form 10-K](https://www.sec.gov/Archives/edgar/data/921738/000092173826000008/penn-20251231.htm)

## 2. 回测结果

### 五年区间 2021-12-09 至 {lead.end}

{performance(long_comparisons)}

### 原始15只共同区间 2024-01-29 至 {lead.end}

{performance(common)}

上面的共同区间用同一日期比较原始与最终15只。含FLUT的原组合只使用其纽约正式上市后的720条日行情。另有去FLUT的14只补充试验，B按原权重同比归一，博彩权重随之下降。补充版本在五年中领先SPY，但在包含初始组合的共同区间仍低于SPY、SCHD。这个结果本身不支持用删股结果反过来选择权重。

最终B在0、10、25 bps的年化分别为 {", ".join(percent(index.loc[("selected_B",c),"cagr"]) for c in [0,10,25])}。五年10 bps口径的价格回报 {percent(lead.price_return)}、总回报 {percent(lead.total_return)}，差值 **{100*lead.dividend_contribution:.2f}个百分点**，含再投资与不同权重漂移的复利效果。该差值不是现金分红率。夏普 {lead.sharpe:.2f}、索提诺 {lead.sortino:.2f}、卡玛 {lead.calmar:.2f}。完整日历年最佳 {int(lead.best_year)} 年 {percent(lead.best_year_return)}，最差 {int(lead.worst_year)} 年 {percent(lead.worst_year_return)}。最大回撤由 {draw.peak_date} 峰值跌至 {draw.trough_date}，{draw.recovery_date} 恢复，距谷底 {int(draw.recovery_calendar_days)} 个自然日。

{table(["滚动窗口","有效观察","最小年化","中位年化","最大年化"],[[int(y),len(z),percent(z.min()),percent(z.median()),percent(z.max())] if len(z := block.annualized_return.dropna()) else [int(y),0,"样本不足","样本不足","样本不足"] for y,block in rolling.groupby("years")])}

[净值图](equity_curve.png) · [回撤图](drawdown.png) · [滚动年化图](rolling_returns.png) · [年度收益](annual_returns.csv) · [个股回报及全部组合指标](portfolio_metrics.csv)

## 3. 收益归因与压力测试

金额归因使用前一日持仓美元价值乘当日总回报，累加后除以期初资金。四板块贡献与交易成本可加总为组合累计回报。

{table(["板块","对最终B累计收益贡献"],[[kinds[r.sector],f"{100*r.contribution:+.2f}个百分点"] for r in attr.itertuples()])}

贡献最高的五只为 {"、".join(f"{r.ticker}（{100*r.contribution:+.2f}pp）" for r in stocks.nlargest(5,"contribution").itertuples())}。剔除区间个股总回报最高两只与剔除板块均为事后敏感性，各组合保持相同起止日。

{table(["历史删减","剔除代码","CAGR","与最终B差"],[[r.case,r.tickers,percent(r.cagr),f"{100*r.change_in_cagr:+.2f}pp"] for r in stresses.query("kind == 'historical_removal'").itertuples()])}

尼古丁子组合剔除PM后的CAGR仍有 {percent(stresses.loc[stresses.case.eq("尼古丁子组合剔除PM"),"cagr"].iloc[0])}，因此历史贡献不只来自PM。整体组合已依赖烟草板块的大部分回报，历史贡献不足以推出未来应加权。博彩在最终B略拖累收益。同样的新增公司、地理市场和监管环境在另一时期可能不同。

{table(["假设冲击","组合即时变化"],[[r.case,percent(r.total_return)] for r in stresses.query("kind == 'hypothetical_1day'").itertuples()])}

假设尼古丁重大监管事件令板块股票同步跌35%，四板块估值压缩情景令所有股票同步跌20%。用期末实际漂移后的权重计算，不预测发生概率，不计冲击后连锁反应。

{table(["真实历史窗口","组合","区间回报","窗口内最大回撤"],[[r.case,r.tickers,percent(r.total_return),percent(r.max_drawdown)] for r in stresses.query("kind == 'historical_window'").itertuples()])}

最终B在两段指定跌市内下跌低于SPY，同时在五年样本的复合回报较低。对照XLP，SOFT15集中在烟草、饮料、酒精和博彩，具有独立的收入因子与股息来源，代价是更高的行业和单股集中度。没有证据表明把烟草设为最高权重会在未来持续提高风险调整回报。博彩的押注额和牌照价值也没有在本样本转化成稳定的组合超额。

## 4. 执行口径与局限

- 每年美国首个交易日按收盘执行。目标权重预先固定，指令在上一交易日收盘后便可确定。首日持有旧仓到收盘，收盘执行后新仓才开始承担收益。建仓同样计费。单边bps对买入与卖出各按实际名义金额收取，不收终局清仓费。全程多头，允许分数股、分红再投资，无现金杠杆。
- 原始收盘价已按拆股统一，含股息调整价用于总回报。分红事件仅用于核对和财务描述。供应商的ADR现金到账净额、预提税、托管费及国际转汇没有逐笔复核。未另扣投资者税、ADR收费、固定最低佣金和OTC价差。SPY、XLP、SCHD按无额外佣金的基金总回报。Sharpe与Sortino用FRED的3个月美国国债收益率，按上一已知值及实际日历天数计息。
- 最终组合同样是从今天的候选和财报倒看历史，使用活到今天的上市公司。上市前数据过滤、避免再平衡前视与消除选股幸存者偏差是三件事。本项目没有逐年时点候选全集、退市股票和原始财报版本库，无法做无幸存者偏差的策略回测。
- 可用含股息日线近五年。Nasdaq另有部分约十年未分红调整的OHLCV，不能直接当十年总回报序列。样本不足10年，没有10年滚动结果。个股结果以各自历史为准；截去FLUT上市前数据后，它的样本不足三年。
- 财报的跨公司有机收入、ROIC、杠杆、博彩GGR、留存及促销费用没有统一披露口径。少数公司已核对专项数据，其余缺失项见评分表。公司报表和市值可能因并购或季度进展不同步，历史FCF收益率仅是研究线索。

[数据审计](data_quality_report.md) · [公司评分](holdings_scorecard.csv) · [分项财务来源](fundamental_sources.csv) · [板块归因](sector_attribution.csv) · [压力测试](stress_tests.csv)
"""
    (output/"SOFT15_Research_Report.md").write_text(text)
    missing=coverage.loc[coverage.grade.eq("B")].index.tolist()
    audit=f"""# 行情、分红及来源审计

从Stock Analysis保存的29条美国上市或OTC交易线共 **{int(coverage.sessions.sum()):,}行有效日线**。所有系列最后交易日2026-12-09。以XNYS交易日历计，覆盖区间内缺失 {int(coverage.missing_count.sum())} 天，零成交量 {int(coverage.zero_volume.sum())} 条。没有填充行情。首末日和逐股成交额详见 [覆盖表](data_coverage.csv)。

| 项目 | 结果 |
|---|---:|
| Nasdaq重叠收盘数 | {int(coverage.nasdaq_overlap.sum()):,} |
| 相差不超过20bps | {int(coverage.nasdaq_matches_within_20bps.sum()):,} |
| 股息列表中落在覆盖期内的事件 | {int(coverage.dividends_reported.sum())} |
| 价格与总回报日变动差异至少2bps的日期 | {int(coverage.implied_adjust_events.sum())} |
| 上述日期在股息表找到同日记录 | {int(coverage.ex_dates_matched.sum())} |
| 有官方出处的覆盖期拆股记录 | {int(coverage.verified_splits.sum())} |
| 因早于正式纽约上市而丢弃的FLUT行情 | {int(coverage.removed_pre_nyse.sum())} |

**分级。** A表示日期和价格检查通过且主要复权调整与股息日对齐。B为二源不足、调整日未对齐或日期缺口，名单 {", ".join(missing)}。A也不保证分红金额逐笔审核。复权序列与股息表用于不同目的，MGM有5笔很小的历史现金分红，2bps事件阈值可能漏掉小额股息。个别初期或ADR分红在历史表中缺失，调整差额保留在[异常表](data_anomalies.csv)。异常的大涨跌保留；不能单凭涨跌幅删除真实行情。

**拆股和ADR。** 四笔已独立核实的股份拆分是SCHD、MNST、CELH、CHDN，详见[公司行动](corporate_actions.csv)。供应商的Close在这些日前已经回溯调整，不再乘拆股比例。IMBBY是1:1的OTCQX ADR，JAPAY为两份ADR代表一股当地股票。DEO一份ADS代表四股，BTI、BUD、ABEV均为1:1。采用从同一美国交易线直接获取的美元价格和现金分配，不用当地股票乘汇率填补。最近60个交易日的估计成交额中位数，IMBBY为{coverage.at["IMBBY","median_60d_dollar_volume"]/1e6:.2f}百万美元，JAPAY为{coverage.at["JAPAY","median_60d_dollar_volume"]/1e6:.2f}百万美元；两条OTC线缺少Nasdaq交叉验证，且日成交额不说明盘口深度、报价差和个人可交易性。BF.B在API映射为BF.B，本地文件用BF-B，Nasdaq替代接口未成功。来源见[证券身份](../config/security_identity.csv)。

**FLUT。** 2024-01-29正式从NYSE交易，普通股没有ADR转换。伦敦代码FLTR，2026-08-03伦敦退市。两个渠道返回的FLUT价格均含上市前历史，疑为前身交易线，已经截除。未拼接跨市场数据。[纽约上市文件](https://www.flutter.com/media/bsoaxsxe/shareholder-letter.pdf) · [伦敦退市说明](https://flutter.com/investors/shareholder-information/london-stock-exchange-listing/)

**数据获取。** Yahoo/yfinance所用Chart源返回429，Stooq CSV请求未取得有效CSV，Stock Analysis提供OHLCV、调整收盘、股息，Nasdaq公开历史接口交叉核价，SEC EDGAR及公司财报用于财务，FRED用于无风险利率。估值换汇采用12月9日Frankfurter/ECB数据。主价格、股息、SEC、公司披露及下载日志已保存。现金流行项目以统一的财报标签加人工核对映射为准。市场端收盘数据源一致不证明它们上游独立。

[运行输入与SHA256](../data/metadata/run_manifest.json) · [下载日志](../logs/download.log)
"""
    (output/"data_quality_report.md").write_text(audit)
