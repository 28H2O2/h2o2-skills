---
name: h2o2-research-design-html
author: 28H2O2
description: 原 H2O2 V1.4 Agent HTML 报告的兼容入口；继续支持已有执行日志、工具与文件证据、Inspector、Scene Map 和本地翻译。新 Agent 报告优先使用 h2o2-agent-trajectory-html；通用技术研究使用 h2o2-research-html。
---

# H2O2 Research Design HTML

本目录保留 V1.4 的模板、脚本和示例，已有安装路径可以继续跑。新的轨迹报告用 `h2o2-agent-trajectory-html`，架构和源码阅读用 `h2o2-research-html`。不要从这里学习新的场景优先布局。

数据契约和离线检查与轨迹技能相同：`scripts/quality_check.py`、`scripts/invariants.py`、`scripts/lint_html.py`。kind 或 evidence 不在矩阵里时，渲染会失败。

不要补造不存在的事件或推理。Thinking 摘要只写一个站得住的决定，否则留空。翻译不是审核，也不要默认把日志送到在线 API。标题用任务本名。
