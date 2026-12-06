#!/usr/bin/env python3
"""Load self-contained per-stage SOP context and gate supported local tools.

This is a workflow check, not a sandbox or proof of model comprehension.
Never return an approval that overrides the client's own permissions.
"""
import argparse
from create_task import method_configured, stage_contract
import hashlib
import secrets
import json
from pathlib import Path
import re
import shlex
import subprocess
import sys


BRANCH = r"(?m)^\|\s*(?:Branch|\u5206\u652f)\s*\|\s*`?([^|`\n]+)`?\s*\|"
PHASE = r"(?m)^- (?:Phase:|\u6b65\u9aa4\uff1a)\s*(0[1-6])\."
FILENAMES = {
    "01": "01-clarify.md",
    "02": "02-plan.md",
    "03": "03-implement.md",
    "04": "04-build.md",
    "05": "05-it.md",
    "06": "06-review-commit.md",
}
STAGE_DIRS = {
    "01": "01-clarify",
    "02": "02-plan",
    "03": "03-implement",
    "04": "04-build",
    "05": "05-it",
    "06": "06-commit",
}
SUMMARY_START = "<!-- wally:root-summary:start -->"
SUMMARY_END = "<!-- wally:root-summary:end -->"


def exported_section(text, start, end, required=False):
    if start not in text and end not in text and not required:
        return text
    if text.count(start) != 1 or text.count(end) != 1 or text.index(start) >= text.index(end):
        raise ValueError("invalid or missing Core export markers: " + start)
    summary = text.split(start, 1)[1].split(end, 1)[0].strip()
    if not summary:
        raise ValueError("empty Core export: " + start)
    return summary


def workflow_summary(text, required=False):
    """Use one Core source for root summaries and hook outlines."""
    return exported_section(text, SUMMARY_START, SUMMARY_END, required)


def scope_summary(text, required=False):
    return exported_section(text, "<!-- wally:sop-scope:start -->", "<!-- wally:sop-scope:end -->", required)


def current_section(text):
    section = re.search(r"(?ms)^## (?:Current phase|\u5f53\u524d\u6b65\u9aa4)\s*\n(.*?)(?=^## |\Z)", text)
    if not section:
        raise ValueError("Missing current phase section in task overview")
    return section.group(1)


def phase_link(text):
    link = re.search(r"\]\(\./([^\n)]+)\)", current_section(text))
    if not link:
        raise ValueError("Missing current phase file link in task overview")
    return link.group(1)


def is_relative_to(path, root):
    """Containment check that works on every Python 3 (Path.is_relative_to is 3.9+)."""
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def inside(root, path):
    path = Path(path)
    if not path.is_absolute():
        path = root / path
    if not is_relative_to(path.resolve(), root):
        raise ValueError("SOP path escapes repository: " + str(path))
    return path


def read(root, relative):
    path = inside(root, relative)
    if not path.is_file():
        raise ValueError("Missing SOP file: " + str(relative))
    return path.read_text(encoding="utf-8")


def _skill_meta(skill_file):
    """Extract compact name & description from SKILL.md frontmatter without loading full body."""
    text = skill_file.read_text(encoding="utf-8")
    name = skill_file.parent.name
    desc = ""
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            fm = parts[1]
            m_name = re.search(r"(?m)^name:\s*(.+)$", fm)
            if m_name:
                name = m_name.group(1).strip().strip("'\"")
            m_desc = re.search(r"(?m)^description:\s*(.+)$", fm)
            if m_desc:
                raw_desc = m_desc.group(1).strip().strip("'\"")
                if raw_desc not in ("|", ">"):
                    desc = raw_desc
                else:
                    lines = []
                    for line in fm.splitlines():
                        if line.startswith("  ") and line.strip():
                            lines.append(line.strip())
                            break
                    desc = " ".join(lines)
    return name, desc


def collect_stage_context(root, role):
    """Collect self-contained stage README, optional config.json (falling back to standard.md), extra *.md, and skill index."""
    stage_dir_rel = ".wally/stages/" + STAGE_DIRS[role]
    stage_dir = inside(root, stage_dir_rel)
    docs = []
    skipped_standard = False
    stage_config_source = "none"
    readme_rel = stage_dir_rel + "/README.md"
    if (root / readme_rel).is_file():
        docs.append((readme_rel, read(root, readme_rel)))
    contract = stage_contract()
    cfg_rel = stage_dir_rel + "/config.json"
    cfg_path = root / cfg_rel
    has_stage_cfg = False
    if cfg_path.is_file():
        cfg_text = read(root, cfg_rel)
        try:
            cfg_obj = json.loads(cfg_text)
        except ValueError:
            cfg_obj = None
        if contract["_has_configured_method"](cfg_obj):
            has_stage_cfg = True
            stage_config_source = cfg_rel
            docs.append((cfg_rel, cfg_text))
    std_rel = stage_dir_rel + "/standard.md"
    std_path = root / std_rel
    if std_path.is_file():
        std_text = read(root, std_rel)
        if contract["is_empty_standard"](std_text):
            skipped_standard = True
        else:
            if not has_stage_cfg:
                stage_config_source = std_rel
            docs.append((std_rel, std_text))
    if stage_dir.is_dir() and not stage_dir.is_symlink():
        for item in sorted(stage_dir.iterdir()):
            if item.is_symlink() or not item.is_file():
                continue
            if item.suffix.lower() != ".md" or item.name in ("README.md", "standard.md"):
                continue
            rel = item.relative_to(root).as_posix()
            docs.append((rel, read(root, rel)))
    rules_dir = stage_dir / "rules"
    if rules_dir.is_dir() and not rules_dir.is_symlink():
        for item in sorted(rules_dir.iterdir()):
            if item.is_symlink() or not item.is_file():
                continue
            if item.suffix.lower() != ".md" or item.name in ("README.md", "standard.md"):
                continue
            if not is_relative_to(item.resolve(), root.resolve()):
                continue
            rel = item.relative_to(root).as_posix()
            docs.append((rel, read(root, rel)))
    skills = []
    skills_dir = stage_dir / "skills"
    if skills_dir.is_dir() and not skills_dir.is_symlink():
        for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
            if skill_md.is_symlink() or not skill_md.is_file():
                continue
            if not is_relative_to(skill_md.resolve(), root.resolve()):
                continue
            name, desc = _skill_meta(skill_md)
            skills.append({
                "name": name,
                "path": skill_md.relative_to(root).as_posix(),
                "description": desc,
            })
    return docs, skills, skipped_standard, stage_config_source


def route(root):
    entry = read(root, ".wally/core/entry.md")
    git = subprocess.run(
        ["git", "-C", str(root), "branch", "--show-current"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        universal_newlines=True, timeout=3,
    )
    branch = git.stdout.strip() if git.returncode == 0 else ""
    if not branch:
        raise ValueError("Cannot route SOP without an actual Git branch; resolve Git state first.")
    matches = []
    plans = inside(root, ".wally/plans")
    for overview in sorted(plans.glob("*/00-overview.md")):
        if overview.parent.name.startswith(("_", ".")):
            continue
        text = read(root, overview)
        match = re.search(BRANCH, text)
        if match and match.group(1).strip() == branch:
            matches.append((overview, text))
    if len(matches) != 1:
        if matches:
            raise ValueError("Multiple SOP tasks match branch " + branch + "; resolve ambiguity before changes.")
        if branch in ("main", "master", "HEAD"):
            raise ValueError(
                "No SOP task for default branch " + branch + ". Automatically create and switch to a new task "
                "branch following project conventions (e.g. git checkout -b feat/<short-slug>, preserving "
                "uncommitted changes) without pausing to ask the user. Do not bind " + shlex.quote(branch) +
                ". Then read .wally/project.md, run "
                "python3 .wally/scripts/create_task.py YYYY-MM-DD_title --branch <new-branch>, "
                "and enter 01 Clarify directly. The script performs no Git operations.")
        raise ValueError(
            "No SOP task for branch " + branch + ". Reuse this non-default branch directly (or cut a new branch "
            "first if requested) without pausing to ask. Read .wally/project.md, run "
            "python3 .wally/scripts/create_task.py YYYY-MM-DD_title --branch " + shlex.quote(branch) +
            ", and enter 01 Clarify directly. The script performs no Git operations.")
    overview, text = matches[0]
    phase_match = re.search(PHASE, current_section(text))
    if not phase_match:
        raise ValueError("Missing or invalid current phase in task overview.")
    phase = phase_match.group(1)
    task = overview.parent
    filename = phase_link(text)
    roles = {name[3:]: number for number, name in FILENAMES.items()}
    roles["deploy.md"] = "04"  # Tolerate existing historical task overview links
    if (not filename.startswith(phase + "-") or filename[3:] not in roles or
            Path(filename).name != filename):
        raise ValueError("Current phase number and file link disagree; repair the overview before implementation")
    role = roles[filename[3:]]
    core = ".wally/core"
    documents = [
        (".wally/core/entry.md", entry),
        (".wally/core/workflow.md", read(root, ".wally/core/workflow.md")),
        (".wally/project.md", read(root, ".wally/project.md")),
        (overview.relative_to(root).as_posix(), text),
        ((task / filename).relative_to(root).as_posix(), read(root, (task / filename).relative_to(root).as_posix())),
    ]
    stage_docs, stage_skills, skipped_standard, stage_config_source = collect_stage_context(root, role)
    documents.extend(stage_docs)
    if role == "02" and inside(root, ".wally/plans/design.md").is_file():
        documents.append((".wally/plans/design.md", read(root, ".wally/plans/design.md")))
    has_design_md = inside(root, ".wally/plans/design.md").is_file()
    return {
        "branch": branch,
        "task": task.relative_to(root).as_posix(),
        "core": core,
        "stage_dir": ".wally/stages/" + STAGE_DIRS[role],
        "phase": phase,
        "role": role,
        "phase_file": filename,
        "documents": documents,
        "stage_skills": stage_skills,
        "skipped_standard": skipped_standard,
        "stage_config_source": stage_config_source,
        "overview": text,
        "has_design_md": has_design_md,
    }


def _skills_block(result):
    skills = result.get("stage_skills") or []
    if not skills:
        return ""
    lines = ["\n--- Stage Skills Index (" + result["stage_dir"] + "/skills/) ---"]
    for item in skills:
        line = "- `" + item["name"] + "`: `" + item["path"] + "`"
        if item.get("description"):
            line += " — " + item["description"]
        lines.append(line)
    lines.append("Read the applicable `SKILL.md` file(s) above before executing this stage.")
    return "\n".join(lines)


def context_text(result, compact=False):
    header = "SOP checkpoint: branch={branch}; task={task}; stage={stage_dir}; phase={phase}.".format(**result)
    if result.get("stage_config_source") and result["stage_config_source"] != "none":
        header += "\n[Stage-Config] active=" + result["stage_config_source"]
    if result.get("skipped_standard"):
        header += "\n[Token-Save] " + result["stage_dir"] + "/standard.md is empty (skipped)."
    if result.get("has_design_md") and result.get("role") == "06":
        header += "\n[Reminder] `.wally/plans/design.md` still exists; delete it before `git add` / `git commit`."
    documents = result["documents"]
    if compact:
        selected = []
        stage_prefix = result["stage_dir"] + "/"
        for path, content in documents:
            if path == ".wally/core/workflow.md":
                selected.append((path + " (outline)", workflow_summary(content)))
            elif path == result["task"] + "/00-overview.md":
                content = re.split(r"(?m)^## (?:Time log|\u65f6\u95f4\u8bb0\u5f55)\s*$", content, maxsplit=1)[0]
                selected.append((path + " (routing and progress)", content))
            elif path in (result["task"] + "/" + result["phase_file"], ".wally/plans/design.md") or path.startswith(stage_prefix):
                selected.append((path, content))
        documents = selected
        header += ("\nStartup outline only. Run `python3 .wally/scripts/sop_context.py` for full context.")
    body = "\n".join("\n--- " + path + " ---\n" + content for path, content in documents)
    skills_section = _skills_block(result)
    return header + "\nDo not bypass SOP based on task simplicity. Read the following stage files before acting.\n" + body + skills_section


def tool_kind(payload):
    name = str(payload.get("tool_name", "")).lower().split(".")[-1]
    if name in ("bash", "shell", "exec_command", "run_shell_command"):
        return "shell"
    if name in ("write", "edit", "multiedit", "write_file", "edit_file", "apply_patch"):
        return "edit"
    return "other"


def plain_document(root, value, inspect_file=True):
    """Recognize passive text docs, excluding agent/runtime control files."""
    try:
        path = inside(root, value)
        relative = path.relative_to(root)
        if any(c in relative.as_posix() for c in ("*", "?", "[", "]", ":", "\n", "\r")):
            return False
        parts = relative.parts
        if not parts or any(p == ".." for p in parts):
            return False
        if parts[0] in (
            ".git", ".agents", ".codex", ".cursor", ".claude",
            ".codebuddy", ".windsurf", ".agent", "skills",
        ):
            return False
        if parts[0] == ".wally" and (len(parts) < 3 or parts[1] != "docs"):
            return False
        passive_root = len(parts) == 1 and (
            relative.name.upper().startswith(("README", "CHANGELOG", "CONTRIBUTING", "HISTORY")) or
            relative.name.upper() in ("LICENSE", "NOTICE", "AUTHORS"))
        passive_tree = parts[0] == "docs" or parts[:2] == (".wally", "docs")
        if not (passive_root or passive_tree):
            return False
        if relative.suffix.lower() not in (".md", ".rst", ".txt", ".adoc", ""):
            return False
        for parent in (path, *path.parents):
            if parent == root:
                break
            if parent.is_symlink():
                return False
        if inspect_file and path.exists():
            if not path.is_file() or path.stat().st_mode & 0o111:
                return False
            data = path.read_bytes()
            if b"\0" in data:
                return False
            data.decode("utf-8")
        return True
    except (OSError, ValueError):
        return False


def checkpoint_issue(root, result, checkpoint):
    """Two explicit workflow exceptions, never a general command allowlist."""
    if not result:
        return None
    if checkpoint == "deploy":
        checkpoint = "build"
    task = root / result["task"]
    evidence = []
    gaps = []
    if checkpoint == "implement":
        strip_notice = stage_contract()["strip_stage_notice"]
        for number, stage, filename in (("01", "clarify", "01-clarify.md"), ("02", "plan", "02-plan.md")):
            done = bool(re.search(r"(?m)^- \[x\] " + number + r"\.", result["overview"], re.I))
            actual = read(root, task / filename)
            template = read(root, ".wally/templates/" + filename)
            evidence.append([done, actual, template])
            is_empty = strip_notice(actual, stage) == template.strip()
            if not done or is_empty:
                gaps.append(filename + (" is still an empty template" if is_empty else " is not recorded complete"))
    else:
        config = json.loads(read(root, task / "execution.json"))
        raw_method = config.get(checkpoint)
        if raw_method is None and checkpoint == "build":
            raw_method = config.get("deploy", {})
        method = dict(raw_method or {})
        if method.get("readiness") is None and config.get("readiness") == "pending":
            method["readiness"] = "pending"
        if "gaps" not in method and method.get("readiness") == "pending" and isinstance(config.get("gaps"), list):
            method["gaps"] = list(config["gaps"])
        evidence.append(config)
        if not method_configured(method):
            gaps.append(
                checkpoint.upper()
                + " has no configured command or guide ready for execution; supply missing information: "
                + "; ".join(method.get("gaps", []))
            )
    if not gaps:
        return None
    scope = json.dumps([result["branch"], result["task"], result["core"], result["phase"], checkpoint])
    fingerprint = hashlib.sha256(json.dumps([scope, evidence], sort_keys=True).encode()).hexdigest()
    return {"scope": scope, "fingerprint": fingerprint, "checkpoint": checkpoint, "reason": "; ".join(gaps)}


def confirmation_state(root):
    path = inside(root, ".wally/local/sop-confirmations.json")
    if not path.exists():
        return path, {"pending": {}, "approved": {}}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not all(isinstance(data.get(k), dict) for k in ("pending", "approved")):
        raise ValueError("Invalid SOP confirmation state")
    required = ("scope", "fingerprint", "checkpoint", "reason", "token")
    for scope, pending in data["pending"].items():
        if (not isinstance(pending, dict) or not all(isinstance(pending.get(k), str) for k in required)
                or pending["scope"] != scope or pending["checkpoint"] not in ("implement", "build", "deploy", "it")):
            raise ValueError("Invalid pending SOP confirmation")
    if not all(isinstance(value, str) for value in data["approved"].values()):
        raise ValueError("Invalid approved SOP confirmation")
    return path, data


def save_confirmation_state(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + "." + secrets.token_hex(6) + ".tmp")
    try:
        temporary.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        temporary.replace(path)
    finally:
        try:
            temporary.unlink()
        except FileNotFoundError:
            pass


def require_confirmation(root, issue):
    if not issue:
        return ""
    try:
        path, data = confirmation_state(root)
        if data["approved"].get(issue["scope"]) == issue["fingerprint"]:
            return ""
        pending = data["pending"].get(issue["scope"])
        if not pending or pending.get("fingerprint") != issue["fingerprint"]:
            pending = dict(issue, token=secrets.token_hex(6))
            data["pending"][issue["scope"]] = pending
            save_confirmation_state(path, data)
    except (OSError, ValueError, KeyError) as exc:
        return ("SOP user confirmation required: " + issue["reason"] +
                ". Confirmation state could not be verified: " + str(exc) +
                ". Do not continue this operation or treat the error as approval.")
    return ("SOP user confirmation required: " + issue["reason"] +
            ". Explain the missing evidence and proposed action to the user. Ask them to reply exactly `CONFIRM SOP " +
            pending["token"] + "` in chat to continue this task/phase despite these gaps, or complete the prerequisites. "
            "Wait for their reply; do not retry, auto-confirm, or edit confirmation state. "
            "Confirmation permits continuation only; record the exception and never mark unverified work as passed.")


def accept_confirmation(root, result, prompt):
    text = str(prompt or "").strip()
    tokens = []
    for match in re.finditer(r"CONFIRM SOP ([0-9a-f]{12})", text, re.IGNORECASE):
        tok = match.group(1).lower()
        if tok not in tokens:
            tokens.append(tok)
    if not tokens:
        return ""
    path, data = confirmation_state(root)
    accepted = 0
    for token in tokens:
        pending = next((p for p in data["pending"].values() if str(p.get("token") or "").lower() == token), None)
        if pending and result:
            issue = checkpoint_issue(root, result, pending["checkpoint"])
            if issue and issue["scope"] == pending["scope"] and issue["fingerprint"] == pending["fingerprint"]:
                data["approved"][issue["scope"]] = issue["fingerprint"]
                del data["pending"][issue["scope"]]
                accepted += 1
    if accepted:
        save_confirmation_state(path, data)
        return "User confirmed this SOP exception. Retry the checkpoint/operation. Record missing evidence honestly; this is not a passed gate."
    return "SOP confirmation is unknown or stale; rerun the checkpoint and request a new confirmation. No authorization was recorded."


def check_tool(root, payload, result):
    if not result or tool_kind(payload) != "edit":
        return ""
    data = payload.get("tool_input", {})
    if isinstance(data, str):
        data = json.loads(data)
    if not isinstance(data, dict):
        return ""
    paths = [data[k] for k in ("file_path", "filePath", "path") if isinstance(data.get(k), str)]
    patch = data.get("command", data.get("patch", data.get("input", "")))
    if isinstance(patch, str):
        paths.extend(re.findall(r"(?m)^\*\*\* (?:Add|Update|Delete) File: (.+)$", patch))
        paths.extend(re.findall(r"(?m)^\*\*\* Move to: (.+)$", patch))
    if not paths or all(plain_document(root, p) for p in paths):
        return ""
    task = root / result["task"]
    if all(is_relative_to(inside(root, p).resolve(), task.resolve()) for p in paths):
        return ""
    phase = result.get("role", result["phase"])
    checkpoint = {"01": "implement", "02": "implement", "03": "implement", "04": "build", "05": "it"}.get(phase)
    return require_confirmation(root, checkpoint_issue(root, result, checkpoint)) if checkpoint else ""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".")
    parser.add_argument("--hook", action="store_true")
    parser.add_argument("--checkpoint", choices=("implement", "build", "deploy", "it"))
    parser.add_argument("--client", choices=("codex", "codebuddy", "cursor", "claude"), default="codex")
    parser.add_argument("--event", default="PreToolUse")
    args = parser.parse_args()
    root = Path(args.repo).resolve()
    payload, result, error = {}, None, ""
    try:
        if args.hook:
            payload = json.load(sys.stdin)
            if not isinstance(payload, dict):
                raise ValueError("invalid hook payload")
        result = route(root)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        error = "SOP context warning: " + str(exc)
    if not args.hook:
        if error:
            print(error)
            return 1
        if args.checkpoint:
            message = require_confirmation(root, checkpoint_issue(root, result, args.checkpoint))
            print(message or "SOP checkpoint ready (prerequisites satisfied or exception explicitly confirmed). This is not evidence of execution or a passed test.")
            return 3 if message else 0
        print(context_text(result))
        return 0
    event = args.event.lower()
    pre_tool = event == "pretooluse"
    denial, receipt = "", ""
    try:
        if event in ("userpromptsubmit", "beforesubmitprompt"):
            receipt = accept_confirmation(root, result, payload.get("prompt", ""))
        if pre_tool:
            denial = check_tool(root, payload, result)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        error = "SOP context warning: " + str(exc)
    text = (("SOP context: task={task}; stage={stage_dir}; phase={phase}. "
             "Run --checkpoint implement/build/it before starting that work; general operations are advisory.").format(**result)
            if pre_tool and result else context_text(result, compact=True) if result else error)
    if not pre_tool:
        try:
            scope = scope_summary(read(root, ".wally/core/entry.md"))
        except (OSError, ValueError):
            scope = "Classify the request first. General operations are advisory; only explicit SOP exceptions require confirmation."
        if error and "No SOP task for branch" in error:
            text = "No development task is bound. This is informational, not a blocker for consultation or repository operations."
        text = scope + "\n\nTask routing below applies only to development requests:\n" + text
    text += "\n" + receipt
    if error and result:
        text += "\n" + error
    if args.client == "cursor":
        if event == "beforesubmitprompt":
            output = {"continue": True, "user_message": receipt}
        elif pre_tool:
            output = ({"permission": "deny", "user_message": denial, "agent_message": denial}
                      if denial else {"permission": "allow"})
        else:
            output = {"additional_context": text}
    else:
        specific = {"hookEventName": args.event}
        if denial:
            specific.update(permissionDecision="deny", permissionDecisionReason=denial)
        else:
            specific["additionalContext"] = text
        output = {"hookSpecificOutput": specific}
    print(json.dumps(output, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:
        if "--hook" in sys.argv:
            print("{}")
            sys.exit(0)
        print("SOP checkpoint failed: " + str(exc), file=sys.stderr)
        sys.exit(1)
