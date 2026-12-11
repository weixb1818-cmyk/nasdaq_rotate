# SOFT 15 研究分支

这是 `research/soft15` 分支下的独立研究目录。研究基准为北京时间2026年12月10日，行情截止最近已完成的美股收盘2026年12月9日。数据和报告保存在当前机器。

## 复现

运行已经安装依赖的虚拟环境：

```sh
cd research/soft15
.venv/bin/python run.py
```

从原始缓存重新清洗、评分、回测、压力测试和生成报告，不需要网络。输入文件指纹见 `data/metadata/run_manifest.json`。保持这批原始快照可以复现研究基准日的结果。本目录随附处理后的数据和结果。完整重跑还需从原始研究工作区复制 `data/raw/` 和 `v2/raw/`。数据商提供的5年历史接口是滚动窗口，当前财务和市值接口也会变动，因此新下载的响应可能无法复刻同一历史快照。

需要在新的环境安装依赖时：

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

补取当前缺失的下载项并运行：

```sh
.venv/bin/python run.py --download
```

下载器复用现有文件，日志记录HTTP失败。SEC可通过 `SOFT15_SEC_USER_AGENT` 设置包含可联系地址的请求标识。原始缓存用于审计并通过Git忽略保留于本机；迁移复现时请同步 `data/raw`。源端阻断需要改用公开发行人或交易所文件。现有报告注明了未能本地保存全部辅助核验资料的来源。

复核：

```sh
.venv/bin/python -m unittest discover -s tests -v
.venv/bin/python -m src.validate_data
```

## 文件

- [中文研究报告](reports/SOFT15_Research_Report.md)、[质量审计](reports/data_quality_report.md)
- [26只评分](reports/holdings_scorecard.csv)、[分项财务来源](reports/fundamental_sources.csv)、[数据覆盖](reports/data_coverage.csv)
- [绩效](reports/portfolio_metrics.csv)、[年度](reports/annual_returns.csv)、[滚动](reports/rolling_returns.csv)、[回撤](reports/drawdowns.csv)
- [板块](reports/sector_attribution.csv)、[个股](reports/stock_attribution.csv)、[股息](reports/dividend_decomposition.csv)、[压力](reports/stress_tests.csv)
- [净值图](reports/equity_curve.png)、[回撤图](reports/drawdown.png)、[滚动图](reports/rolling_returns.png)

CSV的收益、波动、回撤、贡献以小数存储，0.05代表5%。净值起始资金为1美元，首日已扣建仓成本。USD行情包括美国交易线的ADS或ADR，不进行跨交易所历史拼接。当前成分回测带有事后选股及幸存者偏差。
