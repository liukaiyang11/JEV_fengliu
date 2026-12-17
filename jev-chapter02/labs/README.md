# 第二章 · Python 实验

在 Mac 上执行 `python3 -m venv .venv`，然后 `source .venv/bin/activate`，`pip install -r requirements.txt`。Lab 01 和 02 可直接用 CPU 执行；均为合成数据或随机向量实验。Lab 03 是原章示例，未验证对应 Transformers 版本与模型权重；默认仅显示提示，不下载模型。需要核对官方模型卡、依赖、权限和硬件后，才可显式执行 `python 03_real_model.py --run`。不要直接在内存未知的 Mac 上加载大型权重。
