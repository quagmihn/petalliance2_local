import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[2]


class ReconstructionRegistryTests(unittest.TestCase):
    def test_adventure_portals_accept_the_client_tuple_format(self):
        with patch.object(sys, "path", [str(ROOT / "tools"), *sys.path]):
            from audit_adventure_batch import portal_destinations

        self.assertEqual(portal_destinations("（1,2,3,0),(2,4,5,0)"), [(1, 2, 3), (2, 4, 5)])
        self.assertEqual(portal_destinations("99"), [])

    def test_adventure_playtest_checks_route_and_keeps_only_the_qa_sessions_acks(self):
        with patch.object(sys, "path", [str(ROOT), *sys.path]):
            from tools.adventure_playtest import PROGRESS, packet_evidence, route_options

        adventures = json.loads(PROGRESS.read_text())["adventures"]
        temple = route_options(adventures, 16, 70, {16: 15}, {})[0]
        self.assertEqual(temple["id"], 17)
        self.assertEqual(temple["prerequisite_issues"], ["quest 2025 not committed"])
        self.assertEqual(route_options(adventures, 16, 70, {16: 15}, {2025: 1})[0]["prerequisite_issues"], [])

        prefix = "2026-12-04 12:00:00,000 INFO tcp "
        handler = prefix + "handler_complete connection_id=qa id=3082 char_id=7"
        ack = prefix + "response connection_id=qa request_id=3082 response_id=2995 payload_hex=0100"
        other = ack.replace("connection_id=qa", "connection_id=other")
        self.assertEqual(packet_evidence([handler, other, ack], 7), [
            {"time": "2026-12-04 12:00:00,000", "request": 3082, "ack": 2995, "code": 1},
        ])
        self.assertEqual(packet_evidence([handler, ack], 8), [])

    def test_registry_covers_every_command_constant(self):
        source = (ROOT / "decoded_lua/assets/src/Net/Proto/ProtoCommand.lua").read_text()
        expected = {int(value): name for name, value in __import__("re").findall(
            r"\b([A-Z][A-Z0-9_]*)\s*=\s*(\d+)\s*,?", source)}
        registry = json.loads((ROOT / "docs/reconstruction/protocol_registry.json").read_text())
        actual = {row["id"]: row["name"] for row in registry["commands"]}
        self.assertEqual(actual, expected)
        self.assertEqual(registry["command_count"], 1024)

    def test_every_client_request_has_a_serializer_and_explicit_decoder_status(self):
        registry = json.loads((ROOT / "docs/reconstruction/protocol_registry.json").read_text())
        requests = registry["request_definitions"]
        self.assertEqual(len(requests), 374)
        self.assertTrue(all(row["request_serializer"]["status"] == "PARSED"
                            for row in requests))
        self.assertTrue(all(row["response_decoder"]["status"] in
                            ("PARSED", "NO_ACK_NAMED", "UNMAPPED") for row in requests))
        self.assertGreaterEqual(sum(bool(row["calling_lua_modules"]) for row in requests), 300)

    def test_every_hashed_asset_registry_row_has_sha256(self):
        path = ROOT / "docs/reconstruction/asset_registry.jsonl"
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        self.assertEqual(len(rows), 16049)
        self.assertTrue(all(len(row["sha256"]) == 64 and row["size"] >= 0 for row in rows))

    def test_candidate_pet_audit_distinguishes_missing_and_changed_apk_assets(self):
        with patch.object(sys, "path", [str(ROOT), *sys.path]):
            from tools import audit_adventure_economy as audit

        with tempfile.TemporaryDirectory() as scratch:
            root = Path(scratch)
            config = root / "assets/res/Config"
            config.mkdir(parents=True)
            (config / "PokemonInfo.dat").write_bytes(b"candidate config")
            canonical = root / "canonical"
            canonical.mkdir()
            (canonical / "PokemonInfo.dat").write_bytes(b"target config")
            portrait = config.parent / "Pet/PetIcon/7.png"
            portrait.parent.mkdir(parents=True)
            portrait.write_bytes(b"candidate portrait")
            apk_path = root / "fixture.apk"
            with ZipFile(apk_path, "w") as apk:
                apk.writestr("assets/res/Config/PokemonInfo.dat", b"target config")
                apk.writestr("assets/res/Pet/PetIcon/7.png", b"different portrait")
            candidate = {7: {"fightSkin": "7", "icon": "007"}}
            with patch.object(audit, "TABLES", ("PokemonInfo",)), patch.object(audit, "CONFIG", canonical), \
                    patch.object(audit, "table", side_effect=[{}, candidate, candidate]):
                pet = audit.compatibility(apk_path, [root])[str(root)]["PokemonInfo"]
            self.assertEqual(pet["different_target_assets"][7], ["Pet/PetIcon/7.png"])
            self.assertIn("Spine/pet/007.skel", pet["missing_target_assets"][7])
            self.assertNotIn("Pet/PetIcon/7.png", pet["missing_candidate_assets"][7])


if __name__ == "__main__":
    unittest.main()
