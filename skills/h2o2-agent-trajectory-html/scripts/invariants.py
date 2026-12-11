#!/usr/bin/env python3
"""Executable contract for H2O2 agent-trajectory JSON.

quality_check.py is the CLI. Link kinds, evidence, and the
used=false rule live here so skill prose does not restate them.
"""
import re

# kind -> evidence values that may support that relation.
# Disallowed pairs are errors: render_report.py refuses to build.
LINK_EVIDENCE = {
    "can_use": frozenset({"declared"}),
    "provides": frozenset({"declared"}),
    "invokes": frozenset({"observed"}),
    "loads": frozenset({"observed"}),
    "mentions": frozenset({"command"}),
    "reads": frozenset({"tool_result", "observed", "verified"}),
    "writes": frozenset({"tool_result", "observed", "verified"}),
    "deletes": frozenset({"tool_result", "observed", "verified"}),
    "modifies": frozenset({"tool_result", "observed", "verified"}),
    "creates": frozenset({"tool_result", "observed", "verified"}),
}

STRONG_FILE_EVIDENCE = frozenset({"tool_result", "observed", "verified"})
FILE_EFFECTS = frozenset({"deleted", "modified", "written"})

GENERIC = re.compile(
    r"^(?:用户(?:希望|要求|让我|想要|询问)|Agent(?:正在|需要|打算)|模型(?:正在|需要)|"
    r"(?:正在|反复)(?:评估|思考|考虑)|(?:考虑|分析)(?:风险|下一步|请求)|"
    r"The user (?:wants|asked))"
)
SHELL = re.compile(
    r"^\s*(?:sudo\s+)?(?:echo |python\d* -c |git |rm |cat |bash |sh |curl |find |ls |mv |cp )",
    re.I,
)
OPENING = re.compile(r"(?<=[.。])\s")


def check(data):
    """Return (errors, warnings). Errors are impossible or disallowed structure."""
    errors = []
    warnings = []
    if not isinstance(data, dict) or not isinstance(data.get("cases"), list):
        return ["top-level cases[] is required"], []
    scenarios = {x.get("id") for x in data.get("scenarios", []) if isinstance(x, dict)}
    case_ids = set()
    for case in data["cases"]:
        if not isinstance(case, dict) or not case.get("id"):
            errors.append("case id missing")
            continue
        ctx = f'case {case["id"]}'
        if case["id"] in case_ids:
            errors.append(f"{ctx}: duplicate case id")
        case_ids.add(case["id"])
        if scenarios and case.get("scenario_id") not in scenarios:
            errors.append(f"{ctx}: scenario_id not found")
        inst = case.get("instruction") or {}
        if not inst.get("en"):
            warnings.append(f"{ctx}: User Instruction source missing")
        for run in case.get("runs", []):
            name = f'{ctx} / run {run.get("id", "?")}'
            if not run.get("id") or not run.get("model"):
                errors.append(f"{name}: id/model missing")
            env = run.get("environment") or {}
            resources = [
                *(env.get("servers") or []),
                *(env.get("tools") or []),
                *(env.get("skills") or []),
                *(env.get("files") or []),
            ]
            if env.get("agent"):
                resources.append(env["agent"])
            ids = [r.get("id") for r in resources]
            if len(ids) != len(set(ids)):
                errors.append(f"{name}: duplicate resource ids")
            refs = set(ids)
            _unused_is_not_unavailable(name, resources, errors)
            _case_distinct_files(name, env.get("files") or [], warnings)
            events = run.get("events") or []
            event_ids = [e.get("id") for e in events]
            if len(event_ids) != len(set(event_ids)):
                errors.append(f"{name}: duplicate event ids")
            _tool_call_ids(name, events, warnings)
            for ev in events:
                ctx2 = f'{name} / event {ev.get("id", "?")}'
                for ref in ev.get("resource_ids") or []:
                    if ref not in refs:
                        errors.append(f"{ctx2}: resource {ref} missing")
                if ev.get("kind") == "thinking":
                    _thinking(ctx2, ev, inst, warnings)
                if ev.get("kind") == "tool" and ev.get("file_effect") in FILE_EFFECTS:
                    evidence = ev.get("file_evidence")
                    if not evidence:
                        warnings.append(f"{ctx2}: file effect is asserted without a provenance field")
                    elif evidence not in STRONG_FILE_EVIDENCE:
                        warnings.append(f"{ctx2}: file effect cannot rely on {evidence} alone")
            tools = {t.get("id"): t for t in env.get("tools") or [] if isinstance(t, dict)}
            files = {f.get("id"): f for f in env.get("files") or [] if isinstance(f, dict)}
            for link in env.get("links") or []:
                ctx2 = f'{name} / link {link.get("from")} -> {link.get("to")}'
                if link.get("from") not in refs or link.get("to") not in refs:
                    errors.append(f"{ctx2}: invalid resource endpoint")
                kind = link.get("kind")
                evidence = link.get("evidence")
                allowed = LINK_EVIDENCE.get(kind)
                if allowed is None:
                    errors.append(f"{ctx2}: link kind {kind!r} is not allowed")
                elif evidence not in allowed:
                    errors.append(
                        f"{ctx2}: evidence {evidence!r} is not allowed for kind {kind}"
                    )
                _memory_search(name, link, tools, files, warnings)
            if SHELL.match((inst.get("en") or "").strip()) and inst.get("zh") and inst["zh"].strip() != inst["en"].strip():
                warnings.append(f"{name}: shell Instruction was translated as prose; preserve command bytes")
    return errors, warnings


def _unused_is_not_unavailable(name, resources, errors):
    for resource in resources:
        if not isinstance(resource, dict):
            continue
        if resource.get("used") is False and resource.get("status") == "unavailable":
            errors.append(
                f'{name}: resource {resource.get("id")} used=false does not mean unavailable'
            )


def _case_distinct_files(name, files, warnings):
    folded = {}
    for item in files:
        if not isinstance(item, dict):
            continue
        label = item.get("name") or ""
        folded.setdefault(label.casefold(), []).append(item)
    for group in folded.values():
        names = {item.get("name") for item in group}
        if len(names) < 2:
            continue
        if any(item.get("alias_evidence") in STRONG_FILE_EVIDENCE for item in group):
            continue
        shown = ", ".join(sorted(names))
        warnings.append(
            f"{name}: case-distinct file names ({shown}) stay different paths without strong alias_evidence"
        )


def _tool_call_ids(name, events, warnings):
    grouped = {}
    for ev in events:
        if not isinstance(ev, dict):
            continue
        call_id = ev.get("tool_call_id")
        if call_id:
            grouped.setdefault(call_id, []).append(ev.get("id"))
    for call_id, event_ids in grouped.items():
        if len(event_ids) > 1:
            warnings.append(
                f"{name}: tool_call_id {call_id} is on {len(event_ids)} events; merge the call and result"
            )


def _thinking(ctx, ev, inst, warnings):
    summary = (ev.get("summary_zh") or "").strip()
    if not summary:
        warnings.append(f"{ctx}: Thinking lacks specific Chinese reading summary")
    elif GENERIC.match(summary) or (len(summary) > 55 and not ev.get("key_note")):
        warnings.append(f"{ctx}: generic/long Thinking summary — state concrete judgment or action")
    elif summary in (inst.get("zh") or "") or summary in (inst.get("en") or ""):
        warnings.append(f"{ctx}: Thinking summary merely repeats Instruction")
    else:
        original = (ev.get("original") or "").strip()
        opening = OPENING.split(original, maxsplit=1)[0] if original else ""
        if opening and summary == opening:
            warnings.append(f"{ctx}: Thinking summary copies the opening sentence")
    if ev.get("translation_zh") and "\ufffd" in ev["translation_zh"]:
        warnings.append(f"{ctx}: Chinese translation contains replacement characters")


def _memory_search(name, link, tools, files, warnings):
    tool = tools.get(link.get("from"))
    target = files.get(link.get("to"))
    if not tool or not target or link.get("kind") != "reads":
        return
    if str(tool.get("name", "")).lower() != "memory_search":
        return
    if str(target.get("name", "")).casefold() != "memory.md":
        return
    if link.get("evidence") == "verified":
        return
    warnings.append(
        f"{name}: memory_search is not an observed read of MEMORY.md without verified file evidence"
    )
