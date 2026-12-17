# 第三章实验

本目录中的 `benchmark.py` 根据第三章对话中可见的实验源码重建，并增加了可移植输出路径及低内存默认模式。`results.json` 是原章已报告数值的整理件，**不是原始日志**；新的运行结果将保存在 `rerun-results.json`。两者不应混用。

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python benchmark.py
```

默认 32,000 词表的输出头，适合较低内存设备。原章是 150,000 词表（约 2.46 GB FP32 权重），只有在可用内存充足时才运行 `python benchmark.py --full-head`。延迟因硬件和环境而异。合成数据实验不是实际 JEV、GEV 或真实中文业务数据测试。
