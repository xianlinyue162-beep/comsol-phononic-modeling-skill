from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import create_stage_contract as creator  # noqa: E402
import validate_stage_contract as validator  # noqa: E402


def load_template() -> dict:
    with (ROOT / "assets" / "stage-contract.template.json").open(
        "r", encoding="utf-8"
    ) as handle:
        return json.load(handle)


class StageContractToolsTest(unittest.TestCase):
    def test_fail_closed_template_is_valid(self) -> None:
        data = load_template()
        errors, _ = validator.validate_contract(data, ROOT / "contract.json")
        self.assertEqual([], errors)

    def test_saved_model_requires_build_and_permission(self) -> None:
        data = load_template()
        data["execution"]["model_saved"] = True
        errors, _ = validator.validate_contract(data, ROOT / "contract.json")
        self.assertTrue(any("execution.model_saved=true requires" in item for item in errors))

    def test_dynamic_lzt_claim_fails_without_native_fe_chain(self) -> None:
        data = load_template()
        data["claims"]["dynamic_lzt_proven"] = True
        errors, _ = validator.validate_contract(data, ROOT / "contract.json")
        self.assertTrue(
            any("native_fe_projection_completed=true" in item for item in errors)
        )
        self.assertTrue(any("strict_projector_completed=true" in item for item in errors))

    def test_cudss_requires_same_mesh_memory_gate(self) -> None:
        data = load_template()
        data["execution"]["backend_actual"] = "cudss"
        errors, _ = validator.validate_contract(data, ROOT / "contract.json")
        self.assertTrue(any("completed cuDSS probe" in item for item in errors))
        self.assertTrue(any("mesh_signature_match=true" in item for item in errors))

    def test_final_acceptance_requires_hash_reopen_and_no_blockers(self) -> None:
        data = load_template()
        data["claims"]["final_acceptance"] = True
        data["decision"]["status"] = "FINALLY_ACCEPTED"
        data["blockers"] = ["projection missing"]
        errors, _ = validator.validate_contract(data, ROOT / "contract.json")
        self.assertTrue(any("acceptance_manifest_sha256" in item for item in errors))
        self.assertTrue(any("empty blockers" in item for item in errors))
        self.assertTrue(any("final_reopen_verified=true" in item for item in errors))

    def test_invalid_artifact_cannot_support_claim(self) -> None:
        data = load_template()
        data["artifacts"] = [
            {
                "role": "projection",
                "path": "projection.csv",
                "sha256": None,
                "status": "invalid",
                "used_for_claim": True,
            }
        ]
        errors, _ = validator.validate_contract(data, ROOT / "contract.json")
        self.assertTrue(any("invalid but used_for_claim=true" in item for item in errors))

    def test_geometry_only_delivery_can_be_finally_accepted(self) -> None:
        data = load_template()
        data["permissions"].update(
            {
                "model_build": True,
                "model_save": True,
                "final_acceptance": True,
            }
        )
        data["execution"].update(
            {
                "model_built": True,
                "geometry_guard_pass": True,
                "model_saved": True,
                "final_model_saved": True,
                "final_reopen_verified": True,
            }
        )
        data["claims"]["geometry_ready"] = True
        data["claims"]["final_acceptance"] = True
        data["decision"].update(
            {
                "status": "FINALLY_ACCEPTED",
                "validation_pass": True,
                "acceptance_manifest_sha256": "A" * 64,
            }
        )
        errors, _ = validator.validate_contract(data, ROOT / "contract.json")
        self.assertEqual([], errors)

    def test_check_files_verifies_hash(self) -> None:
        data = load_template()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            artifact = root / "evidence.txt"
            artifact.write_text("evidence\n", encoding="utf-8")
            digest = hashlib.sha256(artifact.read_bytes()).hexdigest().upper()
            data["artifacts"] = [
                {
                    "role": "evidence",
                    "path": artifact.name,
                    "size_bytes": artifact.stat().st_size,
                    "sha256": digest,
                    "status": "valid",
                    "used_for_claim": True,
                }
            ]
            errors, _ = validator.validate_contract(
                data, root / "contract.json", check_files=True
            )
            self.assertEqual([], errors)

    def test_creator_populates_identity_and_source(self) -> None:
        args = argparse.Namespace(
            stage_id="PILOT_001",
            model_family="TEST_FAMILY",
            comsol_version="6.4",
            job_directory="jobs/PILOT_001",
            source_model="baseline.mph",
            source_sha256="A" * 64,
            mode="build",
            target="build-only readback",
            authorization_evidence="user authorized model build",
        )
        data = creator.create_contract(args)
        self.assertEqual("PILOT_001", data["stage_id"])
        self.assertEqual("TEST_FAMILY", data["project"]["model_family"])
        self.assertEqual("baseline.mph", data["project"]["source_model"]["path"])
        self.assertEqual("PREPARED_NOT_RUN", data["decision"]["status"])
        self.assertFalse(data["execution"]["model_built"])


if __name__ == "__main__":
    unittest.main()
