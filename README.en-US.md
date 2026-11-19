# h2o2-skills

[简体中文](README.md) | **English**

My personal collection of Claude Code skills, by 28H2O2. Mostly skills saved along the way as real needs came up.

## Installation

Pick any method below; options A and B do not require cloning the repository:

**A. Official Claude Code plugin marketplace (recommended)**

Run inside Claude Code:

```
/plugin marketplace add 28H2O2/h2o2-skills
/plugin install h2o2-skills@h2o2-skills
```

Update anytime later through the `/plugin` command panel.

**B. npx skills (community CLI)**

```bash
npx skills@latest add 28H2O2/h2o2-skills
```

Interactively select which skills and target agents to install.

**C. Local clone (for development or contributors)**

```bash
git clone https://github.com/28H2O2/h2o2-skills.git && cd h2o2-skills
bash install.sh          # symlink each skill into ~/.claude/skills/
bash install.sh --force  # overwrite existing versions
```

After installing with any method, restart the corresponding agent (such as Claude Code or Codex) to load the skills.

## Skills

Listed newest first.

| Skill | Added | Purpose |
|-------|-------|---------|
| [h2o2-research-html](./skills/h2o2-research-html/) | 2026-10-10 | Offline reading page for architecture analysis, code review, framework comparison, and mechanism walkthroughs; leads with conclusions, folds secondary evidence on demand, and requires no Agent Schema |
| [h2o2-agent-trajectory-html](./skills/h2o2-agent-trajectory-html/) | 2026-10-10 | Renders real agent execution logs with Instruction, Trajectory, Inspector, and Scene Map; preserves V1.4 JSON format, scripts, and optional local translation |
| [h2o2-research-design-html](./skills/h2o2-research-design-html/) | 2026-10-08 | Compatibility entry point for V1.4 Agent HTML; keeps legacy paths and interfaces intact while new reports should pick one of the two dedicated skills above |
| [h2o2-fdu-badminton-booker](./skills/h2o2-fdu-badminton-booker/) | 2026-08-06 | Checks Fudan University badminton court availability through a signed-in Chrome/Edge session; supports scheduled monitoring, user-authorized booking, and notifications in Codex Desktop (requires `web-access`) |
| [h2o2-mac-disk-scan](./skills/h2o2-mac-disk-scan/) | 2026-07-13 | Read-only macOS disk scanner for large files and directories; combines `mo` (Mole) dry-run output with `du`/`find`/`stat` into a three-tier cleanup report without deleting anything. macOS only |
| [h2o2-paper-impact](./skills/h2o2-paper-impact/) | 2026-06-29 | Takes a paper title, queries Semantic Scholar citation records, identifies notable industry or fellow citers, extracts citation contexts, and builds a quantitative impact report |
| [h2o2-paper-submission-audit](./skills/h2o2-paper-submission-audit/) | 2026-06-26 | Read-only pre-submission audit for English LaTeX papers targeting top security or AI venues; checks math, numbers, claim alignment, and submission hygiene |
| [h2o2-ai-process-auditor](./skills/h2o2-ai-process-auditor/) | 2026-05-15 | Audits leftover Node, Python, MCP, Playwright, and port-listening processes spawned by Claude Code, Codex, Cursor, and related AI coding tools; read-only by default with risk-tiered advice |
| [h2o2-youtube-transcript-extractor](./skills/h2o2-youtube-transcript-extractor/) | 2026-05-15 | Extracts YouTube captions and transcripts via `youtube-transcript-api`, with multi-language track selection and optional timestamps |
| [h2o2-repo-cleanup](./skills/h2o2-repo-cleanup/) | 2026-05-15 | Scans local code directories to locate reclaimable space (oversized `.git` dirs, redundant archives, model weights) and generates an executable cleanup script. macOS only |
| [h2o2-make-ppt](./skills/h2o2-make-ppt/) | 2026-05-15 | Builds a 3-slide `.pptx` deck plus speaker notes from an already-downloaded arXiv paper, with layout overflow checks |
| [h2o2-arxiv-paper](./skills/h2o2-arxiv-paper/) | 2026-05-15 | Searches and downloads arXiv paper TeX sources, then writes a structured Chinese summary covering experiments, baselines, and key numbers |
| [h2o2-bilibili-subtitle-extractor](./skills/h2o2-bilibili-subtitle-extractor/) | 2026-05-15 | Extracts AI subtitle tracks from Bilibili video pages via a signed-in browser, saving raw JSON and plain-text transcripts |

> `Added` records the date each skill first entered this repository. Entries dated `2026-05-15` came from the initial import batch, ordered by addition sequence on that day.

## Quick Start

### h2o2-research-html

In a project with technical notes, source files, or design comparisons, ask your agent:

> Turn these materials into a clean HTML research brief that shows the main conclusions up front and keeps supporting details expandable.

No Scenario / Case / Run / Events JSON is needed. Each page answers one core question first, draws one accurate diagram only when structural relationships warrant it, and keeps comparisons, source excerpts, historical cases, and references collapsible. Open the [OpenClaw brief example](./skills/h2o2-research-html/assets/openclaw-brief.html) or the [diagram-free code review example](./skills/h2o2-research-html/assets/source-review.html); both are single self-contained offline HTML files.

### h2o2-agent-trajectory-html

In a project with real agent execution logs, ask your agent:

> Render an HTML report from this batch of run logs so I can inspect the evidence event by event.

Carries over the full V1.4 agent viewer capabilities: original and translated Instruction views, Thinking blocks, paired Tool Call/Result cards, step trajectory, live Inspector, evidence-backed Scene view, and Case/Model/Run selectors. Installs standalone with unchanged JSON schema and CLI flags. Ships with a [synthetic data example](./skills/h2o2-agent-trajectory-html/assets/example.html), semantic checks, and optional local Apple Translation support.

Existing `h2o2-research-design-html` paths, scripts, and global symlinks remain functional. Use `h2o2-research-html` for general technical reading pages and `h2o2-agent-trajectory-html` for real execution logs; you do not need to uninstall the legacy skill. See the [split review notes and before/after screenshots](./docs/h2o2-html-split/REVIEW.md).

### h2o2-fdu-badminton-booker

Install its browser automation dependency first:

```bash
npx skills@latest add eze-is/web-access
```

Then prompt a skill-capable agent:

> Check whether Fudan badminton courts have open slots tomorrow from 18:00 to 20:00, without booking yet.

One-off availability checks work in any agent compatible with `web-access`; scheduled monitoring and automated booking require Codex Desktop automations. First-time setup also requires Node.js 22+, signing in to the Fudan booking portal in Chrome or Edge, and enabling remote debugging when prompted. Automated booking submits at most once and strictly within the date, time window, and phone number explicitly authorized by the user.

### h2o2-bilibili-subtitle-extractor

From any directory, ask Claude:

> Extract the subtitles from this Bilibili video: https://www.bilibili.com/video/BVxxxxxxxx/

The skill fetches the subtitle JSON through your signed-in Chrome session and converts it into readable plain text.

---

### h2o2-arxiv-paper + h2o2-make-ppt (two-stage workflow)

Both skills share the same **project root directory** and line up automatically when run from the same folder:

```
my-research/          <- open Claude Code here
├── archives/         <- created by h2o2-arxiv-paper for tar.gz bundles
├── papers/           <- created by h2o2-arxiv-paper for TeX source + summary.md
└── ppts/             <- created by h2o2-make-ppt for slides + speaker notes
    └── META_PPT.md   <- optional: custom slide style rules
```

**Step 1: Download and summarize the paper**

> Download this paper and generate a summary: Attention Is All You Need

`h2o2-arxiv-paper` searches arXiv, confirms the paper ID, downloads the TeX source, and writes a structured summary at `papers/paper_{ID}/summary.md`.

**Step 2: Generate the slide deck**

> Make a PPT deck for Attention Is All You Need

`h2o2-make-ppt` reads `summary.md` and the TeX source, plans 3 slides, converts figures, computes layout bounds, writes the `.pptx` file and speaker notes, and runs overflow checks.

---

### h2o2-repo-cleanup

From any directory, ask Claude:

> Scan ~/Desktop/Project and show me which repositories can be cleaned up to save disk space.

The skill classifies directories into owned repos, cloned third-party repos, and non-git files, then outputs an executable `cleanup_commands.sh` script for review.

---

### h2o2-youtube-transcript-extractor

Ask Claude:

> Extract the transcript for this YouTube video: https://www.youtube.com/watch?v=xxxxxxxx

The skill queries available caption tracks (manual or auto-generated across languages) via `youtube-transcript-api`, then downloads and saves the transcript as plain text or timestamped lines.

---

### h2o2-ai-process-auditor

Ask Claude:

> Check which AI coding tools or dev server processes are still running right now.

The skill inspects running processes for leftover Claude Code, Codex, Cursor, MCP servers, Playwright browsers, and Node/Python dev servers, grouping findings into three risk tiers (confirm to stop / low-load suspect / leave alone) in read-only mode by default.

When you want to clean up specific processes, ask Claude:

> Clean up those leftover playwright-mcp processes.

The skill lists the exact PIDs, waits for your confirmation before terminating each one, and re-scans afterward to verify.

## Directory Structure

```
h2o2-skills/
├── README.md
├── README.en-US.md
├── install.sh                          <- symlink each skill into ~/.claude/skills/
├── scripts/
│   └── generate-marketplace.sh         <- scan skills/ and regenerate marketplace.json
├── .claude-plugin/
│   └── marketplace.json                <- exposes the repo as a Claude Code plugin marketplace
└── skills/                             <- all skills live here (ordered newest first below)
    ├── h2o2-research-html/
    │   ├── SKILL.md / README.md / LICENSE
    │   ├── assets/openclaw-brief.html / source-review.html
    │   ├── references/diagram-grammar.md / visual-tokens.md
    │   └── tests/check_browser.py
    ├── h2o2-agent-trajectory-html/      <- standalone V1.4 scripts, templates, examples, and tests
    ├── h2o2-research-design-html/       <- legacy path kept as compatibility entry point
    │   ├── SKILL.md / README.md / LICENSE / CHANGELOG.md
    │   ├── references/
    │   │   ├── design-guidelines.md
    │   │   ├── typography.md
    │   │   ├── translation.md
    │   │   └── scene-semantics.md
    │   ├── assets/
    │   │   ├── report-template.html / signature.html
    │   │   ├── example.html / example-compact.html
    │   │   └── example-{1440,390,320}.png / example-thinking-{1440,390,320}.png
    │   ├── examples/
    │   │   ├── agentcanary-demo.json / translation-smoke.json
    │   │   └── make_demo.py
    │   ├── scripts/
    │   │   ├── prepare_translations.py / render_report.py
    │   │   ├── quality_check.py / import_v13_html.py
    │   │   └── apple-translate/      <- local SwiftPM translation CLI
    │   └── tests/
    │       ├── test_pipeline.py / test_import.py / mock_translator.py
    │       └── check_browser.py
    ├── h2o2-fdu-badminton-booker/
    │   ├── SKILL.md
    │   ├── agents/
    │   │   └── openai.yaml
    │   ├── references/
    │   │   ├── automation-template.md
    │   │   └── fudan-page-patterns.md
    │   └── scripts/
    │       └── feishu_notify.py
    ├── h2o2-mac-disk-scan/
    │   └── SKILL.md
    ├── h2o2-paper-impact/
    │   └── SKILL.md
    ├── h2o2-paper-submission-audit/
    │   ├── SKILL.md
    │   └── references/
    │       └── report_template.md
    ├── h2o2-ai-process-auditor/
    │   ├── SKILL.md
    │   ├── scripts/
    │   │   └── ai_process_audit.py
    │   └── agents/
    │       └── openai.yaml
    ├── h2o2-youtube-transcript-extractor/
    │   └── SKILL.md
    ├── h2o2-repo-cleanup/
    │   ├── SKILL.md
    │   └── scripts/
    │       └── scan_repos.py
    ├── h2o2-make-ppt/
    │   └── SKILL.md
    ├── h2o2-arxiv-paper/
    │   └── SKILL.md
    └── h2o2-bilibili-subtitle-extractor/
        ├── SKILL.md
        └── scripts/
            └── subtitle_json_to_text.py
```
