"""Triage reviewed audit observations. Final release approval requires evidence review."""
import json
import re
import sys

CANDIDATE_FIELDS = {"candidate_matches_evidence", "essential_inventory_complete",
                    "required_regression", "full_release_scope", "controls"}
CONTROL_FIELDS = {"id", "applicability", "observation", "evidence_current",
                  "scope_complete", "severity", "essential", "policy_blocker",
                  "verified_exception"}
CONTROL_ID = re.compile(r"[A-Z]{2,12}-[0-9]{2,3}(?:/[a-z0-9_-]{1,40})?")


def exact_fields(record, expected):
    if not isinstance(record, dict) or record.keys() != expected:
        raise ValueError("invalid summary fields")


def read_flag(record, field):
    value = record[field]
    if type(value) is not bool:
        raise ValueError("expected boolean")
    return value


def verification(row):
    applicability = row["applicability"]
    finding = row["observation"]
    current = read_flag(row, "evidence_current")
    complete = read_flag(row, "scope_complete")
    if applicability not in {"APPLICABLE", "NOT_APPLICABLE", "UNKNOWN"}:
        raise ValueError("invalid applicability")
    if finding not in {"VIOLATION", "VERIFIED", "PARTIAL", "MISSING", "BLOCKED"}:
        raise ValueError("invalid observation")
    if applicability == "NOT_APPLICABLE":
        if finding != "MISSING":
            raise ValueError("inapplicable control has an observation")
        return "N/A" if current and complete else "UNVERIFIED"
    if applicability == "UNKNOWN":
        if finding not in {"MISSING", "BLOCKED"}:
            raise ValueError("unknown applicability has a conclusive observation")
        return "UNVERIFIED"
    if not current:
        return "UNVERIFIED"
    if finding == "VIOLATION":
        return "FAIL"
    if finding == "VERIFIED":
        return "PASS" if complete else "PARTIAL"
    return "UNVERIFIED" if finding == "MISSING" else finding


def decide(candidate):
    exact_fields(candidate, CANDIDATE_FIELDS)
    same_build = read_flag(candidate, "candidate_matches_evidence")
    coverage_complete = read_flag(candidate, "essential_inventory_complete")
    full_scope = read_flag(candidate, "full_release_scope")
    regression = candidate["required_regression"]
    if regression not in {"PASSED", "FAILED", "UNVERIFIED", "NOT_REQUIRED"}:
        raise ValueError("invalid regression state")
    rows = candidate["controls"]
    if not isinstance(rows, list) or not rows:
        raise ValueError("controls must be a nonempty list")
    blockers, gaps, conditions, advisories, statuses = [], [], [], [], {}
    has_verified_essential = False
    for row in rows:
        exact_fields(row, CONTROL_FIELDS)
        identity = row["id"]
        if not CONTROL_ID.fullmatch(identity) or identity in statuses:
            raise ValueError("invalid or duplicate control ID")
        severity = row["severity"]
        if severity not in {"CRITICAL", "HIGH", "MEDIUM", "LOW", "INFO"}:
            raise ValueError("invalid severity")
        essential = read_flag(row, "essential")
        policy_blocker = read_flag(row, "policy_blocker")
        exception = read_flag(row, "verified_exception")
        status = verification(row)
        statuses[identity] = status
        has_verified_essential |= essential and status == "PASS"
        blocker = essential or policy_blocker or severity in {"CRITICAL", "HIGH"}
        if exception and status != "FAIL":
            raise ValueError("exception requires a current violation")
        if status == "FAIL":
            if severity == "CRITICAL" or (blocker and not exception):
                blockers.append(identity)
            elif exception:
                conditions.append(identity)
            else:
                advisories.append(identity)
        elif blocker and status not in {"PASS", "N/A"}:
            gaps.append(identity)

    unmet = []
    if not same_build:
        unmet.append("candidate_binding")
    if not coverage_complete or not has_verified_essential:
        unmet.append("essential_inventory")
    if not full_scope:
        unmet.append("release_scope")
    if regression == "UNVERIFIED":
        unmet.append("required_regression")
    if blockers or regression == "FAILED":
        verdict = "BLOCKED"
    elif gaps or unmet:
        verdict = "INCONCLUSIVE"
    else:
        verdict = "REVIEW_REQUIRED"
    return {"verdict": verdict, "status": statuses, "blockers": blockers, "gaps": gaps,
            "conditions": conditions, "advisories": advisories, "unmet": unmet,
            "required_regression": regression}


def unique_fields(pairs):
    result = {}
    for name, value in pairs:
        if name in result:
            raise ValueError("duplicate JSON field")
        result[name] = value
    return result


def output_by_row(result):
    """Emit only fixed labels and one-based row numbers, even for valid input."""
    statuses = result["status"]
    positions = {identity: i for i, identity in enumerate(statuses, start=1)}
    return {
        "verdict": result["verdict"],
        "status": list(statuses.values()),
        **{name: [positions[identity] for identity in result[name]]
           for name in ("blockers", "gaps", "conditions", "advisories")},
        "unmet": result["unmet"],
        "required_regression": result["required_regression"],
    }


def main():
    try:
        raw = sys.stdin.buffer.read(1024 * 1024 + 1)
        if len(raw) > 1024 * 1024:
            raise ValueError("audit summary exceeds input limit")
        result = decide(json.loads(raw, object_pairs_hook=unique_fields))
    except (KeyError, TypeError, ValueError, RecursionError):
        print("Invalid audit summary", file=sys.stderr)
        return 2
    print(json.dumps(output_by_row(result), sort_keys=True))
    return {"BLOCKED": 1, "INCONCLUSIVE": 3, "REVIEW_REQUIRED": 4}[result["verdict"]]


if __name__ == "__main__":
    raise SystemExit(main())
