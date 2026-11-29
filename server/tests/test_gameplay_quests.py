import json
import unittest
from dataclasses import replace
from unittest.mock import patch
from types import SimpleNamespace

from game_socket import CMD, dispatch
from handlers import battle
from db.database import _merge_map_unlock
from protocol import Reader, Writer
from quest_config import load_quests


class QuestDB:
    """Handler contract fake; SQL transaction behavior is covered by optional PG tests."""
    def __init__(self):
        self.quests = {1: {"status": 0, "progress": [0]}}
        self.level = 1
        self.has_pet = True
        self.battles = {}
        self.adventure_claims = {}
        self.current_adventures = {}

    async def start_adventure(self, char_id, adventure_id, *, resume=False):
        self.current_adventures[char_id] = adventure_id

    async def start_adventure_battle(self, char_id, session_id, adventure_id, scene_id, group_id):
        if self.current_adventures.get(char_id) != adventure_id or scene_id != 15 or group_id != 1:
            return False
        self.battles[session_id] = ("started", group_id, 3)
        return True

    async def current_adventure_id(self, char_id):
        return self.current_adventures.get(char_id)

    async def latest_adventure_id(self, char_id):
        return self.current_adventures.get(char_id)

    async def fired_adventure_event_ids(self, char_id, adventure_id):
        return set()

    async def claimed_adventure_cells(self, char_id, adventure_id):
        return set()

    async def completed_adventure_battle_cells(self, char_id, adventure_id):
        return set()

    async def claim_adventure_cell(self, char_id, adventure_id, floor, col, row, rewards):
        key = (char_id, adventure_id, floor, col, row)
        if key not in self.adventure_claims:
            self.adventure_claims[key] = rewards
        return self.adventure_claims[key], None

    async def ensure_first_quest_for_level_one(self, char_id):
        self.ensure_called = char_id
        self.quests.setdefault(1, {"status": 0, "progress": [0]})
        if self.has_pet and self.quests[1]["status"] == 0:
            self.quests[1]["progress"] = [1]

    async def repair_completed_quest_unlocks(self, char_id, all_quests):
        self.unlock_repair_called = (char_id, all_quests)

    async def update_configured_tutorial_progress(self, char_id, quest_id, progress, amount):
        row = self.quests.get(quest_id)
        if not row or row["status"] != 0 or progress != [amount]:
            return False
        if quest_id == 1 and self.has_pet:
            row["progress"] = progress
            return True
        if quest_id == 10002 and self.level >= 2:
            row["progress"] = progress
            return True
        if quest_id == 10003 and self.quests.get(2, {}).get("status") == 1:
            row["progress"] = progress
            return True
        return False

    async def start_tutorial_battle(self, char_id, session_id, group_id):
        from battle_group_config import tutorial_requirements
        requirement = tutorial_requirements().get(group_id)
        if requirement is None or self.quests.get(requirement["quest_id"], {}).get("status") != 0:
            return False
        self.battles[session_id] = ("started", group_id, 5)
        return True

    async def start_world_map_quest_battle(self, char_id, session_id, group_id):
        return False

    async def start_tutorial_wild_battle(self, char_id, session_id, monster_id, quest_id,
                                         capture_attempts):
        from battle_group_config import tutorial_wild_requirements
        requirement = tutorial_wild_requirements().get(monster_id)
        if (requirement is None or requirement["quest_id"] != quest_id
                or self.quests.get(quest_id, {}).get("status") != 0):
            return False
        self.battles[session_id] = ("started", monster_id, 1)
        return True

    async def supply_tutorial_capture_balls(self, char_id, quest_id, attempts):
        return None

    async def finish_tutorial_battle(self, char_id, session_id, won, reported_fighters=None):
        battle = self.battles.get(session_id)
        if not battle or battle[0] != "started":
            return None
        self.battles[session_id] = ("won" if won else "lost", battle[1], battle[2])
        from battle_group_config import tutorial_requirements
        from client_config import table
        requirement = tutorial_requirements().get(battle[1])
        if won and requirement:
            self.quests[requirement["quest_id"]]["progress"] = [1]
        elif won and battle[2] == 3 and 10002 in self.quests:
            self.quests[10002]["progress"] = [1]
        config = "MonstrosityInfo" if battle[2] == 1 else "MonsterGroupManInfo"
        return (int(table(config)[battle[1]]["exp"]) if won else 0), []

    async def commit_configured_tutorial_quest(self, char_id, quest, all_quests, configured_rewards=()):
        row = self.quests.get(quest.quest_id)
        if row is None:
            return False, [], [], []
        if row["status"] == 1:
            return True, [], [], []
        if row["status"] != 0:
            return False, [], [], []
        if quest.parent_id and self.quests.get(quest.parent_id, {}).get("status") != 1:
            return False, [], [], []
        progress = row.get("progress", [])
        marker = (quest.strong_type == "1" and bool(quest.objectives)
                  and all(o.event_type == 2 and not o.main_id and not o.sub_id and not o.final_id
                          for o in quest.objectives))
        if (len(progress) != len(quest.objectives)
                or (not marker and any(value < objective.amount
                                       for value, objective in zip(progress, quest.objectives)))):
            return False, [], [], []
        if marker:
            progress = [max(value, objective.amount)
                        for value, objective in zip(progress, quest.objectives)]
        row["status"] = 1
        row["progress"] = progress
        children = []
        for child in quest.child_ids:
            if child and child not in self.quests:
                self.quests[child] = {"status": 0, "progress": [0] * max(1, len(all_quests[child].objectives))}
                children.append(child)
        return True, children, list(configured_rewards), []

    async def home_state(self, char_id):
        return {"level": 1, "homeName": "starter", "furnitures": {}} if char_id == 2 else None

    @property
    def pool(self):
        return self

    async def fetch(self, _query, char_id):
        return [dict(quest_id=qid, status=row["status"], progress=row["progress"])
                for qid, row in sorted(self.quests.items())]


class QuestProtocolTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.session = SimpleNamespace(db=QuestDB(), char_id=2, account_id=6,
                                       username="u", user_token="t", world_id=1,
                                       session_id="session-a")
        self.config = load_quests()

    def test_new_quest_info_binary_config_and_chain(self):
        self.assertEqual(len(self.config), 747)
        self.assertEqual(self.config[1].child_ids, (10001,))
        self.assertEqual(self.config[10001].child_ids, (2, 10002))
        self.assertEqual(self.config[10002].child_ids, (10003,))
        self.assertEqual(self.config[10003].child_ids, (10005,))
        self.assertEqual(self.config[10004].parent_id, 0)
        self.assertNotIn(10004, self.config[10003].child_ids)
        self.assertEqual(self.config[10005].child_ids, (10006,))
        self.assertEqual(self.config[10001].objectives[0].event_type, 2)
        self.assertEqual(self.config[2].objectives[0].event_type, 19)
        self.assertEqual(self.config[10001].gold_reward, "2000")
        self.assertEqual(self.config[10001].unlock_map_id, "1")
        self.assertEqual(self.config[10002].unlock_map_id, "2")
        self.assertEqual(self.config[10007].unlock_map_id, "3")

    def test_quest_map_unlocks_use_the_maplock_component(self):
        self.assertEqual(_merge_map_unlock("0-1", "1"), "1-1")
        self.assertEqual(_merge_map_unlock("1-4", "2"), "2-4")
        self.assertEqual(_merge_map_unlock("2-4", "q7"), "2-7")
        self.assertEqual(_merge_map_unlock("3-9", "2"), "3-9")

    async def test_first_pet_battle_and_level_two_guide_progression(self):
        self.assertEqual(CMD["quest_commit"], 400)
        await self.session.db.ensure_first_quest_for_level_one(self.session.char_id)
        result = await dispatch(self.session, 400, Writer().u32(1).bytes())
        self.assertEqual([packet[0] for packet in result], [726, 404])
        ntf = Reader(result[1][1])
        self.assertEqual(ntf.u8(), 1)
        self.assertEqual((ntf.u32(), ntf.u8()), (10001, 0))
        ntf.u64(); self.assertEqual((ntf.u8(), ntf.u32()), (1, 0)); ntf.finish()

        # BattleMapMgr replaces the initial ID 1 with configured GroupID 99998.
        actual_client_payload = bytes.fromhex("050000009e86010000000000")
        ack_id, body = await dispatch(self.session, 136, actual_client_payload)
        self.assertEqual(ack_id, 210)
        r = Reader(body); self.assertEqual(r.u16(), 0)
        self.assertEqual(r.u8(), 1)
        monster = json.loads(r.string())
        self.assertEqual((monster["mID"], monster["level"], monster["skill1"]), (999996, 1, 371))
        self.assertEqual(r.u32(), 16); self.assertEqual(r.u8(), 0); r.finish()

        ack_id, body = await dispatch(self.session, 263, Writer().u16(1).vector_strings(["1,10"]).bytes())
        self.assertEqual((ack_id, Reader(body).u16(), self.session.db.quests[10001]["progress"]),
                         (186, 0, [1]))
        result = await dispatch(self.session, 400, Writer().u32(10001).bytes())
        self.assertEqual([packet[0] for packet in result], [726, 404])
        ntf = Reader(result[1][1]); self.assertEqual(ntf.u8(), 2)
        # Re-read with a fresh reader to assert configured children, not a hardcoded child.
        ntf = Reader(result[1][1]); count = ntf.u8(); children = []
        for _ in range(count):
            qid, status = ntf.u32(), ntf.u8(); ntf.u64(); n = ntf.u8()
            children.append(qid)
            for _ in range(n): ntf.u32()
        ntf.finish(); self.assertEqual(children, [2, 10002])
        duplicate = await dispatch(self.session, 400, Writer().u32(10001).bytes())
        self.assertEqual([packet[0] for packet in duplicate], [726])

        self.session.db.level = 2
        update = Writer().u32(10002).u8(0).u64(1).u8(1).u32(1).bytes()
        ack_id, body = await dispatch(self.session, 3133, update)
        self.assertEqual((ack_id, Reader(body).u16()), (3132, 0))
        result = await dispatch(self.session, 400, Writer().u32(10002).bytes())
        self.assertEqual([packet[0] for packet in result], [726, 404])
        ntf = Reader(result[1][1]); self.assertEqual(ntf.u8(), 1)
        self.assertEqual((ntf.u32(), ntf.u8()), (10003, 0)); ntf.u64()
        self.assertEqual((ntf.u8(), ntf.u32()), (1, 0)); ntf.finish()

    async def test_configured_mandatory_guide_marker_commits_after_parent(self):
        # NewQuestInfo event-type 2 with no target IDs is the mandatory guide
        # completion marker used by GameGuideMgr.finishProcess().
        self.session.db.quests[10002] = {"status": 1, "progress": [1]}
        self.session.db.quests[10003] = {"status": 0, "progress": [0]}
        ok, _, _, _ = await self.session.db.commit_configured_tutorial_quest(
            self.session.char_id, self.config[10003], self.config)
        self.assertTrue(ok)
        self.assertEqual(self.session.db.quests[10003]["progress"], [1])
        self.session.db.quests[10003]["status"] = 0
        self.session.db.quests[10002]["status"] = 0
        ok, _, _, _ = await self.session.db.commit_configured_tutorial_quest(
            self.session.char_id, self.config[10003], self.config)
        self.assertFalse(ok)

    async def test_missing_configured_reward_rejects_commit_without_completion(self):
        from handlers import map as map_handler
        quest = replace(self.config[10025], award_id=99999999)
        catalog = dict(self.config)
        catalog[quest.quest_id] = quest
        self.session.db.quests[quest.quest_id] = {
            "status": 0, "progress": [objective.amount for objective in quest.objectives]}
        with patch.object(map_handler, "_QUEST_CONFIG", catalog):
            ack_id, body = await map_handler.commit_quest(
                self.session, Writer().u32(quest.quest_id).bytes())
        self.assertEqual((ack_id, Reader(body).u16()), (726, 1))
        self.assertEqual(self.session.db.quests[quest.quest_id]["status"], 0)

    async def test_configured_adventure_returns_real_sceneinfo_cells(self):
        ack_id, body = await dispatch(self.session, 2996, Writer().u32(1).bytes())
        self.assertEqual(ack_id, 3080)
        r = Reader(body); self.assertEqual(r.u16(), 0); self.assertEqual(r.u32(), 1)
        state = json.loads(r.string()); r.finish()
        self.assertEqual(state["advID"], 1)
        self.assertEqual(len(state["events"]), 30)
        trainer = next(event for event in state["events"] if event["sceneID"] == 15)
        self.assertEqual((trainer["flo"], trainer["type"], trainer["eventID"], trainer["x"], trainer["y"]),
                         (1, 8, 1, 3, 5))
        self.assertEqual(state["npcShop"], [])

        ack_id, error = await dispatch(self.session, 2996, Writer().u32(999999).bytes())
        self.assertEqual((ack_id, Reader(error).u16()), (3080, 1))

    async def test_configured_adventure_trainer_battle_records_real_win_progress(self):
        self.session.db.quests[10002] = {"status": 0, "progress": [0]}
        await dispatch(self.session, 2996, Writer().u32(1).bytes())
        ack_id, body = await dispatch(self.session, 136, Writer().u32(3).u32(15).u32(0).bytes())
        self.assertEqual(ack_id, 210)
        r = Reader(body); self.assertEqual(r.u16(), 0)
        monsters = [json.loads(r.string()) for _ in range(r.u8())]
        self.assertEqual(monsters, [{"mID": 1, "level": 1, "skill1": 371, "skill2": 1841,
                                     "skill3": 0, "hp": 168, "petStage": 0,
                                     "petStar": 0, "skin": 0}])
        self.assertEqual(r.u32(), 16); self.assertEqual(r.u8(), 0); r.finish()
        end = Writer().u16(1).u8(1).string("1,10").bytes()
        end_id, end_body = await dispatch(self.session, 263, end)
        self.assertEqual((end_id, Reader(end_body).u16()), (186, 0))
        self.assertEqual(self.session.db.quests[10002]["progress"], [1])

    async def test_adventure_pickup_uses_configured_reward_and_ack_schema(self):
        await dispatch(self.session, 2996, Writer().u32(1).bytes())
        request = Writer().u32(1).u32(5).u32(6).bytes()
        ack_id, body = await dispatch(self.session, 2998, request)
        self.assertEqual(ack_id, 3079)
        r = Reader(body); self.assertEqual(r.u16(), 0)
        awards = [r.string() for _ in range(r.u8())]; r.finish()
        self.assertEqual([json.loads(award) for award in awards],
                         [{"elementType": "g_cash", "elementID": 0, "num": 10}])
        repeated_id, repeated_body = await dispatch(self.session, 2998, request)
        repeated = Reader(repeated_body)
        self.assertEqual((repeated_id, repeated.u16()), (3079, 0))
        self.assertEqual([repeated.string() for _ in range(repeated.u8())], awards)
        repeated.finish()

    async def test_adventure_pickup_falls_back_to_latest_adventure(self):
        # After a return to town and re-entry the client may resume awarding a
        # retained adventure cell; the server must not strand the reward ACK.
        await dispatch(self.session, 2996, Writer().u32(1).bytes())
        self.session.db.current_adventures[self.session.char_id] = None
        ack_id, body = await dispatch(self.session, 2998, Writer().u32(1).u32(5).u32(6).bytes())
        self.assertEqual(ack_id, 3079)
        r = Reader(body); self.assertEqual(r.u16(), 0)
        awards = [r.string() for _ in range(r.u8())]; r.finish()
        self.assertEqual([json.loads(award) for award in awards],
                         [{"elementType": "g_cash", "elementID": 0, "num": 10}])

    async def test_unhandled_gameplay_request_returns_failure_ack_instead_of_hanging(self):
        # A client feature the server has no handler for must fail closed with a
        # failure ACK; silence here leaves the guide task blocked forever.
        ack_id, body = await dispatch(self.session, 999999, Writer().u16(1).bytes())
        response = Reader(body)
        self.assertEqual((ack_id, response.u16()), (0, 1))
        response.finish()

    async def test_configured_commit_requires_persisted_objective_evidence(self):
        self.session.db.quests[10005] = {"status": 0, "progress": [0]}
        denied = await dispatch(self.session, 400, Writer().u32(10005).bytes())
        self.assertEqual((denied[0], Reader(denied[1]).u16()), (726, 1))
        self.session.db.quests[10003] = {"status": 1, "progress": [1]}
        self.session.db.quests[10005]["progress"] = [1]
        accepted = await dispatch(self.session, 400, Writer().u32(10005).bytes())
        self.assertEqual([packet[0] for packet in accepted], [726, 404])
        ntf = Reader(accepted[1][1]); self.assertEqual(ntf.u8(), 1)
        self.assertEqual((ntf.u32(), ntf.u8()), (10006, 0))
        ntf.u64(); self.assertEqual((ntf.u8(), ntf.u32()), (1, 0)); ntf.finish()

    async def test_arbitrary_and_unproven_commits_are_rejected(self):
        ack_id, body = await dispatch(self.session, 400, Writer().u32(10001).bytes())
        self.assertEqual((ack_id, Reader(body).u16()), (726, 1))
        ack_id, body = await dispatch(self.session, 400, Writer().u32(999999).bytes())
        self.assertEqual((ack_id, Reader(body).u16()), (726, 1))
        bad_update = Writer().u32(10001).u8(0).u64(1).u8(1).u32(1).bytes()
        ack_id, body = await dispatch(self.session, 3133, bad_update)
        self.assertEqual((ack_id, Reader(body).u16()), (3132, 1))

    async def test_configured_progress_requires_server_evidence(self):
        self.session.db.quests[10002] = {"status": 0, "progress": [0]}
        update = Writer().u32(10002).u8(0).u64(1).u8(1).u32(1).bytes()
        ack_id, body = await dispatch(self.session, 3133, update)
        self.assertEqual((ack_id, Reader(body).u16()), (3132, 1))
        self.session.db.level = 2
        ack_id, body = await dispatch(self.session, 3133, update)
        self.assertEqual((ack_id, Reader(body).u16()), (3132, 0))
        self.session.db.quests[2] = {"status": 0, "progress": [0]}
        ack_id, body = await dispatch(self.session, 3133,
                                      Writer().u32(2).u8(0).u64(1).u8(1).u32(1).bytes())
        self.assertEqual((ack_id, Reader(body).u16()), (3132, 1))

    async def test_battle_requires_active_server_issued_encounter(self):
        ack_id, body = await dispatch(self.session, 263,
                                      Writer().u16(1).vector_strings(["1,10"]).bytes())
        self.assertEqual((ack_id, Reader(body).u16()), (186, 1))

    async def test_configured_second_tutorial_battle_99999_advances_quest_10007(self):
        self.session.db.quests[10007] = {"status": 0, "progress": [0]}
        ack_id, body = await dispatch(
            self.session, 136, Writer().u32(5).u32(99999).u32(0).bytes())
        self.assertEqual(ack_id, 210)
        r = Reader(body); self.assertEqual(r.u16(), 0)
        self.assertEqual(r.u8(), 1)
        enemy = json.loads(r.string())
        self.assertEqual(enemy, {"mID": 999994, "level": 1, "skill1": 541,
                                 "skill2": 0, "skill3": 0, "hp": 224,
                                 "petStage": 0, "petStar": 0, "skin": 0})
        self.assertEqual(r.u32(), 37); self.assertEqual(r.u8(), 0); r.finish()
        end = Writer().u16(1).u8(1).string("1,10").bytes()
        ack_id, body = await dispatch(self.session, 263, end)
        self.assertEqual((ack_id, Reader(body).u16(), self.session.db.quests[10007]["progress"]),
                         (186, 0, [1]))
        # A configured battle group is still rejected when its configured quest is inactive.
        self.session.db.quests[10007]["status"] = 1
        ack_id, body = await dispatch(
            self.session, 136, Writer().u32(5).u32(99999).u32(0).bytes())
        self.assertEqual((ack_id, Reader(body).u16()), (210, 1))

    async def test_world_map_trainer_resolves_from_map_event_config(self):
        from battle_group_config import (resolve_monster_man_group, world_map_node_unlocks,
                                         world_map_trainer_events)
        self.assertEqual(world_map_trainer_events()[1003], 2003)
        self.assertEqual(world_map_node_unlocks()[(1, 11)], 5)
        enemies, exp = resolve_monster_man_group(2003)
        self.assertEqual((enemies[0]["mID"], exp), (1001, 24))
        self.assertIsNone(resolve_monster_man_group(99999999))

    async def test_configured_first_pet_catch_is_type_one_and_quest_gated(self):
        self.session.db.quests[10008] = {"status": 0, "progress": [0]}
        ack_id, body = await dispatch(
            self.session, 136, Writer().u32(1).u32(999999).u32(0).bytes())
        self.assertEqual(ack_id, 210)
        r = Reader(body); self.assertEqual(r.u16(), 0); self.assertEqual(r.u8(), 1)
        enemy = json.loads(r.string())
        self.assertEqual((enemy["mID"], enemy["level"], enemy["canCatch"]), (999999, 1, True))
        self.assertEqual((enemy["skill1"], enemy["skill2"], enemy["hp"]), (401, 1841, 134))
        self.assertEqual(r.u32(), 8); self.assertEqual(r.u8(), 0); r.finish()
        result = Writer().u16(1).vector_strings(["1,10"]).bytes()
        ack_id, body = await dispatch(self.session, 263, result)
        self.assertEqual((ack_id, Reader(body).u16()), (186, 0))
        self.assertEqual(self.session.db.quests[10008]["progress"], [0])
        self.session.db.quests[10008]["status"] = 1
        ack_id, body = await dispatch(
            self.session, 136, Writer().u32(1).u32(999999).u32(0).bytes())
        self.assertEqual((ack_id, Reader(body).u16()), (210, 1))

    async def test_old_assumed_group_id_is_rejected_with_error_ack(self):
        self.session.db.quests[10001] = {"status": 0, "progress": [0]}
        ack_id, body = await dispatch(self.session, 136, Writer().u32(5).u32(1).u32(0).bytes())
        self.assertEqual((ack_id, Reader(body).u16()), (210, 1))

    async def test_failed_battle_does_not_complete_objective(self):
        self.session.db.quests[10001] = {"status": 0, "progress": [0]}
        await self.session.db.start_tutorial_battle(2, "session-a", 99998)
        ack_id, body = await dispatch(self.session, 263,
                                      Writer().u16(0).vector_strings(["1,10"]).bytes())
        self.assertEqual((ack_id, Reader(body).u16()), (186, 0))
        self.assertEqual(self.session.db.quests[10001]["progress"], [0])

    async def test_quest_list_uses_configured_initial_row(self):
        from handlers.map import get_quests
        self.session.db.quests = {1: {"status": 0, "progress": [0]}}
        responses = await get_quests(self.session, b"")
        self.assertEqual([packet_id for packet_id, _ in responses], [26, 404])
        ack = Reader(responses[0][1]); self.assertEqual((ack.u16(), ack.u32()), (0, 1)); ack.finish()
        ntf = Reader(responses[1][1]); self.assertEqual(ntf.u8(), 1)
        self.assertEqual((ntf.u32(), ntf.u8()), (1, 0)); ntf.u64()
        self.assertEqual((ntf.u8(), ntf.u32()), (1, 1)); ntf.finish()


if __name__ == "__main__":
    unittest.main()
