#!/usr/bin/env python3
"""Create a task using the self-contained six-stage `.wally/` layout."""
import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import runpy
import tempfile


def stage_contract():
    """Load the portable sibling without relying on the caller's import path."""
    return runpy.run_path(str(Path(__file__).with_name("stage_standards.py")))


def is_relative_to(path, root):
    """Containment check that works on every Python 3 (Path.is_relative_to is 3.9+)."""
    try:
        path.relative_to(root)
        return True
    except ValueError:
        return False


def method_configured(method):
    """Pending setup guides are not execution methods; retain legacy config semantics."""
    return (method.get("readiness") != "pending" and
            any(str(method.get(key) or "").strip() for key in ("command", "guide")))


def execution_config(root, config_file=None):
    """Read customer-owned execution methods; normalize legacy `deploy` key to `build`."""
    path = Path(config_file) if config_file else Path(root) / ".wally/config.json"
    if not config_file and not is_relative_to(path.resolve(), Path(root).resolve()):
        raise ValueError("execution configuration escapes repository")
    if path.is_symlink() and not path.exists():
        raise ValueError("broken execution configuration link")
    if path.exists():
        config = json.loads(path.read_text(encoding="utf-8"))
    else:
        config = {
            "schema": 1,
            "build": {"command": "", "guide": "", "verify": "", "rollback": ""},
            "it": {"command": "", "guide": "", "success_criteria": ""},
        }
    if not isinstance(config, dict) or config.get("schema") != 1:
        raise ValueError("invalid execution configuration schema")
    if "build" not in config and isinstance(config.get("deploy"), dict):
        config = dict(config)
        config["build"] = config.pop("deploy")
    if not config_file:
        stage_config = stage_contract()["load"](root, config)
        if stage_config is not None:
            config = stage_config["execution_config"]
            if "build" not in config and isinstance(config.get("deploy"), dict):
                config["build"] = config.pop("deploy")
    top_readiness = config.get("readiness")
    if top_readiness not in (None, "pending", "ready"):
        raise ValueError("invalid top-level execution readiness")
    top_gaps = config.get("gaps")
    if top_gaps is not None and (not isinstance(top_gaps, list) or any(not isinstance(item, str) for item in top_gaps)):
        raise ValueError("invalid top-level execution gaps")
    for phase in ("build", "it"):
        raw_method = config.get(phase, {})
        if not isinstance(raw_method, dict):
            raise ValueError("invalid execution method: " + phase)
        method = dict(raw_method)
        if method.get("readiness") is None and top_readiness == "pending":
            method["readiness"] = "pending"
        if "gaps" not in method and method.get("readiness") == "pending" and top_gaps:
            method["gaps"] = list(top_gaps)
        if any(not isinstance(method.get(key, ""), str)
               for key in ("command", "guide", "verify", "rollback", "success_criteria")):
            raise ValueError("invalid execution method: " + phase)
        if method.get("readiness") not in (None, "pending", "ready"):
            raise ValueError("invalid execution readiness: " + phase)
        if "gaps" in method and (not isinstance(method["gaps"], list) or
                                 any(not isinstance(item, str) for item in method["gaps"])):
            raise ValueError("invalid execution gaps: " + phase)
        if method.get("readiness") == "ready" and not method_configured(method):
            raise ValueError("ready execution method requires a command or guide: " + phase)
        config[phase] = method
    return config


def templates(directory, steps, rule_root=".wally"):
    if steps != 6:
        raise ValueError("new task templates must retain all six phases")
    result = {}
    for path in sorted(directory.rglob("*")):
        if not path.is_file():
            continue
        name = path.relative_to(directory).as_posix()
        text = path.read_text(encoding="utf-8").replace("{{STEPS}}", str(steps)).replace("{{RULE_ROOT}}", rule_root)
        result[name] = text
    return result


def create(root, name, branch, config_file=None):
    root = Path(root).resolve()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}_[\w.-]+", name) or name.endswith("."):
        raise ValueError("task name must be YYYY-MM-DD_title without path separators")
    datetime.strptime(name[:10], "%Y-%m-%d")
    if not branch or any(c in branch for c in "|`\n\r") or branch in ("main", "master", "HEAD"):
        raise ValueError("supply the actual non-default task branch")

    def inside(rel):
        path = root / rel
        if not is_relative_to(path.resolve(), root):
            raise ValueError("path escapes repository: " + str(rel))
        return path

    state = json.loads(inside(".wally/install-state.json").read_text(encoding="utf-8"))
    if state.get("translation_sources"):
        raise ValueError("finish pending project translations before creating a new task")
    if state.get("schema") != 2 or state.get("steps") != 6:
        raise ValueError("upgrade SOP initialization before creating six-phase tasks")
    for required in (".wally/core/entry.md", ".wally/core/workflow.md", ".wally/project.md",
                     ".wally/stages/01-clarify/README.md"):
        if not inside(required).is_file():
            raise ValueError("missing required SOP file: " + required)
    task = inside(".wally/plans/" + name)
    if task.exists():
        raise ValueError("task already exists: " + name)
    for overview in task.parent.glob("*/00-overview.md"):
        if overview.parent.name == "_template":
            continue
        match = re.search(
            r"(?m)^\|\s*(?:Branch|\u5206\u652f)\s*\|\s*`?([^|`\n]+)`?\s*\|",
            inside(overview.relative_to(root)).read_text(encoding="utf-8"),
        )
        if match and match.group(1).strip() == branch:
            raise ValueError("branch already belongs to task: " + overview.parent.name)
    template_dir = inside(".wally/templates")
    if not (template_dir / "00-overview.md").is_file():
        raise ValueError("missing task template: .wally/templates/00-overview.md")
    files = templates(template_dir, state["steps"], ".wally")
    if "00-overview.md" not in files:
        raise ValueError("missing overview template")
    language = state.get("language", "zh")
    overview = files["00-overview.md"].replace("[YYYY-MM-DD] <Task title>", name).replace("[YYYY-MM-DD] <\u4efb\u52a1\u6807\u9898>", name)
    overview = overview.replace("`feature/xxx`", "`" + branch + "`").replace("| Created | YYYY-MM-DD |", "| Created | " + name[:10] + " |")
    overview = overview.replace("| \u521b\u5efa\u65e5\u671f | YYYY-MM-DD |", "| \u521b\u5efa\u65e5\u671f | " + name[:10] + " |")
    config = execution_config(root, config_file)
    files["execution.json"] = json.dumps(config, ensure_ascii=False, indent=2) + "\n"
    decided_at = datetime.now().astimezone().isoformat(sep=" ", timespec="seconds")
    design_doc = inside(".wally/plans/design.md")
    has_design_md = design_doc.is_file()
    if has_design_md:
        overview = overview.replace("- [ ] 01. Clarify", "- [x] 01. Clarify [SKIPPED: design.md]")
        overview = overview.replace("- \u6b65\u9aa4\uff1a01. Clarify", "- \u6b65\u9aa4\uff1a02. Plan")
        overview = overview.replace("- \u6587\u4ef6\uff1a[01-clarify.md](./01-clarify.md)", "- \u6587\u4ef6\uff1a[02-plan.md](./02-plan.md)")
        overview = overview.replace("- Phase: 01. Clarify", "- Phase: 02. Plan")
        overview = overview.replace("- File: [01-clarify.md](./01-clarify.md)", "- File: [02-plan.md](./02-plan.md)")
        overview = re.sub(
            r"(?m)^\| 01 \| Clarify \|.*$",
            "| 01 | Clarify | " + decided_at + " | " + decided_at
            + " | 0s | 0 | SKIPPED: design.md (../design.md) |",
            overview,
        )
        if "01-clarify.md" in files:
            clarify_header = "Design handoff status" if language == "en" else "\u534f\u540c\u8bbe\u8ba1\u627f\u63a5\u72b6\u6001"
            clarify_reason = (
                "Detected `.wally/plans/design.md`; upstream multi-repo clarification is distilled in `../design.md`. "
                "Task enters `02 Plan` directly. Delete `.wally/plans/design.md` before `git commit` in `06 Commit`."
                if language == "en"
                else "\u68c0\u6d4b\u5230 `.wally/plans/design.md`\uff0c\u9700\u6c42\u6f84\u6e05\u5df2\u5728\u4e0a\u6e38\u591a\u4ed3\u534f\u540c\u5b8c\u6210\u5e76\u6c89\u6dc0\u4e8e `../design.md`\uff0c"
                "\u672c\u4efb\u52a1\u76f4\u63a5\u8fdb\u5165 `02 Plan` \u9636\u6bb5\u3002\u6700\u7ec8\u5728 `06 Commit` \u63d0\u4ea4\u524d\u987b\u5220\u9664 `.wally/plans/design.md`\u3002"
            )
            clarify_note = (
                "\n\n## " + clarify_header + "\n\n"
                "- Status: SKIPPED (design.md)\n"
                "- Source: `../design.md` (`.wally/plans/design.md`)\n"
                "- Decision time: " + decided_at + "\n"
                "- Reason: " + clarify_reason + "\n"
            )
            heading, body = files["01-clarify.md"].split("\n", 1)
            files["01-clarify.md"] = heading + clarify_note + "\n" + body
    for number, phase, title, filename in (("04", "build", "Build", "04-build.md"), ("05", "it", "IT", "05-it.md")):
        method = config.get(phase, {})
        configured = method_configured(method)
        status = "BLOCKED" if method.get("readiness") == "pending" else ("PENDING" if configured else "SKIPPED")
        reason = ("Customer execution method is configured; execute it when this phase is reached."
                  if configured else "No customer execution method is configured; not executed or verified.")
        if language == "zh":
            reason = ("\u5df2\u914d\u7f6e\u5ba2\u6237\u6267\u884c\u65b9\u6cd5\uff0c\u8fdb\u5165\u672c\u9636\u6bb5\u65f6\u6267\u884c\u3002"
                      if configured else "\u5ba2\u6237\u672a\u914d\u7f6e\u6267\u884c\u65b9\u6cd5\uff0c\u81ea\u52a8\u8df3\u8fc7\uff1b\u672a\u6267\u884c\u6216\u9a8c\u8bc1\u3002")
        if method.get("readiness") == "pending":
            reason = "Required execution setup is incomplete; request missing information from the user."
        header = "Execution status" if language == "en" else "\u6267\u884c\u72b6\u6001"
        annotation = ("\n\n## " + header + "\n\n- Status: " + status + "\n- Reason: " + reason +
                      "\n- Configuration snapshot: `./execution.json` → `" + phase + "`\n")
        if method.get("readiness") == "pending":
            annotation += (
                "- Setup pending; request missing information from the user: "
                + "; ".join(method.get("gaps", []))
                + "\n"
            )
        if not configured and method.get("readiness") != "pending":
            annotation += "- Skip decision at task creation: " + decided_at + "\n"
            overview = overview.replace("- [ ] " + number + ". " + title,
                                        "- [x] " + number + ". " + title + " [SKIPPED: not configured]")
            overview = re.sub(r"(?m)^\| " + number + r" \| " + title + r" \|.*$",
                              "| " + number + " | " + title + " | " + decided_at + " | " + decided_at +
                              " | 0s | 0 | SKIPPED: not configured; decision time, not execution |", overview)
        if filename in files:
            heading, body = files[filename].split("\n", 1)
            files[filename] = heading + annotation + "\n" + body
    files["00-overview.md"] = overview
    task.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".new-task-", dir=task.parent) as staging:
        staged = Path(staging) / name
        staged.mkdir()
        for rel, text in files.items():
            path = staged / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        if task.exists():
            raise ValueError("task appeared while preparing: " + name)
        staged.rename(task)
    print("Created " + str(task))
    if has_design_md:
        print("Detected .wally/plans/design.md; skipped 01 Clarify and starting at 02 Plan.")
    return task


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("--branch", required=True)
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--config-file", help="Explicit execution-method snapshot for this new task")
    args = parser.parse_args()
    try:
        create(args.repo_root, args.name, args.branch, args.config_file)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, "[ERROR] " + str(error) + "\n")


if __name__ == "__main__":
    main()
