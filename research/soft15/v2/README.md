# SOFT 15 V2.0

在原项目根目录运行，直接复现所有结果：

```sh
.venv/bin/python v2/run.py && .venv/bin/python v2/check.py && .venv/bin/python v2/report.py
```

V1的缓存和结果是只读输入。V2托管行资料、FX、官网原始响应和下载元数据位于 `v2/raw/`。BTI来自Citi股息历史PDF，IMBBY来自JPMorgan最终派息索引（包含当时仍是初步金额的项目）。BNY网页允许通过公开网页索引读取日期和净额，本机请求被拒，相关核查值和原始URL保留在 `audit.py`。KO及PM等未审完事项见报告。原始行情不需重新联网下载。

如从 GitHub 分支检出，先从原始研究工作区恢复 `data/raw/` 和 `v2/raw/`。

入口报告位于 `reports/SOFT15_V2_Report_zh.md`，带完整产物索引。CSV百分比指标以小数保存。F类15组里包含与E1/E2等价的两组，历史前二单独剔除复用相同净值，共同剔除的全池比例归一另算。72组指24个实验标签乘3种费用，不代表72种独立选股组合。
