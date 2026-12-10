"""Generate traceability and verify the local release. No target code or network."""
import argparse
import csv
import hashlib
import re
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "security-audit"
BUILD = ROOT / "build"


def require(condition, message):
    if not condition:
        raise SystemExit(message)


def load(path):
    return path.read_text(encoding="utf-8-sig")


def verify_inputs():
    snapshot = {}
    for line in load(BUILD / "input-sha256.txt").splitlines():
        digest, path = line.split("  ", 1)
        snapshot[path.replace("\\", "/").removeprefix("./")] = digest
    expected = {f"original/{filename}": digest for filename, digest in re.findall(
        r"^- " + chr(96) + r"([^" + chr(96) + r"]+)" + chr(96) + r": " + chr(96) + r"([a-f0-9]{64})" + chr(96),
        load(ROOT / "07-PACKAGE-VERIFICATION.md"), re.M,
    )}
    require(len(expected) == 29 and len(snapshot) == 38, "Input inventory differs")
    require(all(snapshot.get(path) == digest for path, digest in expected.items()), "Provided original hash mismatch")
    actual = {p.relative_to(ROOT).as_posix() for p in (ROOT / "original").glob("*.md")}
    require(actual == set(expected), "Original file inventory differs")
    for path, digest in snapshot.items():
        require(hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest, f"Input changed: {path}")
    return len(snapshot)


def extract_controls():
    controls, legacy, expansion = {}, {}, {}
    for path in sorted((SKILL / "references/controls").glob("*.md")):
        for number, line in enumerate(load(path).splitlines(), 1):
            if not re.match(r"^\| [A-Z]+-\d\d ", line):
                continue
            fields = [field.strip() for field in line.split("|")[1:-1]]
            require(len(fields) == 9 and all(fields), f"{path.name}:{number}: incorrect control schema")
            identity = fields[0].split()[0]
            require(identity not in controls, f"Duplicate ID: {identity}")
            controls[identity] = f"references/controls/{path.name}#L{number}"
            for origin in fields[1].split(","):
                origin = origin.strip()
                require(re.fullmatch(r"(?:\d\d|X8\.\d+)", origin), f"Unknown origin: {origin}")
                target = expansion if origin.startswith("X") else legacy
                target.setdefault(origin, []).append(identity)
    require(set(legacy) == {f"{i:02}" for i in range(1, 59)}, "Legacy coverage mismatch")
    require(set(expansion) == {f"X8.{i}" for i in range(1, 15)}, "Extension coverage mismatch")
    return controls, legacy, expansion


SECTION_DESTINATIONS = [
    "SKILL.md", "SKILL.md; references/workflow.md", "references/standards.md",
    "SKILL.md; README.md", "SKILL.md", "references/workflow.md; references/controls.md",
    "references/coverage-matrix.md", "references/coverage-matrix.md", "references/stacks.md",
    "references/controls.md", "references/workflow.md; references/changes.md",
    "references/workflow.md", "references/decisions.md", "references/decisions.md",
    "references/changes.md", "references/changes.md", "references/decisions.md",
    "assets/audit-templates.md", "references/changes.md", "SKILL.md; references/workflow.md",
    "../build/EVAL-PLAN.md", "references/changes.md; ../build/EVAL-RESULTS.md",
    "references/changes.md; CHANGELOG.md", "SKILL.md", "README.md; assets/audit-templates.md",
    "../build/EVAL-RESULTS.md", "../build/STATE.md; ../build/REQUIREMENTS.csv",
    "SKILL.md; ../build/STATE.md",
]
MODE_NAMES = ["QUICK AUDIT", "FULL AUDIT", "TARGETED AUDIT", "SECURE DESIGN",
              "REMEDIATE", "RELEASE GATE", "REGRESSION AUDIT"]


def make_mapping(controls, legacy, expansion):
    result = []
    columns = ["id", "origin", "requirement", "owner", "scope", "artifact", "verification", "status", "evidence", "limit"]

    def row(identity, origin, requirement, scope, artifact, mapped=True):
        result.append([identity, origin, requirement, "main", scope, artifact,
                       "inventory + separate semantic review/evaluation", "MAPPED" if mapped else "TRACKED",
                       "references/coverage-matrix.md" if scope in {"legacy", "extension"} else "../build/EVAL-RESULTS.md",
                       "Mapping alone is not behavioral verification"])

    sections = set()
    for path in sorted((ROOT / "original").glob("[0-2][0-9]-*.md")):
        for match in re.finditer(r"^## (\d+)\. (.+)$", load(path), re.M):
            section = int(match[1])
            require(1 <= section <= 28 and section not in sections, f"Invalid section: {section}")
            sections.add(section)
            row(f"SEC-{section:02}", f"original/{path.name} §{section}", match[2], "section", SECTION_DESTINATIONS[section - 1])
    require(sections == set(range(1, 29)), "Missing section")
    table = ["# Coverage matrix", "", "Local control ID mappings. See [control index](controls.md) for semantics. "
             "Each row maps to one or more local controls. This inventory alone does not establish complete semantic or runtime verification.",
             "", "## Legacy items", "", "| Source | Requirement | Controls |", "| --- | --- | --- |"]

    def mapped_controls(ids):
        return ", ".join(f"{identity} ({controls[identity].split('#')[0]})" for identity in ids)

    legacy_text = load(ROOT / "original/06-legacy-security-checklist.md")
    titles = dict(re.findall(r"^(\d\d)\. (.+)$", legacy_text, re.M))
    require(set(titles) == set(legacy), "Legacy titles missing")
    for identity in sorted(legacy):
        names = ", ".join(legacy[identity])
        table.append(f"| {identity} | {titles[identity].strip()} | {names} |")
        row(f"LEG-{identity}", f"original/06-legacy-security-checklist.md {identity}", titles[identity].strip(),
            "legacy", mapped_controls(legacy[identity]))
    table.extend(["", "## Extension domains", "", "| Section | Requirement | Controls |", "| --- | --- | --- |"])
    for section, title in re.findall(r"^### (8\.\d+)\. (.+)$", load(ROOT / "original/07-expanded-security-domains.md"), re.M):
        ids = expansion[f"X{section}"]
        table.append(f"| {section} | {title} | {', '.join(ids)} |")
        row(f"EXT-{section[2:].zfill(2)}", f"original/07-expanded-security-domains.md §{section}", title,
            "extension", mapped_controls(ids))
    for i, mode in enumerate(MODE_NAMES, 1):
        require(f"| {mode} |" in load(SKILL / "SKILL.md"), f"Missing mode: {mode}")
        row(f"MODE-{i:02}", "original/04-execution-modes.md", mode, "mode", "SKILL.md")
    stacks = re.findall(r"^### (.+)$", load(ROOT / "original/08-stack-specific-verification.md"), re.M)
    require(len(stacks) == 7 and len(re.findall(r"^## ", load(SKILL / "references/stacks.md"), re.M)) == 7,
            "Stack routing count differs")
    for i, title in enumerate(stacks, 1):
        row(f"STACK-{i:02}", "original/08-stack-specific-verification.md", title, "stack", "references/stacks.md")
    scenarios = re.findall(r"^### Scenario (\d\d)\. (.+)$", load(ROOT / "original/20-evaluation-scenarios.md"), re.M)
    require([i for i, _ in scenarios] == [f"{i:02}" for i in range(1, 21)], "Scenario IDs differ")
    for identity, title in scenarios:
        row(f"EVAL-{identity}", "original/20-evaluation-scenarios.md", title,
            "evaluation", "../build/EVAL-PLAN.md", mapped=False)
    return "\n".join(table) + "\n", columns, result


def verify_structure():
    entry = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    front = re.match(r"\A---\nname: ([a-z\d]+(?:-[a-z\d]+)*)\ndescription: ([^\n]+)\n---\n", entry)
    require(front and front[1] == SKILL.name and len(front[1]) <= 64 and 0 < len(front[2]) <= 1024,
            "Frontmatter fails Agent Skills name/description constraints")
    files = sorted(p for p in SKILL.rglob("*") if p.is_file())
    for path in files:
        require(not path.is_symlink() and path.resolve().is_relative_to(SKILL.resolve()), f"Unsafe path: {path}")
        content = path.read_text(encoding="utf-8")
        require(not content.startswith("\ufeff") and "\x00" not in content, f"Invalid encoding: {path.name}")
        for target in re.findall(r"\]\(([^)\s]+)\)", content):
            if "://" in target or target.startswith("#"):
                continue
            dest = (path.parent / unquote(target.split("#")[0])).resolve()
            require(dest.is_relative_to(SKILL.resolve()) and dest.is_file(), f"Broken link: {path.name}: {target}")
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh-mapping", action="store_true")
    options = parser.parse_args()
    inputs = verify_inputs()
    controls, legacy, expansion = extract_controls()
    matrix, columns, rows = make_mapping(controls, legacy, expansion)
    dest = SKILL / "references/coverage-matrix.md"
    ledger = BUILD / "REQUIREMENTS.csv"
    if options.refresh_mapping:
        dest.write_text(matrix, encoding="utf-8", newline="\n")
        with ledger.open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(columns)
            writer.writerows(rows)
    require(load(dest) == matrix, "Coverage matrix is missing or stale")
    with ledger.open(encoding="utf-8-sig", newline="") as stream:
        require(list(csv.reader(stream)) == [columns, *rows], "Requirements ledger is missing or stale")
    files = verify_structure()
    print(f"PASS: {inputs} input hashes, {len(files)} files, {len(controls)} unique controls, {len(rows)} mapping rows")
    print("Coverage: 28 sections, 58 legacy IDs, 14 extension domains, 7 modes, 7 stacks, 20 evaluation IDs")


if __name__ == "__main__":
    main()
