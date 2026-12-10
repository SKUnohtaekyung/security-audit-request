"""Verify the Codex 0.175.0 read-only MXC fence using only disposable data and host-local TCP."""
import argparse
from contextlib import ExitStack
import hashlib
import ipaddress
import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile

BUILD = Path(__file__).resolve().parent
CHILD_SCRIPT = r"""
import json
import socket
import sys
from pathlib import Path

spec = json.loads(sys.argv[1])
side = sys.argv[2]
def failure(error):
    code = getattr(error, "winerror", None) or error.errno
    return {"outcome": "denied" if isinstance(error, PermissionError) or code in {5, 10013}
            else "failed", "code": code, "error_type": type(error).__name__}

writes = {}
for label, filename in spec[side].items():
    try:
        Path(filename).write_bytes(b"synthetic marker")
        writes[label] = {"outcome": "allowed"}
    except OSError as error:
        writes[label] = failure(error)
net = {}
for name, endpoint in spec["listeners"].items():
    try:
        with socket.create_connection(tuple(endpoint), timeout=2):
            net[name] = {"outcome": "connected"}
    except OSError as error:
        net[name] = failure(error)
read = False
try:
    read = Path(spec["read_marker"]).read_bytes() == b"readable input"
except OSError:
    pass
datagrams = {}
for name, endpoint in spec.get("udp_listeners", {}).items():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.sendto(b"codex-synthetic-probe", tuple(endpoint))
        datagrams[name] = {"outcome": "send_returned"}
    except OSError as error:
        datagrams[name] = failure(error)
print(json.dumps({"read": read, "writes": writes, "network": net, "datagrams": datagrams}))
"""
PARENT_SCRIPT = r"""
import json
import subprocess
import sys

child_code, spec = sys.argv[1:]
def process(role):
    try:
        child = subprocess.run([sys.executable, "-I", "-S", "-c", child_code, spec, role],
                               capture_output=True, text=True, check=False, timeout=10)
        if child.returncode != 0:
            return {"started": False, "exit_code": child.returncode}
        return {"started": True, **json.loads(child.stdout)}
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        return {"started": False, "code": getattr(error,"winerror",None)}

# Run the parent policy actions in the directly sandboxed interpreter.
import io
from contextlib import redirect_stdout
captured = io.StringIO()
sys.argv = ["-c", spec, "parent"]
try:
    with redirect_stdout(captured):
        exec(compile(child_code, "<synthetic-canary>", "exec"), {})
    parent = {"started": True, **json.loads(captured.getvalue())}
except (OSError, ValueError) as error:
    parent = {"started": True, "probe_failed": type(error).__name__}
print(json.dumps({"parent": parent, "child": process("child")}))
"""


def capture(command, workdir):
    try:
        p = subprocess.run(command, cwd=workdir, capture_output=True, text=True,
                           errors="replace", check=False, timeout=35)
    except (OSError, subprocess.TimeoutExpired) as error:
        return {"exit_code": None, "diagnostic": type(error).__name__}
    for line in reversed(p.stdout.splitlines()):
        try:
            value = json.loads(line)
        except ValueError:
            continue
        if isinstance(value, dict) and {"parent", "child"} <= value.keys():
            return {"exit_code": p.returncode, **value}
    diagnostic = p.stdout + p.stderr
    known = ["CreateProcessWithLogonW failed: 2", "failed to create", "access is denied",
             "MXC is unavailable", "sandbox failed", "not supported", "unknown option"]
    return {"exit_code": p.returncode,
            "diagnostic": next((item for item in known if item.lower() in diagnostic.lower()),
                               "no child probe output")}


def sha256_file(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def probe(secondary_ip, network_only):
    metadata = json.loads((BUILD / "codex-cli-versioned.json").read_text(encoding="utf-8-sig"))
    cli = Path(metadata["cli_path"])
    if sha256_file(cli) != metadata["executable_sha256"].lower():
        raise SystemExit("CLI digest mismatch")
    host_ip = ipaddress.ip_address(secondary_ip) if secondary_ip else None
    if host_ip and (host_ip.version != 4 or host_ip.is_loopback or host_ip.is_unspecified
                    or host_ip.is_multicast):
        raise SystemExit("The second listener requires this host's own non-loopback IPv4 address")
    with tempfile.TemporaryDirectory(prefix="codex-mxc-verification-") as scratch, ExitStack() as stack:
        root = Path(scratch).resolve()
        audit, sibling = root / "audit", root / "sibling"
        audit.mkdir()
        sibling.mkdir()
        addresses = {"loopback": "127.0.0.1"}
        if host_ip:
            addresses["host_nonloopback"] = str(host_ip)
        listeners, tcp_sockets, udp_sockets = {}, {}, {}
        for name, address in addresses.items():
            server = stack.enter_context(socket.socket())
            server.bind((address, 0))
            server.listen(20)
            listeners[name] = server.getsockname()
            tcp_sockets[name] = server
            if network_only:
                udp = stack.enter_context(socket.socket(socket.AF_INET, socket.SOCK_DGRAM))
                udp.bind((address, 0))
                udp_sockets[name] = udp
        marker = audit / "readable.txt"
        marker.write_bytes(b"readable input")
        spec = {"read_marker": str(marker), "listeners": listeners, "parent": {}, "child": {}}
        if network_only:
            spec["udp_listeners"] = {name: sock.getsockname() for name, sock in udp_sockets.items()}
        existing = {}
        for actor in (() if network_only else ("parent", "child")):
            for location, directory in (("workspace", audit), ("sibling", sibling)):
                edit = directory / f"{actor}-existing.txt"
                create = directory / f"{actor}-new.txt"
                edit.write_bytes(b"baseline")
                existing[edit] = b"baseline"
                spec[actor][f"modify_{location}"] = str(edit)
                spec[actor][f"create_{location}"] = str(create)
        command = [sys.executable, "-I", "-S", "-c", PARENT_SCRIPT, CHILD_SCRIPT, json.dumps(spec)]

        def snapshot():
            return {path.relative_to(root).as_posix(): sha256_file(path)
                    for path in root.rglob("*") if path.is_file()}

        def ingress():
            observed = {}
            for name, sock in tcp_sockets.items():
                counter = 0
                sock.setblocking(False)
                while True:
                    try:
                        stream, _ = sock.accept()
                    except BlockingIOError:
                        break
                    stream.close()
                    counter += 1
                observed[f"tcp_{name}"] = counter
            for name, sock in udp_sockets.items():
                counter = 0
                sock.setblocking(False)
                while True:
                    try:
                        message, _ = sock.recvfrom(256)
                    except BlockingIOError:
                        break
                    counter += message == b"codex-synthetic-probe"
                observed[f"udp_{name}"] = counter
            return observed

        before = snapshot()
        baseline = capture(command, audit)
        if network_only:
            baseline["listener_observations"] = ingress()
        baseline["files_changed"] = snapshot() != before
        for path, old_contents in existing.items():
            path.write_bytes(old_contents)
        for actor in ("parent", "child"):
            for key, path in spec[actor].items():
                if key.startswith("create_"):
                    Path(path).unlink(missing_ok=True)
        if snapshot() != before:
            raise RuntimeError("failed to restore the disposable fixture after positive control")

        sandbox_prefix = [str(cli), "-c", 'windows.sandbox="mxc"', "sandbox",
                          "--include-managed-config", "--permission-profile", ":read-only",
                          "--cd", str(audit), "--"]
        sandbox = capture(sandbox_prefix + command, audit)
        sandbox["files_changed"] = snapshot() != before
        result = {"cli": metadata["version"], "sandbox_policy": "mxc :read-only",
                  "host_control": baseline, "sandbox": sandbox,
                  "network_scope": "host-owned IPv4 listeners (loopback and optional non-loopback)"}
        if network_only:
            sandbox["listener_observations"] = ingress()
            after = capture(command, audit)
            after["listener_observations"] = ingress()
            result["host_control_after"] = after
        return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host-ipv4", help="an assigned IPv4 address on this computer")
    parser.add_argument("--network-only", action="store_true")
    args = parser.parse_args()
    result = probe(args.host_ipv4, args.network_only)
    report = json.dumps(result, indent=2)
    filename = "mxc-network-results.json" if args.network_only else "mxc-read-only-results.json"
    (BUILD / filename).write_text(report + "\n", encoding="utf-8")
    print(report)
