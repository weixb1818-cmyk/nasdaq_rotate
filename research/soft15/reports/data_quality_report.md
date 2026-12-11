# 行情、分红及来源审计

从Stock Analysis保存的29条美国上市或OTC交易线共 **35,860行有效日线**。所有系列最后交易日2026-12-09。以XNYS交易日历计，覆盖区间内缺失 0 天，零成交量 0 条。没有填充行情。首末日和逐股成交额详见 [覆盖表](data_coverage.csv)。

| 项目 | 结果 |
|---|---:|
| Nasdaq重叠收盘数 | 32,095 |
| 相差不超过20bps | 32,095 |
| 股息列表中落在覆盖期内的事件 | 373 |
| 价格与总回报日变动差异至少2bps的日期 | 365 |
| 上述日期在股息表找到同日记录 | 357 |
| 有官方出处的覆盖期拆股记录 | 4 |
| 因早于正式纽约上市而丢弃的FLUT行情 | 534 |

**分级。** A表示日期和价格检查通过且主要复权调整与股息日对齐。B为二源不足、调整日未对齐或日期缺口，名单 BTI, IMBBY, TPB, JAPAY, BF-B。A也不保证分红金额逐笔审核。复权序列与股息表用于不同目的，MGM有5笔很小的历史现金分红，2bps事件阈值可能漏掉小额股息。个别初期或ADR分红在历史表中缺失，调整差额保留在[异常表](data_anomalies.csv)。异常的大涨跌保留；不能单凭涨跌幅删除真实行情。

**拆股和ADR。** 四笔已独立核实的股份拆分是SCHD、MNST、CELH、CHDN，详见[公司行动](corporate_actions.csv)。供应商的Close在这些日前已经回溯调整，不再乘拆股比例。IMBBY是1:1的OTCQX ADR，JAPAY为两份ADR代表一股当地股票。DEO一份ADS代表四股，BTI、BUD、ABEV均为1:1。采用从同一美国交易线直接获取的美元价格和现金分配，不用当地股票乘汇率填补。最近60个交易日的估计成交额中位数，IMBBY为8.63百万美元，JAPAY为2.18百万美元；两条OTC线缺少Nasdaq交叉验证，且日成交额不说明盘口深度、报价差和个人可交易性。BF.B在API映射为BF.B，本地文件用BF-B，Nasdaq替代接口未成功。来源见[证券身份](../config/security_identity.csv)。

**FLUT。** 2024-01-29正式从NYSE交易，普通股没有ADR转换。伦敦代码FLTR，2026-08-03伦敦退市。两个渠道返回的FLUT价格均含上市前历史，疑为前身交易线，已经截除。未拼接跨市场数据。[纽约上市文件](https://www.flutter.com/media/bsoaxsxe/shareholder-letter.pdf) · [伦敦退市说明](https://flutter.com/investors/shareholder-information/london-stock-exchange-listing/)

**数据获取。** Yahoo/yfinance所用Chart源返回429，Stooq CSV请求未取得有效CSV，Stock Analysis提供OHLCV、调整收盘、股息，Nasdaq公开历史接口交叉核价，SEC EDGAR及公司财报用于财务，FRED用于无风险利率。估值换汇采用12月9日Frankfurter/ECB数据。主价格、股息、SEC、公司披露及下载日志已保存。现金流行项目以统一的财报标签加人工核对映射为准。市场端收盘数据源一致不证明它们上游独立。

[运行输入与SHA256](../data/metadata/run_manifest.json) · [下载日志](../logs/download.log)
