# Changelog

## 可执行契约 — 2026-12-11

- 与 `h2o2-agent-trajectory-html` 共用同一数据契约：`scripts/invariants.py` 把不合格的 kind/evidence 当作错误。
- 删除只重复证据表和字号表的 `references/`。新报告的写法见轨迹技能，不在本兼容入口。

## v1.4 — 2026-10-10

- Removed decorative/fictitious Scene branches and introduced explicit `resource → relation → resource` cards backed by `environment.links[]`, retaining all known edges and highlighting current event.
- Reduced Inspector height on desktop to make Scene Map visible earlier; hid inactive language controls on Tool events.
- Preserved the selected model across Case changes where records exist; where unavailable, displays a change notice.
- Tightened File lane marks to observed reads/writes/creates/deletes/modifications with suitable evidence.
- Added `scripts/quality_check.py`: schema reference checks, weak Thinking-summary warnings, translation anomalies, and file evidence warnings.
- Reworked translation preparation to protect shell commands, inline code, paths and technical terms, with bounded batches, local caching and per-segment retry.
- Added optional v1.3 HTML embedded-data importer for migration and semantic regression. It does not invent Thinking summaries.
- Maintained single-file offline HTML; design reference uses fictional sample data, not actual study results.

### Known limitations

- Automated source text translation still requires human review for nuanced technical meanings. This repository has additionally tested the Apple runtime, protected technical identifiers and cached batches on macOS 27.0.1 / Swift 6.4.
- The repository retains the validated Swift 6 CLI and macOS browser-test fixes, and adds regression coverage for missing source IDs and failed read/delete evidence.
- The importer only supports the old AgentCanary `script#report-data` export shape. Other trace formats require a separate normalizer.
- Inferred shell-command file effects are deliberately conservative; partial shell commands, aliases and state changes not observable through results require additional file snapshots.
- The Scene Map uses compact relation cards rather than a free-form directed graph to stay lightweight.
