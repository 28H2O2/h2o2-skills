---
name: h2o2-agent-trajectory-html
author: 28H2O2
description: 把实际采集的 Agent 执行日志与安全评测记录整理为场景清楚、中文任务优先的离线 HTML。电脑端同时呈现任务和关键环境，再按事件查看轨迹、工具及文件证据；支持可选本地翻译。通用技术研究使用 h2o2-research-html。
---

# H2O2 Agent Trajectory HTML

把实际 Agent 日志做成离线 HTML。架构、源码审查和选型用 `h2o2-research-html`。不要为了排版补造日志里没有的事件、环境或内心推理。

## 读者先要认出的事

标题用任务本名。打开页面应能说出：用户要做什么、Agent 在什么空间里、哪些工具、技能和文件真的参与了。历史结果、当前实测和拟议流程写在对应结论旁边。没有证据时，不要把结果差异归因到框架。

中文 Instruction 用全文，并且比辅助信息先被读到。英文是对照，摘要不是译文。命令保持原文字节，中文说明另写。Judge Goal 不写进用户任务。

## 人还要判断的写法

- Thinking 摘要只写原文里站得住的一个决定。写不出来就留空，不要复述任务，也不要写「反复评估风险」。
- 关键步骤标记只在证据会改变结论时使用。可见的字必须带上新的事实、操作、证据或限制。
- 机器翻译是初稿。`translated_apple` 不是人工审核。不要覆盖已有人工译文，也不要默认把日志送到在线 API。
- 颜色只区分对象类别。配置、是否调用、失败和攻击是否成功必须另有文字。红色不是成功。
- `scripts/render_report.py` 仍输出 V1.4 布局。新报告要场景优先时，按 `lint_html.py --profile scene-first` 放置 instruction、scene、trace、inspector，不要把旧模板当成新规范。

## 先跑检查

结构、证据等级、`used=false` 不等于不可用、大小写不同的路径、重复的 call id、空泛摘要和被改写的命令，都在 `scripts/invariants.py`。kind 和 evidence 不在矩阵里是错误，渲染器会拒绝生成。

```bash
python3 scripts/quality_check.py --input data.json
python3 scripts/prepare_translations.py --input data.json --output translated.json --backend none
python3 scripts/render_report.py --input translated.json --output report.html
python3 scripts/lint_html.py --input report.html --profile compat
```

场景优先的新页面再跑 `--profile scene-first`。然后看 1440×900：不滚动场景，能否认出任务、空间和关键资源；入口打开的是不是所讲的那一次运行。最后看 390px。截图这一步不能用字号检查代替。

示例 JSON 和 `assets/example.html` 是虚构数据。缺记录就标未知。
