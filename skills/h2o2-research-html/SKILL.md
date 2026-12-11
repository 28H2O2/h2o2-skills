---
name: h2o2-research-html
author: 28H2O2
description: 把技术架构、源码审查、框架比较、方案选型与机制研究整理为简洁的离线 HTML 阅读页。先突出研究对象、主结论和必要证据，再按需展开细节。真实 Agent 执行日志的逐事件浏览使用 h2o2-agent-trajectory-html。
---

# H2O2 Research HTML

先做页面，再按真实阅读决定结构。这里不使用 Scenario / Case / Run / Events，也不要求 Thinking、Scene、时间线或 Inspector。真实执行日志用 `h2o2-agent-trajectory-html`。

例子：`assets/openclaw-brief.html`（一张拟议 MCP 图，其余折叠）、`assets/source-review.html`（没有图）。例子不是用户项目的事实，也不要照搬它的章节数量。

## 判断

1. 先写读者要回答的一个问题，以及一句有证据的结论。证据不够就写成待验证，并保留状态。
2. 视觉权重放在研究对象、结论，和至多一条主视觉上。标题用对象名。没有新事实的导语删掉。
3. 只在图比文字更清楚时画图。归属用容器，有方向的关系才用箭头，对比用并排。解释不了或没有来源的线不要画。拟议流程写明「计划／拟议」，不能画成已经执行的 Trace。不要为了对称发明关系，也不要把别的实验的结果算成当前对象的成功率。
4. 次要对比、全文、历史案例和来源放进 `details`。会改变结论的限制留在外面。
5. 交付前看 1440×900 截图：第一眼是否落在对象和结论上。再看 390px。窄屏可以加长，不要缩成读不清的缩略图。

离线、正文至少 16px、至多一张 `figure`、SVG 有标题，由 `python3 scripts/lint_page.py --input page.html` 检查。配色可以改。不知道版本就写不知道。敏感原文按任务脱敏。
