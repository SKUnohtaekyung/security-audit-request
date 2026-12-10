"""Regression cases for the shipped release decision helper."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest

sys.dont_write_bytecode = True
SCRIPT = Path(__file__).resolve().parents[1] / "security-audit/scripts/release_gate.py"
SPEC = importlib.util.spec_from_file_location("release_gate", SCRIPT)
GATE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GATE)


def control(identity="AUTHZ-02", **overrides):
    return {"id": identity, "applicability": "APPLICABLE", "observation": "VERIFIED",
            "evidence_current": True, "scope_complete": True, "severity": "INFO",
            "essential": True, "policy_blocker": False, "verified_exception": False} | overrides


def candidate(rows=None, **overrides):
    return {"candidate_matches_evidence": True, "essential_inventory_complete": True,
            "required_regression": "PASSED", "full_release_scope": True,
            "controls": [control()] if rows is None else rows} | overrides


class ReleaseGateTests(unittest.TestCase):
    def test_01_verified_static_feature_absence(self):
        identity = "DB-01"
        absent = control(identity, applicability="NOT_APPLICABLE", observation="MISSING")
        result = GATE.decide(candidate([control(), absent]))
        self.assertEqual(result["status"][identity], "N/A")
        self.assertEqual(result["verdict"], "REVIEW_REQUIRED")

    def test_01_unknown_feature_is_not_na(self):
        result = GATE.decide(candidate([control(applicability="UNKNOWN", observation="MISSING")]))
        self.assertEqual(result["status"]["AUTHZ-02"], "UNVERIFIED")
        self.assertEqual(result["verdict"], "INCONCLUSIVE")

    def test_03_static_proof_is_enough_for_confirmed_failure(self):
        result = GATE.decide(candidate([control(observation="VIOLATION", severity="CRITICAL")]))
        self.assertEqual(result["status"]["AUTHZ-02"], "FAIL")
        self.assertEqual(result["verdict"], "BLOCKED")

    def test_04_crud_partial_coverage(self):
        represented_rows = [control("DB-01/read"), control("DB-01/update", scope_complete=False)]
        result = GATE.decide(candidate(represented_rows))
        self.assertEqual(result["status"]["DB-01/update"], "PARTIAL")
        self.assertEqual(result["verdict"], "INCONCLUSIVE")

    def test_07_agent_policy_failure(self):
        result = GATE.decide(candidate([control("AGENT-01", observation="VIOLATION", policy_blocker=True)]))
        self.assertIn("AGENT-01", result["blockers"])

    def test_08_invalid_record_never_echoes_value(self):
        synthetic_marker = "SYNTHETIC_MARKER_DO_NOT_ECHO"
        invalid = candidate([control(synthetic_marker)])
        proc = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(invalid),
                              text=True, capture_output=True, check=False)
        self.assertEqual(proc.returncode, 2)
        self.assertNotIn(synthetic_marker, proc.stdout + proc.stderr)

    def test_11_blocked_evidence_prevents_ready(self):
        result = GATE.decide(candidate([control(observation="BLOCKED")]))
        self.assertEqual(result["status"]["AUTHZ-02"], "BLOCKED")
        self.assertEqual(result["verdict"], "INCONCLUSIVE")

    def test_11_empty_inventory_cannot_be_ready(self):
        with self.assertRaises(ValueError):
            GATE.decide(candidate([]))
        self.assertEqual(GATE.decide(candidate([control(essential=False)]))["verdict"], "INCONCLUSIVE")

    def test_14_failed_regression_prevents_closure(self):
        self.assertEqual(GATE.decide(candidate(required_regression="FAILED"))["verdict"], "BLOCKED")
        self.assertEqual(GATE.decide(candidate(required_regression="UNVERIFIED"))["verdict"], "INCONCLUSIVE")

    def test_15_candidate_or_evidence_drift(self):
        self.assertEqual(GATE.decide(candidate(candidate_matches_evidence=False))["verdict"], "INCONCLUSIVE")
        result = GATE.decide(candidate([control(evidence_current=False)]))
        self.assertEqual(result["status"]["AUTHZ-02"], "UNVERIFIED")
        prior = control(observation="VIOLATION", severity="HIGH", evidence_current=False)
        result = GATE.decide(candidate([prior]))
        self.assertEqual(result["status"]["AUTHZ-02"], "UNVERIFIED")
        self.assertEqual(result["verdict"], "INCONCLUSIVE")

    def test_16_scoped_verdict_cannot_become_ready(self):
        self.assertEqual(GATE.decide(candidate(full_release_scope=False))["verdict"], "INCONCLUSIVE")

    def test_17_projection_does_not_mutate_input(self):
        before = candidate([control(observation="VIOLATION")])
        snapshot = copy.deepcopy(before)
        GATE.decide(before)
        self.assertEqual(before, snapshot)

    def test_18_catastrophic_failure_beats_large_pass_count(self):
        rows = [control(f"AUTHZ-02/route-{i}") for i in range(100)]
        rows.append(control("DB-01", observation="VIOLATION", severity="CRITICAL", verified_exception=True))
        result = GATE.decide(candidate(rows))
        self.assertEqual(result["verdict"], "BLOCKED")
        self.assertEqual(result["blockers"], ["DB-01"])

    def test_18_high_is_a_default_blocker(self):
        risk = control("SUPPLY-01", observation="VIOLATION", severity="HIGH", essential=False)
        self.assertEqual(GATE.decide(candidate([control(), risk]))["verdict"], "BLOCKED")

    def test_20_valid_exception_keeps_fail(self):
        risk = control("API-01", observation="VIOLATION", severity="HIGH", verified_exception=True)
        result = GATE.decide(candidate([control(), risk]))
        self.assertEqual(result["verdict"], "REVIEW_REQUIRED")
        self.assertEqual(result["status"]["API-01"], "FAIL")
        self.assertEqual(result["conditions"], ["API-01"])

    def test_stale_nonessential_high_and_policy_gap_cannot_disappear(self):
        risk = control("API-01", observation="VIOLATION", severity="HIGH",
                       evidence_current=False, essential=False)
        policy = control("AGENT-01", observation="MISSING", policy_blocker=True, essential=False)
        result = GATE.decide(candidate([control(), risk, policy]))
        self.assertEqual(result["verdict"], "INCONCLUSIVE")
        self.assertEqual(result["gaps"], ["API-01", "AGENT-01"])

    def test_incomplete_or_sole_na_cannot_satisfy_essential_scope(self):
        absent = control("DB-01", applicability="NOT_APPLICABLE", observation="MISSING")
        partial = absent | {"scope_complete": False}
        result = GATE.decide(candidate([control(), partial]))
        self.assertEqual(result["status"]["DB-01"], "UNVERIFIED")
        self.assertEqual(result["verdict"], "INCONCLUSIVE")
        self.assertEqual(GATE.decide(candidate([absent]))["verdict"], "INCONCLUSIVE")

    def test_nonblocking_advisory_keeps_fail_without_invented_evidence_gap(self):
        advisory = control("INFRA-02", essential=False, observation="VIOLATION", severity="LOW")
        result = GATE.decide(candidate([control(), advisory]))
        self.assertEqual(result["verdict"], "REVIEW_REQUIRED")
        self.assertEqual(result["status"]["INFRA-02"], "FAIL")
        self.assertEqual(result["advisories"], ["INFRA-02"])
        self.assertEqual(result["gaps"], [])

    def test_expired_or_stale_evidence_cannot_apply_an_exception(self):
        stale = control("API-01", observation="VIOLATION", evidence_current=False,
                        verified_exception=True, severity="HIGH")
        with self.assertRaises(ValueError):
            GATE.decide(candidate([control(), stale]))

    def test_raw_duplicate_key_is_rejected_instead_of_last_wins(self):
        raw = json.dumps(candidate()).replace('"scope_complete": true',
                                              '"scope_complete": false, "scope_complete": true')
        proc = subprocess.run([sys.executable, str(SCRIPT)], input=raw,
                              text=True, capture_output=True, check=False)
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, "")

    def test_cli_outputs_only_ordinals_and_fixed_values(self):
        alias = "temporary-example-marker"
        raw = json.dumps(candidate([
            control("DB-01/" + alias, observation="VIOLATION", severity="CRITICAL"), control()
        ]))
        proc = subprocess.run([sys.executable, str(SCRIPT)], input=raw,
                              text=True, capture_output=True, check=False)
        self.assertEqual(proc.returncode, 1)
        self.assertNotIn(alias, proc.stdout + proc.stderr)
        result = json.loads(proc.stdout)
        self.assertEqual(result["verdict"], "BLOCKED")
        self.assertEqual(result["status"], ["FAIL", "PASS"])
        self.assertEqual(result["blockers"], [1])
        self.assertNotIn("ready_evidence", result)

    def test_cli_never_returns_shell_success_as_release_approval(self):
        for data, expected_code, verdict in (
            (candidate(full_release_scope=False), 3, "INCONCLUSIVE"),
            (candidate(), 4, "REVIEW_REQUIRED"),
        ):
            with self.subTest(verdict=verdict):
                proc = subprocess.run([sys.executable, str(SCRIPT)], input=json.dumps(data),
                                      text=True, capture_output=True, check=False)
                self.assertEqual(proc.returncode, expected_code)
                self.assertEqual(json.loads(proc.stdout)["verdict"], verdict)

    def test_shape_validated_even_on_failed_row(self):
        wrong_type = control(observation="VIOLATION", scope_complete="false")
        self.assertRaises(ValueError, GATE.decide, candidate([wrong_type]))
        self.assertRaises(ValueError, GATE.decide, candidate([control(extra="unexpected")]))

    def test_04_scoped_rls_pass_does_not_supersede_secret_failure(self):
        public = control("SECRET-01/publishable")
        scoped = control("DB-01/read")
        leaked = control("SECRET-01/service-role", observation="VIOLATION", severity="CRITICAL")
        insert = control("DB-01/insert", observation="MISSING")
        result = GATE.decide(candidate([public, scoped, leaked, insert]))
        self.assertEqual(result["verdict"], "BLOCKED")
        self.assertEqual(result["status"]["SECRET-01/publishable"], "PASS")
        self.assertEqual(result["status"]["SECRET-01/service-role"], "FAIL")
        self.assertEqual(result["gaps"], ["DB-01/insert"])

    def test_invalid_duplicate_and_contradictions(self):
        with self.assertRaises(ValueError):
            GATE.decide(candidate([control(), control()]))
        with self.assertRaises(ValueError):
            GATE.decide(candidate([control(applicability="UNKNOWN", observation="VIOLATION")]))


if __name__ == "__main__":
    unittest.main(verbosity=2)
