"""Render the Chinese V2 report from audited experiment outputs."""
from pathlib import Path
import json
import pandas as pd

OUT=Path(__file__).resolve().parent/"reports"


def pct(x):return f"{x:.2%}"
def number(x):return f"{x:.2f}"
def pp(x):return f"{100*x:+.2f}个百分点"


def table(columns,rows):
    return "\n".join(["| "+" | ".join(columns)+" |","| "+" | ".join(["---"]*len(columns))+" |",
                      *["| "+" | ".join(map(str,r))+" |" for r in rows]])


def main():
    m=pd.read_csv(OUT/"experiment_summary.csv").set_index("model")
    v=json.loads((OUT/"run_metadata.json").read_text())
    a=pd.read_csv(OUT/"dividend_audit.csv")
    d=pd.read_csv(OUT/"dividend_contribution.csv").set_index("model")
    s=pd.read_csv(OUT/"stock_attribution.csv").query("model=='A_SOFT15'").sort_values("contribution",ascending=False)
    sec=pd.read_csv(OUT/"sector_attribution.csv")
    r=pd.read_csv(OUT/"high_rate_regime.csv")
    ci=pd.read_csv(OUT/"paired_block_bootstrap.csv")
    dd=pd.read_csv(OUT/"drawdown_analysis.csv")
    rr=pd.read_csv(OUT/"rolling_returns.csv")
    confirmed=a["Validation-Status"].str.match(r"depositary_(final|net_rounded)|issuer_(ex_pay_amount_match|schedule_and_prior_rate_match)")
    portfolio=~a.Ticker.isin(["SPY","SCHD","XLP"])
    adr=a.Ticker.isin(["BTI","IMBBY","BUD","ABEV"])
    sections={"A_SOFT15":"A 原权重","B_SOFT12":"B SOFT 12","C_LowerNicotine":"C 尼古丁减半",
              "D_Equal":"D 15只等权","E1_ExPM":"E1 去PM","E2_ExIMBBY":"E2 去IMBBY",
              "E3a_WithinNicotine":"E3a 同去，尼古丁板块内重分","E3b_OtherSectors":"E3b 同去，释放权重给其他板块",
              "WinnerPair":"共同剔除历史前两只，按所有剩余持仓比例重分",
              "SPY":"SPY","XLP":"XLP","SCHD":"SCHD"}
    chosen=m.loc["A_SOFT15"]
    aa=m.loc["B_SOFT12"]
    c=m.loc["C_LowerNicotine"]
    mr=table(["组合","CAGR","累计","最大回撤","年化波动","Sharpe","Sortino","对SPY相关","Beta","股息增量"],
             [[label,*[pct(m.at[key,i]) for i in ["cagr","total_return","max_drawdown","annual_volatility"]],
               *[number(m.at[key,i]) for i in ["sharpe","sortino","correlation_spy","beta_spy"]],
               pp(m.at[key,"dividend_contribution"])] for key,label in sections.items()])
    ir=table(["板块","A 原权重","B SOFT 12","C 尼古丁减半"],[
        [label,*[pp(sec.loc[(sec.model==k)&(sec.sector==group),"contribution"].sum())
                 for k in list(sections)[:3]]]
        for group,label in [("Caffeine","咖啡因"),("Nicotine","尼古丁"),("Alcohol","酒精"),
                            ("Gaming","博彩"),("Trading costs","交易成本")]])
    checks=table(["审计范围","逐事件审阅","核实最终现金金额及支付日"],
                 [["15只持仓",int(portfolio.sum()),f"{int((portfolio&confirmed).sum())}/{int(portfolio.sum())}"],
                  ["4只ADR",int(adr.sum()),f"{int((adr&confirmed).sum())}/{int(adr.sum())}"],
                  ["持仓及基准",len(a),f"{int(confirmed.sum())}/{len(a)}"]])
    ranges=table(["组合","3年滚动窗口数","3年年化最低","3年年化中位数","3年年化最高","5年完整窗口数"],[
        [sections[k],len(q),pct(q.min()),pct(q.median()),pct(q.max()),len(rr.query("model==@k and cost_bps==@cost and years==5 and status=='ok'"))]
        for k in ["A_SOFT15","B_SOFT12","C_LowerNicotine","D_Equal","SPY","XLP","SCHD"]
        for cost in [0 if k in ["SPY","XLP","SCHD"] else 10]
        for q in [rr.query("model==@k and cost_bps==@cost and years==3 and status=='ok'").annualized_return]])
    d0=dd.query("model=='A_SOFT15' and cost_bps==10").iloc[0]
    c1=ci.query("model=='B_SOFT12' and reference=='A_SOFT15'").iloc[0]
    c2=ci.query("model=='A_SOFT15' and reference=='D_Equal'").iloc[0]
    c3=ci.query("model=='B_SOFT12' and reference=='SPY'").iloc[0]
    pm_pair=s.loc[s.ticker.isin(["PM","IMBBY"]),"contribution"].sum()
    sr=pd.read_csv(OUT/"stock_dividend_reconciliation.csv").set_index("ticker")
    findings=f"""# SOFT 15 V2.0 稳健性研究与股息审计

**SOFT 12 在这五年提高了收益并降低了回撤，值得作为下一轮研究主模型。** 但它把尼古丁权重推到35.29%，对SPY的年化领先仅{pp(aa.cagr-m.at["SPY","cagr"])}，不足以据此替换宽基。降低尼古丁至15%的版本在样本内没有改善风险调整收益。

## 1. V1 复现与样本

从 `data/metadata/selection.csv` 读取真实15只目标权重，和V1评分表交叉核对。A组用V1已保存的OHLCV、含股息复权收盘、股息、拆股与FRED利率，逐日重现1,255条V1净值。CAGR **{v["v1_cagr"]:.12%}**，复现累计总回报{pct(chosen.total_return)}和最大回撤{pct(chosen.max_drawdown)}。其余实验只在该检查通过后运行。

样本固定在 **2021-12-09 至 2026-12-09**。15只持仓加3只基准共{v["market_rows"]:,}条有效日线，18个标的全部覆盖同样的1,255个交易日，价格和调整收盘覆盖率均为100%。历史行情和公司行动分别保留在V1原始缓存和V2新增资料。未填补缺失价格。

再平衡为美国每年首个交易日收盘，上一交易日收盘后可预知的目标权重。首日初始建仓也收费，费用按实际买卖金额各收单边bps。持仓调整价已包含股息。总回报主实验保持V1口径，另用现金流水独立重建。基准均在相同日收盘起算，按基金行情总回报、无新增交易佣金。全部24个权重版本（含A对照和历史赢家组合敏感性），共72个成本组合回测，另有3个基准。

## 2. 股息审计

{checks}

“逐事件审阅”是对数据商现金股息与显著复权因子变动逐条登记。无数据商事件时，以相对前收盘推算股息达到 **0.5 bps** 作为额外审阅门槛。“核实现金金额及支付日”要求有托管行最终账簿或发行人独立资料。它不代表所有美国除息日均有发行人独立确认：部分用数据商除息日对应托管行登记日，少量用结算惯例或第二行情源。BUD部分只验证净额，没有可靠的逐笔当地币和汇率。KO年度金额核对单列，未计入逐笔确认率。托管行预估、ABEV部分组件以及供应商单源均明确记为未完成核实。

- **IMBBY。** JPMorgan确认 ADR 比例1:1。2022-02-17 的数据商现金列表漏记，托管行最终净额 **0.6274306美元**，对应复权约0.6273美元。最近一笔仍是初步金额。逐笔可复核英镑、换汇、税前、费用和净额。[JPMorgan公告索引](https://www.adr.com/drprofile/45262P102)
- **BTI。** Citi托管记录核实USD净额。2021-12-22 经第二行情源识别为美国除息日，登记日2021-12-24，2022-02-14支付，净额 **0.724886美元**。V1现金列表缺这笔，复权已包含。英国本地除息日为12月23日。[Citi最终派息公告](https://depositaryreceipts.citi.com/adr/guides/viewDocument.aspx?annid=2&divid=035&secid=BATO&type=P)
- **BUD。** 数据商现金通常偏税前，BNY表为净额，隐含复权金额并不始终等于其中一个口径。例：2026-05-08的数据商现金 **1.17486美元**、BNY最终净额 **0.8811美元**，复权反推约 **0.7049美元**。使用单一比例或按现货汇率重算会遮蔽差异。[BNY历史派息](https://www.adrbny.com/directory/dr-details/_jcr_content/root/drDetailsComponent.dividends.dividends.03524A108.html)
- **ABEV。** 2023年一笔 IOC 确认本币、汇率、税率、支付日和净额。2025-12-22 登记日存在多笔派息安排，单一BNY最终公告中的 **0.083252美元** 不能当成该登记日全部现金，保留供应商值并标记部分验证。[BNY最终派息公告](https://www.adrbny.com/bin/adr/export/exportDSF?cactnId=170000070675&exportFormat=pdf&statusCode=F)
- **PM和KO。** PM是美国普通股，不是ADR。PM 2026年的三笔日期及金额有发行人资料支撑。KO发行人年度总额能对照，但逐笔日期和金额未全部独立核实。[PM公司派息资料](https://www.pmi.com/investor-relations/pm-stock-and-bond-information) · [KO分红年度数据](https://investors.coca-colacompany.com/stock-info/year-end)
- **SCHD。** 发行人确认末日2026-12-09除息 **0.2798美元**，V1末日复权项未体现。用V1末日报价单独补入这笔现金与V1累计相比约高1.27个百分点。独立现金重建还包含较早分红的差异，不能把两者混作一个修正。[Schwab分配记录](https://www.schwabassetmanagement.com/products/schd)

独立重建以收盘价及现金股息计算 `(P_t + D_t) / P_(t-1) - 1`，在除息日收盘再投资。供应商Close已统一到拆股后股数，程序恢复交易当时每股单位，再把前收盘换到新股单位以验证等价。样本内3次拆股均有事件记录。没有在Adjusted Close上再次加股息。将托管行最后净额或核实现金替换到现金流水，其他缺口继续标明，形成混合口径敏感性。净派息不等于某个账户的最终税后到账，除息日再投资也不等于支付日现金回流。

A的供应商总回报 **{pct(d.at["A_SOFT15","vendor_total_return"])}**，仅用供应商现金重建 **{pct(d.at["A_SOFT15","cash_rebuild_total_return"])}**，用已核实现金事件替换后 **{pct(d.at["A_SOFT15","verified_overlay_total_return"])}**。A与B的替换版CAGR分别为 **{pct(d.at["A_SOFT15","verified_overlay_cagr"])}** 和 **{pct(d.at["B_SOFT12","verified_overlay_cagr"])}**，本次修正没有改变两者排序，但不能凭组合差异小就视逐股验证通过。BTI、IMBBY、BUD的仅供应商现金重建累计差异分别为 **{pp(sr.at["BTI","cash_only_difference"])}、{pp(sr.at["IMBBY","cash_only_difference"])}、{pp(sr.at["BUD","cash_only_difference"])}**。Nasdaq收盘交叉核价仅适用于价格，不用于为净派息背书。

## 3. 同期实验

组合成本单边10 bps，股息增量为总回报与同规则价格回报的累计差值。

{mr}

**SOFT 12 与博彩。** SOFT 12年化高{pp(aa.cagr-chosen.cagr)}，最大回撤浅{pp(aa.max_drawdown-chosen.max_drawdown)}，夏普从{chosen.sharpe:.2f}升到{aa.sharpe:.2f}。博彩板块在A贡献为{pp(sec.loc[(sec.model=="A_SOFT15")&(sec.sector=="Gaming"),"contribution"].iat[0])}。移除博彩同时提高烟草权重，收益差异不能全归因于删除博彩。对日收益做60交易日联合区块重采样，B相对A的年化相对回报95%区间为 **{pct(c1.lower_95)}至{pct(c1.upper_95)}**。相对SPY的区间为 **{pct(c3.lower_95)}至{pct(c3.upper_95)}**。区间都跨零，重采样没有消除事后选股偏差。

**降低尼古丁。** 尼古丁从30%降到15%，年化到了{pct(c.cagr)}并低于XLP，最大回撤扩大到{pct(c.max_drawdown)}，股息增量减少{pp(c.dividend_contribution-chosen.dividend_contribution)}，与SPY相关性升至{c.correlation_spy:.2f}。正贡献按板块算的集中度确实下降（约0.57至0.50，平方份额和），历史投资结果没有随之改善。降权适用于主动压低监管暴露的风险预算，样本没有支持把它作为提高历史表现的默认设置。

**主观权重与等权。** A比等权年化高{pp(chosen.cagr-m.at["D_Equal","cagr"])}，回撤更浅。相对等权的区块重采样95%区间为{pct(c2.lower_95)}至{pct(c2.upper_95)}，五年里有提升，尚不能确认主观权重长期有效。

**PM、IMBBY和板块依赖。** 两只合计贡献 **{pp(pm_pair)}**，约占A累计净收益的{pct(pm_pair/chosen.total_return)}。同时剔除后，若保留30%尼古丁权重并由MO和BTI承接，CAGR为 **{pct(m.at["E3a_WithinNicotine","cagr"])}**。若将15个百分点按三个非尼古丁板块原权重比例分配，CAGR降到 **{pct(m.at["E3b_OtherSectors","cagr"])}**。按全组合剩余持仓等比例归一的历史赢家联合剔除为 **{pct(m.at["WinnerPair","cagr"])}**。三个剔除结果的主要区别是资金流向。原组合依赖烟草板块，依赖并不限于PM和IMBBY。E3a把尼古丁押在两只股票上，不能把回报保住理解成更分散。

### 收益归因与单股剔除

{ir}

A中正贡献包括 {"、".join(s.loc[s.contribution>0,"ticker"])}。负贡献包括 {"、".join(s.loc[s.contribution<0,"ticker"])}。较明显的拖累是BF.B和STZ。逐只剔除中，去掉BF.B后年化最高，去掉PM后年化最低。剔除LVS后组合年化也会提高，尽管LVS的美元归因为正，区别来自被释放资金的机会成本。贡献和留一法只刻画这五年，不将删掉历史拖累股的结果当成可交易的历史选股成绩。

### 风险、滚动与利率

{ranges}

A的最大回撤从 **{d0.peak_date}** 开始，到 **{d0.trough_date}** 达到低点，**{d0.recovery_date}** 恢复。谷底至恢复为 **{int(d0.recovery_calendar_days)}** 个自然日。波动按252个交易日年化。Beta为对SPY的日收益协方差除以SPY方差。Sharpe、Sortino和下行偏差使用FRED三个月美债收益率的上一已知值，按实际间隔折成日收益。Calmar用CAGR除以最大回撤绝对值。五年滚动只有一个观察，十年无足够数据。

A对SPY日收益相关 **{chosen.correlation_spy:.2f}**、Beta **{chosen.beta_spy:.2f}**，且历史最大回撤少 **{pp(chosen.max_drawdown-m.at["SPY","max_drawdown"])}**。它提供了有别于宽基的地域与行业暴露、股息及较低历史市场敏感度。持仓同样暴露于大盘和股票风险，烟草、监管和少数公司集中限制了分散化价值。它是消费主题与烟草股息混合组合，从收益归因看烟草占主导。

以此前已知三个月美债收益率 **4%** 分组，高利率有816个日收益观察。把这些日子的收益相乘，A约 **{pct(r.query("model=='A_SOFT15' and regime=='prior_3m_yield_ge_4pct'").compounded_selected_days.iat[0])}**，B约 **{pct(r.query("model=='B_SOFT12' and regime=='prior_3m_yield_ge_4pct'").compounded_selected_days.iat[0])}**，SPY约 **{pct(r.query("model=='SPY' and regime=='prior_3m_yield_ge_4pct'").compounded_selected_days.iat[0])}**。这些是不连续日期的条件观察，并非择时策略。高利率样本没有显示相对SPY的优势，无法外推未来十年。高现金流和定价权可以缓冲部分冲击，高杠杆、租赁与再融资负担则可能放大冲击。

## 4. 权重与版本建议

- **A 原始结构继续保留为对照组。** 原权重更适合作为基线，当前样本不支持把四板块结构确定为正式配置。
- **B 采用SOFT 12作为下一轮研究主模型。** 这五年的CAGR、回撤和夏普同时改善。在追加样本或实盘比较前，不能把小幅领先SPY视作有效超额。博彩暂从主模型剔除，继续在对照中观察。
- **C 目前不把尼古丁从30%直接降至15%作为默认决定。** 数据显示降低风险暴露的同时牺牲了现金回报，历史回撤也没有改善。SOFT 12的35.29%烟草暴露需要在使用时明确接受。若首要目标是控制行业风险，15%版本有清楚的用途，但本实验没有找到长期最优权重。

所有结果为今日固定候选的同区间历史回溯，没有当年的候选全集、退出公司、提交时点财务库或预先公示的选股规则，无法验证可实施的无幸存者偏差选股策略。当前样本参与了提出V2研究问题，调整建议需要未经观察的新样本检验。股息第一方覆盖率是可追溯证据的比例，尚待补足的包括细项现金、换汇和除息日。

## 5. 结果文件

"""
    items=sorted(p for p in OUT.iterdir() if p.suffix in {".csv",".png",".json"})
    (OUT/"artifact_paths.txt").write_text("\n".join(str(p) for p in [OUT/"SOFT15_V2_Report_zh.md", *items])+"\n")
    (OUT/"SOFT15_V2_Report_zh.md").write_text(findings+ "\n".join(f"- [{p.name}]({p.name})" for p in items)+"\n")


if __name__=="__main__":
    main()
