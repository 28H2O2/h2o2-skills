# 盲测消融夹具

比较三组说明文字是否值得占上下文。预先登记的剪枝规则在 `prune.py`：除非较大文本集的中位数至少高出较小文本集 2 分，否则丢掉较大的那一组。看到分数之后不要改这个间距。

## 任务

1. `trajectory-scene-report`：轨迹 JSON 加可选 HTML。分数来自 `invariants.py` 和 `lint_html.py`。
2. `research-reading-page`：一页研究 HTML。分数来自 `lint_page.py`。

条件 A 是当前完整说明，B 是只留领域判断的说明，C 是只有根上的最短说明、不加载额外技能。每个条件需要 3 次干净、互不污染的重复。评分只看盲化后的 diff 和产物。`blind.py` 会去掉分支名、SHA 和笔记文件。

## 现在能跑的部分

```bash
python3 eval/ablation/run_probes.py
python3 -m unittest discover -s eval/ablation -v
```

探针证明评分器能把合格产物和坏产物分开。这不是三组说明文字的消融结果。

本环境没有可用的 LLM CLI 或 API 凭证，所以没有跑 3×3 重复，也没有填写任何模型分数。以后如果有执行器，把命令放进 `H2O2_AGENT_CMD`；当前脚本发现这个变量也只报告「未开始」，不会假装已经跑完。
