"""Verify the actual Codex CLI discovery API with a disposable project copy."""
import json
from pathlib import Path
import queue
import shutil
import subprocess
import tempfile
import threading

ROOT = Path(__file__).resolve().parents[1]


def discovery():
    exe = shutil.which("codex")
    if not exe:
        raise SystemExit("Codex CLI missing")
    with tempfile.TemporaryDirectory(prefix="security-audit-discovery-") as folder:
        isolated = Path(folder)
        target = isolated / ".agents/skills/security-audit"
        shutil.copytree(ROOT / "security-audit", target)
        cmd = [exe, "-c", "features.apps=false", "-c", "features.plugins=false",
               "app-server", "--stdio"]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, text=True, encoding="utf-8") as proc:
            inbox = queue.Queue()

            def receive():
                for line in proc.stdout:
                    try:
                        inbox.put(json.loads(line))
                    except ValueError:
                        continue

            threading.Thread(target=receive, daemon=True).start()

            def send(request):
                proc.stdin.write(json.dumps(request) + "\n")
                proc.stdin.flush()

            def response(identity):
                while True:
                    try:
                        message = inbox.get(timeout=15)
                    except queue.Empty as error:
                        raise RuntimeError("App-server response timeout") from error
                    if message.get("id") == identity:
                        return message

            try:
                send({"id": 1, "method": "initialize",
                      "params": {"clientInfo": {"name": "security-audit-validation",
                                               "title": "Security Audit validation", "version": "1.0.0"}}})
                init = response(1)
                if "error" in init:
                    raise RuntimeError("App-server rejected initialization")
                send({"method": "initialized"})
                send({"id": 2, "method": "skills/list", "params": {
                    "cwds": [str(isolated), str(ROOT)], "forceReload": True}})
                result = response(2)
                if "error" in result:
                    raise RuntimeError("App-server rejected skills/list")
                findings = []
                for entry in result["result"]["data"]:
                    matches = [skill for skill in entry["skills"] if skill["name"] == "security-audit"]
                    scope = "isolated" if Path(entry["cwd"]).resolve() == isolated.resolve() else "workspace"
                    findings.append({"root": scope, "matches": len(matches), "errors": len(entry["errors"]),
                                     "enabled": [skill.get("enabled") for skill in matches],
                                     "scope": [skill.get("scope") for skill in matches],
                                     "from_fixture": any(
                                         Path(skill.get("path", "")).resolve() == (target / "SKILL.md").resolve()
                                         for skill in matches)})
                return findings
            finally:
                proc.terminate()


if __name__ == "__main__":
    findings = discovery()
    print(json.dumps(findings, indent=2))
    (ROOT / "build/discovery.json").write_text(json.dumps(findings, indent=2) + "\n", encoding="utf-8")
    if not any(row["root"] == "isolated" and row["matches"] == 1 and row["from_fixture"]
               and row["enabled"] == [True] for row in findings):
        raise SystemExit("Skill not discovered as expected")
