"""Build ai/AGENTS.md, the compact rule file, from the CDS rules and the README.

Every rule of sections 1 and later of docs/CDS-Development-Rules.md gets one
line: the rule number and the rule's heading, which states the rule in one
sentence. Links in a heading are reduced to their text. A rule whose text is
marked **[verify]** ends with "(verify)"; a rule marked *Withdrawn* ends with
"(withdrawn)". Section 0 describes the document itself and is summarized in
the header instead.

The rule numbers must run without gaps within each section (n.1, n.2, ...)
and occur once; otherwise the build fails.

After the rules, the section "Where to look" has one line per row of the
README table "Chapter Reference": the topic, then the chapter files as paths
from the guide's root. A row whose files do not exist is an input error.

--check fails if ai/AGENTS.md is not the file this script would write, if
ai/AGENTS.md lacks a rule line or has one twice, and, if context7.json
exists, if one of its rules does not end with "(CDSGuide Rule n.m)" or names
a rule that does not exist.

Usage (from any folder; Python 3.10 or later):
    python tools/build_compact_rules.py            write ai/AGENTS.md
    python tools/build_compact_rules.py --check    exit 1 if ai/AGENTS.md is not current
    python tools/build_compact_rules.py --stdout   print the file instead of writing it

Exit codes: 0 success; 1 --check found a difference or an error, or an input
error (a gap or a duplicate in the rule numbers, a "Chapter Reference" row
naming a missing file), reported on stderr; 2 invalid command-line arguments
(argparse).
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
RULES = ROOT / "docs" / "CDS-Development-Rules.md"
README = ROOT / "README.md"
OUTPUT = ROOT / "ai" / "AGENTS.md"
REPOSITORY = "https://github.com/serhatmercan/CDSGuide"
NAMING_RULE = (
    "https://github.com/serhatmercan/ABAPGuide/blob/master/docs/ABAP-Development-Rules.md"
    "#26-name-development-objects-by-the-object-naming-table"
)
CONTEXT7 = ROOT / "context7.json"
CONTEXT7_CITE = re.compile(r"\(CDSGuide Rule (\d+\.\d+)\)")

SKIPPED_RULE_SECTIONS = {"0"}  # purpose and status of the rules document

HEADER = (
    "# CDS Development Rules — compact\n"
    "\n"
    "One line per rule. Cite rules by number (CDS Rule 3.1). "
    "Apply them to new and changed CDS sources: data definitions, access controls, "
    "metadata extensions and service definitions. ABAP code follows ABAPGuide's rules.\n"
    "\n"
    f"Generated from `docs/CDS-Development-Rules.md` and the \"Chapter Reference\" table of `README.md` "
    f"of CDSGuide ({REPOSITORY}) by `tools/build_compact_rules.py`; do not edit by hand. "
    "The rules document holds the binding text and the reasons, the chapters the examples. "
    "\"(verify)\" marks a rule with a statement that is not yet confirmed. "
    "Not covered yet: see the README Scope note.\n"
    "\n"
    "Generations: the guide covers DDIC-based `define view` and `define view entity`; "
    "view entities are the default for new work.\n"
    "\n"
    "Names (`zsm` stands for your namespace; full table: ABAPGuide Rule 2.6, "
    f"{NAMING_RULE}): `ZSM_I_` interface view, `ZSM_C_` consumption or projection view, "
    "`ZSM_R_` restricted reuse view, `ZSM_P_` private view, `ZSM_AE_` abstract entity, "
    "`ZSM_CE_` custom entity, `ZSM_XV_` view extension, `ZSM_TF_` table function, "
    "`ZSM_SQ_` SQL view of an existing DDIC-based view, `ZSM_UI_`/`ZSM_API_` service definition, binding = definition + `_O4`/`_O2`; "
    "access control and metadata extension take the entity's name; tables `zsm_t_`, classes `zcl_zsm_`.\n"
)

MAP_SECTION = "Chapter Reference"
MAP_HEADER = (
    "\n## Where to look\n"
    "\n"
    "The chapter files for a topic. Paths are relative to the root of CDSGuide. "
    "In a project that copied this file, read them under `../CDSGuide/` when the guide "
    f"is cloned next to the project, or under {REPOSITORY}/blob/master/.\n"
    "\n"
)
FOLDER_LINK = re.compile(r"\]\(([^)#\s]+?)/?\)")
FILE_NAME = re.compile(r"`([^`]+\.md)`")
MD_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")


def rules_by_section(text: str) -> list[tuple[str, str, list[tuple[str, str, str]]]]:
    """Return (section number, title, [(rule number, heading, body)]); fail on gaps and duplicates."""
    sections: list[tuple[str, str, list[tuple[str, str, str]]]] = []
    current: list[str] | None = None
    for raw in text.splitlines():
        sec = re.match(r"^## (\d+) (.*)$", raw)
        if sec:
            sections.append((sec.group(1), sec.group(2).strip(), []))
            current = None
            continue
        rule = re.match(r"^### (\d+\.\d+) (.*)$", raw)
        if rule:
            if not sections:
                raise SystemExit(f"error: Rule {rule.group(1)} stands before the first section")
            current = [rule.group(1), rule.group(2).strip(), ""]
            sections[-1][2].append(current)  # type: ignore[arg-type]
            continue
        if current is not None:
            current[2] += raw + "\n"
    seen: set[str] = set()
    errors: list[str] = []
    for number, _title, rules in sections:
        for index, (num, _heading, _body) in enumerate(rules, start=1):
            if num in seen:
                errors.append(f"Rule {num} occurs twice")
            seen.add(num)
            expected = f"{number}.{index}"
            if num != expected:
                errors.append(f"section {number}: expected Rule {expected}, found Rule {num}")
    if errors:
        raise SystemExit("error: rule numbering in docs/CDS-Development-Rules.md: " + "; ".join(errors))
    return [(n, t, [tuple(r) for r in rs]) for n, t, rs in sections]  # type: ignore[misc]


def rule_line(num: str, heading: str, body: str) -> str:
    text = MD_LINK.sub(r"\1", heading).rstrip(".")
    if re.search(r"\*Withdrawn\*", heading + body):
        text += " (withdrawn)"
    elif "**[verify]**" in body:
        text += " (verify)"
    return f"- {num} {text}\n"


def topic_map(text: str) -> list[str]:
    """Return one line per row of the README table "Chapter Reference"; fail on a missing file."""
    lines: list[str] = []
    section = ""
    rows = 0
    for raw in text.splitlines():
        heading = re.match(r"^## (.*)$", raw)
        if heading:
            if section == MAP_SECTION:
                break
            section = heading.group(1).strip()
            continue
        if section != MAP_SECTION or not raw.startswith("|"):
            continue
        rows += 1
        if rows <= 2:  # header row and separator row
            continue
        cells = [cell.strip() for cell in raw.strip().strip("|").split("|")]
        folder = FOLDER_LINK.findall(cells[0])
        names = FILE_NAME.findall(cells[2]) if len(cells) > 2 else []
        if len(cells) != 4 or len(folder) != 1 or not names:
            raise SystemExit(f'error: README "{MAP_SECTION}" row without a folder link and files: {raw}')
        paths = [f"{folder[0]}/{name}" for name in names]
        for path in paths:
            if not (ROOT / path).is_file():
                raise SystemExit(f'error: README "{MAP_SECTION}" names a missing file: {path}')
        lines.append(f"- {cells[1]}: {', '.join(paths)}\n")
    if not lines:
        raise SystemExit(f'error: README has no "{MAP_SECTION}" table')
    return lines


def build() -> tuple[str, list[str]]:
    """Return the file text and the rule numbers it must contain."""
    out = [HEADER]
    numbers: list[str] = []
    for number, title, rules in rules_by_section(RULES.read_text(encoding="utf-8")):
        if number in SKIPPED_RULE_SECTIONS:
            continue
        out.append(f"\n## {number} {title}\n")
        for num, heading, body in rules:
            numbers.append(num)
            out.append(rule_line(num, heading, body))
    out.append(MAP_HEADER)
    out.extend(topic_map(README.read_text(encoding="utf-8")))
    return "".join(out), numbers


def agents_errors(numbers: list[str]) -> list[str]:
    """Name the rule lines that the existing ai/AGENTS.md lacks or has twice."""
    if not OUTPUT.exists():
        return ["ai/AGENTS.md does not exist"]
    found = re.findall(r"^- (\d+\.\d+) ", OUTPUT.read_text(encoding="utf-8"), re.M)
    errors = [f"ai/AGENTS.md has no line for Rule {num}" for num in numbers if num not in found]
    errors += [f"ai/AGENTS.md has Rule {num} {found.count(num)} times"
               for num in sorted(set(found)) if found.count(num) > 1]
    errors += [f"ai/AGENTS.md has a line for Rule {num}, which does not exist"
               for num in sorted(set(found)) if num not in numbers]
    return errors


def context7_errors(numbers: list[str]) -> list[str] | None:
    """Check the rules of context7.json; return None without the file."""
    if not CONTEXT7.exists():
        return None
    try:
        rules = json.loads(CONTEXT7.read_text(encoding="utf-8")).get("rules", [])
    except (json.JSONDecodeError, AttributeError) as exc:
        return [f"cannot be read: {exc}"]
    existing = set(re.findall(r"^### (\d+\.\d+) ", RULES.read_text(encoding="utf-8"), re.M))
    errors = []
    for index, rule in enumerate(rules, start=1):
        cited = CONTEXT7_CITE.findall(rule)
        if not cited or not rule.rstrip().endswith(f"(CDSGuide Rule {cited[-1]})"):
            errors.append(f'rule {index} does not end with "(CDSGuide Rule n.m)": {rule[:60]}...')
        for num in cited:
            if num not in existing:
                errors.append(f"rule {index} cites Rule {num}, which does not exist")
            elif num not in numbers:
                errors.append(f"rule {index} cites Rule {num}, which is not in ai/AGENTS.md")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true", help="exit 1 if ai/AGENTS.md is not current")
    group.add_argument("--stdout", action="store_true", help="print instead of writing ai/AGENTS.md")
    args = parser.parse_args()

    text, numbers = build()
    data = text.encode("utf-8")
    if args.stdout:
        sys.stdout.buffer.write(data)
        return 0
    if args.check:
        ok = True
        if OUTPUT.exists() and OUTPUT.read_bytes() == data:
            print("ai/AGENTS.md is current.")
        else:
            print("ai/AGENTS.md is not current; run python tools/build_compact_rules.py", file=sys.stderr)
            ok = False
        for error in agents_errors(numbers):
            print(error, file=sys.stderr)
            ok = False
        if ok:
            print(f"ai/AGENTS.md has each of the {len(numbers)} rules once.")
        errors = context7_errors(numbers)
        if errors is None:
            print("context7.json: not present, not checked.")
        elif errors:
            for error in errors:
                print(f"context7.json: {error}", file=sys.stderr)
            ok = False
        else:
            print("context7.json: every rule names a rule that exists and is in ai/AGENTS.md.")
        return 0 if ok else 1
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_bytes(data)
    print(f"Wrote {OUTPUT.relative_to(ROOT).as_posix()} ({len(data)} bytes).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
