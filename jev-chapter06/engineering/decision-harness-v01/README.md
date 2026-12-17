# Decision Harness V0.1（第六章重建版）
根据对话中的原始代码重新创建，并在本次环境复跑测试。原压缩包未能读取，不声称字节级一致。

Python 3.10+，无第三方依赖。

```sh
python3 gateway.py
```
打开 http://127.0.0.1:8088 。仅限本地教学，不暴露外网，不输入敏感数据。无生产级鉴权、限流或 TLS。

```sh
python3 -m unittest discover -s tests -v
python3 benchmark.py
```
当前唯一 provider 为 mock，关键词规则和固定概率不是真实模型推理；所有实际结果均要求 review，execution_authorized=false。Score 只返回有序候选分布，Locate 不支持。策略函数独立测试，未接入自动执行。DSH TypeScript 文件为未编译草案；Skill 未在 DSH 验证。真实模型和插件按教材 6.3、6.8、6.9 的步骤独立验收。

运行日志 traces.jsonl 在首次调用时生成，不保存正文，仅记录 ID、模拟模式、问题数、延迟和策略。未实现日志轮转或反馈数据库。
