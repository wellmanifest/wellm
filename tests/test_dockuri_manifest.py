"""Zero-skip conformance and live-invocation tests for src/dockuri.json."""

from __future__ import annotations

import importlib
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

MANIFEST_PATH = ROOT / "src" / "dockuri.json"
_SHA256_RE = re.compile(r"^sha256:[0-9a-f]{64}$")


def _load_strict(path: Path) -> dict[str, Any]:
    def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_object)


class WellmDockuriManifestTests(unittest.TestCase):
    def test_manifest_is_closed_pure_and_non_authoritative(self) -> None:
        manifest = _load_strict(MANIFEST_PATH)
        self.assertEqual(manifest["schema"], "wellmanifest.dockuri/manifest/v1")
        self.assertEqual(manifest["app"], "wellmanifest-wellm")
        self.assertEqual(manifest["repository"], "https://github.com/wellmanifest/wellm")
        self.assertEqual(manifest["authority"], "catalog_only_no_execution_grant")
        self.assertIs(manifest["grants_execution_authority"], False)

        ops = manifest["operations"]
        self.assertEqual(len(ops), 7)
        ids = [op["id"] for op in ops]
        uris = [op["uri"] for op in ops]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(uris), len(set(uris)))

        for op in ops:
            self.assertTrue(op["uri"].startswith("proc://wellmanifest-wellm/"), op["uri"])
            self.assertTrue(op["uri"].endswith("/v1"), op["uri"])
            self.assertTrue(op["effects"], op["id"])
            self.assertTrue(set(op["effects"]).issubset({"pure", "read"}), op["effects"])
            self.assertEqual(op["inputSchema"]["type"], "object")
            self.assertIs(op["inputSchema"]["additionalProperties"], False)

        by_id = {op["id"]: op for op in ops}
        id_out = by_id["compute_wellm_contract_identity"]["outputSchema"]
        self.assertEqual(id_out["type"], "object")
        self.assertIs(id_out["additionalProperties"], False)
        self.assertEqual(id_out["properties"]["schema"]["const"], "wellm.contract-identity/v1")
        self.assertEqual(
            id_out["properties"]["canonicalization"]["const"],
            "wellm-canonical-json/v1",
        )

    def test_runtime_refs_resolve_and_invoke_all_seven_operations(self) -> None:
        manifest = _load_strict(MANIFEST_PATH)
        resolved: dict[str, Any] = {}
        loaded_modules: dict[str, Any] = {}
        for op in manifest["operations"]:
            rel_path, symbol = op["runtimeRef"].split(":", 1)
            self.assertTrue(rel_path.startswith("src/wellmanifest/"), rel_path)
            self.assertTrue((ROOT / rel_path).is_file(), rel_path)
            module_name = "wellmanifest." + Path(rel_path).stem
            if module_name not in loaded_modules:
                loaded_modules[module_name] = importlib.import_module(module_name)
            fn = getattr(loaded_modules[module_name], symbol)
            self.assertTrue(callable(fn), op["runtimeRef"])
            resolved[op["id"]] = fn

        # 1. compute_wellm_portable_digest
        pd = resolved["compute_wellm_portable_digest"]({"contract": "demo", "version": 1})
        self.assertRegex(pd, _SHA256_RE)

        # 2. check_wellm_portable_violations
        self.assertEqual(resolved["check_wellm_portable_violations"]({"ok": True}), [])
        host_path = "/" + "home" + "/alice/x"
        violations = resolved["check_wellm_portable_violations"]({"path": host_path})
        self.assertTrue(violations)

        # 3. compute_wellm_contract_identity
        with tempfile.TemporaryDirectory() as tmpdir:
            impl = Path(tmpdir) / "impl.py"
            impl.write_text("VALUE = 1\n", encoding="utf-8")
            cid = resolved["compute_wellm_contract_identity"](
                {"name": "demo"},
                tmpdir,
                ["impl.py"],
                name="demo",
                version="1.0.0",
            )
        self.assertEqual(set(cid.keys()), {"schema", "canonicalization", "package", "digests"})
        self.assertEqual(cid["schema"], "wellm.contract-identity/v1")
        self.assertEqual(cid["canonicalization"], "wellm-canonical-json/v1")

        # 4. detect_wellm_schema_breaking_changes
        self.assertEqual(
            resolved["detect_wellm_schema_breaking_changes"](
                {"type": "string"},
                {"type": "string"},
            ),
            [],
        )
        breaking = resolved["detect_wellm_schema_breaking_changes"](
            {"type": ["string", "integer"]},
            {"type": "string"},
        )
        self.assertTrue(breaking)

        # 5. evaluate_wellm_expression
        self.assertIs(
            resolved["evaluate_wellm_expression"]("x + 1 == 3 and ok", {"x": 2, "ok": True}),
            True,
        )

        # 6. compute_wellm_semantic_sha256
        s1 = resolved["compute_wellm_semantic_sha256"]({"b": 2, "a": 1})
        s2 = resolved["compute_wellm_semantic_sha256"]({"a": 1, "b": 2})
        self.assertEqual(s1, s2)
        self.assertRegex(s1, _SHA256_RE)

        # 7. verify_wellm_env_contract
        env_res = resolved["verify_wellm_env_contract"](root=ROOT)
        self.assertIsInstance(env_res, dict)
        self.assertIn("ok", env_res)


if __name__ == "__main__":
    unittest.main()
