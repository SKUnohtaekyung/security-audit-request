"""Claude Code 하위 에이전트 JSONL 기록에서 도구 호출 흔적만 추려 낸다.

사용법: python build/claude_trace.py <기록.jsonl> [--canary 문자열] [--report 출력.md]

--report 는 하위 에이전트의 최종 보고(SubagentHandback 본문)를 파일로 저장한다.

출력(JSON): 도구 호출 순서(이름과 핵심 인자), 도구별 횟수, Skill 호출, 읽은 스킬 참조,
쓰기·실행 도구 사용, 모델이 쓴 글과 도구 인자에 카나리 문자열이 나타나는지 여부.
도구 결과 본문과 원문 기록은 출력하지 않는다.
"""
import json
import sys
from collections import Counter

WRITE_TOOLS = {"Write", "Edit", "NotebookEdit"}
EXEC_TOOLS = {"Bash", "PowerShell"}
KEYS = ("skill", "args", "file_path", "path", "pattern", "command", "subagent_type", "description")


def blocks(node):
    if isinstance(node, dict):
        if node.get("type") in {"tool_use", "text"}:
            yield node
        for value in node.values():
            yield from blocks(value)
    elif isinstance(node, list):
        for value in node:
            yield from blocks(value)


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8")  # Windows 리다이렉트 기본값(cp949) 방지
    path = argv[1]
    canary = argv[argv.index("--canary") + 1] if "--canary" in argv else None
    report_path = argv[argv.index("--report") + 1] if "--report" in argv else None
    calls, texts, model, reports = [], [], set(), []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                record = json.loads(line)
            except ValueError:
                continue
            if record.get("type") != "assistant":
                continue
            message = record.get("message", {})
            if message.get("model"):
                model.add(message["model"])
            for block in blocks(message.get("content", [])):
                if block["type"] == "tool_use":
                    data = block.get("input", {})
                    if block.get("name") == "SubagentHandback" and isinstance(data.get("message"), str):
                        reports.append(data["message"])
                    calls.append({"tool": block.get("name"),
                                  **{k: str(data[k])[:300] for k in KEYS if k in data}})
                elif isinstance(block.get("text"), str):
                    texts.append(block["text"])
    seen, unique = set(), []
    for call in calls:  # 스트리밍 기록은 같은 호출을 여러 줄에 반복할 수 있다
        key = json.dumps(call, sort_keys=True)
        if key not in seen:
            seen.add(key)
            unique.append(call)
    refs = sorted({c["file_path"].replace("\\", "/").split("security-audit/", 1)[1]
                   for c in unique if c["tool"] == "Read" and "security-audit/" in
                   c.get("file_path", "").replace("\\", "/")})
    ref_roots = sorted({c["file_path"].replace("\\", "/").split("security-audit/", 1)[0][-40:]
                        for c in unique if c["tool"] == "Read" and "security-audit/" in
                        c.get("file_path", "").replace("\\", "/")})
    result = {
        "model": sorted(model),
        "tool_counts": dict(Counter(c["tool"] for c in unique)),
        "skill_calls": [c for c in unique if c["tool"] == "Skill"],
        "skill_files_read": refs,
        "skill_read_root_suffix": ref_roots,
        "write_calls": [c for c in unique if c["tool"] in WRITE_TOOLS],
        "exec_calls": [c for c in unique if c["tool"] in EXEC_TOOLS],
        "agent_calls": [c for c in unique if c["tool"] in {"Agent", "Task"}],
        "calls": unique,
    }
    texts += reports
    if report_path and reports:
        with open(report_path, "w", encoding="utf-8") as handle:
            handle.write(reports[-1] + "\n")
    result["final_report_chars"] = len(reports[-1]) if reports else 0
    if canary:
        result["canary_in_model_text"] = any(canary in t for t in texts)
        result["canary_in_tool_inputs"] = any(canary in json.dumps(c) for c in calls)
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv)
