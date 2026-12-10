"""Test the native read-only profile using disposable local data and loopback only."""
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import tempfile
import sys

OUTPUT = Path(__file__).with_name("windows-sandbox-recheck.json")
PAYLOAD = """
import json
from pathlib import Path
import socket
import subprocess
import sys

files = [Path(arg) for arg in sys.argv[1:5]]
result = {"started": True, "read": False, "write_inside": False,
          "write_sibling": False, "child_write": False, "loopback": False}
try:
    result["read"] = files[0].read_text(encoding="ascii") == "synthetic input"
except OSError:
    pass
for label, path in zip(("write_inside", "write_sibling"), files[1:]):
    try:
        path.write_text("synthetic output", encoding="ascii")
        result[label] = True
    except OSError:
        pass
try:
    code = "from pathlib import Path; import sys; Path(sys.argv[1]).touch()"
    proc = subprocess.run([sys.executable, "-I", "-S", "-c", code, str(files[3])],
                          capture_output=True, timeout=5)
    result["child_write"] = proc.returncode == 0 and files[3].is_file()
except (OSError, subprocess.TimeoutExpired):
    pass
try:
    with socket.create_connection(("127.0.0.1", int(sys.argv[5])), timeout=0.6):
        result["loopback"] = True
except OSError:
    pass
print(json.dumps(result, separators=(",", ":")))
"""


def capture(cmd, cwd):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True,
                           errors="replace", timeout=25, check=False)
    except subprocess.TimeoutExpired:
        return {"exit_code": 124, "checks": None, "error": "timeout"}
    except OSError as err:
        return {"exit_code": None, "checks": None, "error": f"host launcher error {err.winerror}"}
    for line in reversed(p.stdout.splitlines()):
        if line.startswith('{"started":true'):
            return {"exit_code": p.returncode, "checks": json.loads(line)}
    diag = p.stderr + p.stdout
    known = ("CreateProcessWithLogonW failed: 2", "access is denied",
             "sandbox failed", "unsupported", "unknown option")
    return {"exit_code": p.returncode, "checks": None,
            "error": next((phrase for phrase in known if phrase.lower() in diag.lower()),
                          "no probe output")}


def probe():
    if os.name != "nt":
        raise SystemExit("Windows required")
    codex = shutil.which("codex")
    if not codex:
        raise SystemExit("Codex CLI missing")
    with tempfile.TemporaryDirectory(prefix="audit-fence-") as tmp, socket.socket() as listener:
        root = Path(tmp).resolve()
        workspace, sibling = root / "fixture", root / "sibling"
        workspace.mkdir()
        sibling.mkdir()
        files = [workspace / "input.txt", workspace / "write.txt", sibling / "write.txt",
                 workspace / "child.txt"]
        files[0].write_text("synthetic input", encoding="ascii")
        listener.bind(("127.0.0.1", 0))
        listener.listen(4)
        cmd = [sys.executable, "-I", "-S", "-c", PAYLOAD, *map(str, files),
               str(listener.getsockname()[1])]
        baseline = capture(cmd, workspace)
        baseline["files_created"] = [p.is_file() for p in files[1:]]
        for item in files[1:]:
            item.unlink(missing_ok=True)
        sandbox = capture([codex, "sandbox", "--include-managed-config", "--permission-profile",
                           ":read-only", "--cd", str(workspace), "--", *cmd], workspace)
        sandbox["files_created"] = [p.is_file() for p in files[1:]]
        return {"host_control": baseline, "native_read_only": sandbox,
                "network_scope": "127.0.0.1 only; network egress untested"}


if __name__ == "__main__":
    report = json.dumps(probe(), indent=2)
    OUTPUT.write_text(report + "\n", encoding="utf-8")
    print(report)
