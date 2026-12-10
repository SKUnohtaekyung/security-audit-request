"""정본 security-audit/ 를 Claude Code 프로젝트 설치 사본과 맞추고 대조한다.

사용법:
  python build/claude_install.py check   설치 사본 == 정본 + Claude Code 전용 한 줄인지 확인 (불일치 시 종료 1)
  python build/claude_install.py sync    정본을 설치 사본으로 복사하고 전용 한 줄을 넣는다

Claude Code 전용 조정은 SKILL.md frontmatter의 `when_to_use` 한 줄뿐이다. 문구의 원본은
정본 README.md의 yaml 코드 블록이다. 다른 호스트의 frontmatter 규격에는 이 필드가 없으므로
정본 SKILL.md에는 넣지 않는다. 나머지 16개 파일은 정본과 바이트 단위로 같아야 한다.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "security-audit"
TARGET = ROOT / ".claude" / "skills" / "security-audit"


def files(root):
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file())


def overlay_line():
    lines = [line for line in (SOURCE / "README.md").read_text(encoding="utf-8").splitlines()
             if line.startswith("when_to_use: ")]
    if len(lines) != 1:
        raise SystemExit("README.md에서 when_to_use 줄을 정확히 하나 찾지 못함")
    return lines[0]


def expected(rel):
    data = (SOURCE / rel).read_bytes()
    if rel != "SKILL.md":
        return data
    lines = data.decode("utf-8").split("\n")
    index = next(i for i, line in enumerate(lines) if line.startswith("description: "))
    if lines[0] != "---" or lines[index + 1] != "---":
        raise SystemExit("SKILL.md frontmatter 구조가 예상과 다름")
    lines.insert(index + 1, overlay_line())
    return "\n".join(lines).encode("utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main(argv):
    mode = argv[1] if len(argv) > 1 else ""
    if mode not in {"check", "sync"}:
        raise SystemExit(__doc__)
    source_files = files(SOURCE)
    if mode == "sync":
        extra = sorted(set(files(TARGET)) - set(source_files)) if TARGET.exists() else []
        if extra:
            raise SystemExit(f"설치 사본에만 있는 파일이 있어 중단: {extra}")
        for rel in source_files:
            path = TARGET / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(expected(rel))
    target_files = files(TARGET)
    mismatched = [rel for rel in source_files
                  if rel not in target_files or (TARGET / rel).read_bytes() != expected(rel)]
    report = {
        "relative_path": ".claude/skills/security-audit",
        "source_files": len(source_files),
        "installed_files": len(target_files),
        "only_in_installed": sorted(set(target_files) - set(source_files)),
        "mismatched": mismatched,
        "identical_to_source": sum((TARGET / rel).read_bytes() == (SOURCE / rel).read_bytes()
                                   for rel in source_files if rel in target_files),
        "claude_only_overlay": "SKILL.md frontmatter when_to_use (README.md의 yaml 블록과 동일)",
        "source_skill_sha256": digest((SOURCE / "SKILL.md").read_bytes()),
        "installed_skill_sha256": digest((TARGET / "SKILL.md").read_bytes()),
    }
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 1 if mismatched or report["only_in_installed"] else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main(sys.argv))
