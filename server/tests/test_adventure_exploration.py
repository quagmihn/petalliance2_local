import asyncio
from collections import Counter
import json
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

from adventure_exploration import count_completed_stars, milestones, stages_by_world, world_totals
from game_socket import Session
from protocol import Reader, Writer
from reward_config import resolve_award_element
import test_item_event_rewards


class ExplorationCatalogTests(unittest.TestCase):
    def test_goal_bits_and_one_contribution_per_configured_difficulty(self):
        self.assertEqual([count_completed_stars(mask) for mask in (3, 8, 9, 13, 15)], [0, 0, 1, 2, 3])
        totals = world_totals({17: 15, 10017: 13, 20017: 8, 9999: 15, 6: 9})
        self.assertEqual((totals[1], totals[2]), (1, 5))
        self.assertEqual(sum(totals.values()), 6)
        self.assertEqual(len(milestones()), 27)
        self.assertEqual({key: milestones()[key]["needStar"] for key in (4, 5, 6)}, {4: 9, 5: 18, 6: 27})


class ExplorationClaimsTests(unittest.IsolatedAsyncioTestCase):
    asyncSetUp = test_item_event_rewards.ItemEventRewards.asyncSetUp
    send = test_item_event_rewards.ItemEventRewards.send

    async def seed_clears(self, ids, mask=15):
        await self.db.pool.executemany(
            """INSERT INTO character_adventure_clears(char_id,adventure_id,star_mask)
               VALUES ($1,$2,$3) ON CONFLICT (char_id,adventure_id) DO UPDATE
               SET star_mask=character_adventure_clears.star_mask | EXCLUDED.star_mask""",
            [(self.char_id, stage_id, mask) for stage_id in ids],
        )

    async def test_all_configured_rewards_are_granted_once_with_ack_and_readback(self):
        for ids in stages_by_world().values():
            await self.seed_clears(ids)
        totals = await self.db.exploration_totals(self.char_id)
        items = Counter()
        wallet_query = """SELECT gold AS g_cash,diamond AS m_cash,
                          coalesce((currencies_json->>'goldCoin')::int,0) AS "goldCoin"
                          FROM characters WHERE char_id=$1"""
        wallet = dict(await self.db.pool.fetchrow(wallet_query, self.char_id))
        for offer_id, milestone in milestones().items():
            with self.subTest(offer_id=offer_id):
                self.assertGreaterEqual(totals[milestone["bMapID"]], milestone["needStar"])
                request = Writer().u32(offer_id).bytes()
                results = await asyncio.gather(self.send(378, request), self.send(378, request))
                accepted = [packets for packets in results if packets[-1][1][:2] == b"\0\0"]
                self.assertEqual(len(accepted), 1)
                self.assertIn([(377, b"\x01\x00")], results)
                self.assertIn((473, Writer().string(json.dumps({f"msa_{offer_id}": 1})).bytes()), accepted[0])
                ack = Reader(accepted[0][-1][1])
                self.assertEqual((accepted[0][-1][0], ack.u16()), (377, 0))
                rewards = [resolve_award_element(element, quantity) for element, quantity in
                           zip(milestone["awardElements"], milestone["awardElementNums"], strict=True)]
                wire = [json.loads(ack.string()) for _ in range(ack.u8())]
                ack.finish()
                self.assertEqual(wire, [dict(elementType=r["kind"], elementID=r["id"], num=r["num"]) for r in rewards])
                for reward in rewards:
                    if reward["kind"] == "item":
                        items[reward["id"]] += reward["num"]
                    elif reward["kind"] in wallet:
                        wallet[reward["kind"]] += reward["num"]
                    else:
                        self.fail(f"verify the persistent grant for {reward['kind']}")
        self.assertEqual(dict(await self.db.pool.fetch(
            "SELECT item_id,count FROM inventory WHERE char_id=$1", self.char_id)), dict(items))
        self.assertEqual(dict(await self.db.pool.fetchrow(wallet_query, self.char_id)), wallet)
        session = Session(self.db)
        session.char_id = self.char_id
        self.session = session
        response, = await self.send(383)
        self.assertEqual(response[0], 381)
        ack = Reader(response[1])
        self.assertEqual(ack.u16(), 0)
        self.assertEqual([ack.u32() for _ in range(ack.u8())], sorted(milestones()))
        ack.finish()

    async def test_another_world_and_lower_threshold_do_not_qualify(self):
        await self.seed_clears(stages_by_world()[1])
        await self.seed_clears((17, 10017, 20017), mask=13)
        denied = [(377, b"\x01\x00")]
        for offer_id in (4, 5, 6, 999):
            self.assertEqual(await self.send(378, Writer().u32(offer_id).bytes()), denied)
        await self.seed_clears((17, 10017, 20017))
        await self.seed_clears((17, 10017, 20017), mask=9)
        response, = await self.send(770, Writer().vector_strings(["exploration_stars_2", "msa_4"]).bytes())
        reader = Reader(response[1])
        self.assertEqual(reader.u16(), 0)
        self.assertEqual(json.loads(reader.string()), {"exploration_stars_2": 9, "msa_4": 0})
        self.assertEqual((await self.send(378, Writer().u32(4).bytes()))[-1][1][:2], b"\x00\x00")
        self.assertEqual(await self.send(378, Writer().u32(5).bytes()), denied)

    async def test_historical_claim_flag_survives_and_blocks_replay(self):
        await self.seed_clears(stages_by_world()[2])
        await self.db.pool.execute(
            """UPDATE characters SET game_values='{"msa_4":true,"msa_5":"1","msa_6":0}' WHERE char_id=$1""", self.char_id)
        self.assertEqual(await self.db.claimed_exploration_milestones(self.char_id), [4, 5])
        for offer_id in (4, 5):
            self.assertEqual(await self.send(378, Writer().u32(offer_id).bytes()), [(377, b"\x01\x00")])

    async def test_dry_run_preserves_saved_bits_and_proposes_only_confirmed_receipts(self):
        await self.send(2996, Writer().u32(1).bytes())
        await self.send(2998, Writer().u32(1).u32(5).u32(6).bytes())
        result = await self.send(3082, Writer().u16(8).bytes())
        self.assertEqual((result[0][0], Reader(result[0][1]).u16()), (2995, 0))
        await self.db.pool.execute(
            "UPDATE character_adventure_clears SET star_mask=12 WHERE char_id=$1 AND adventure_id=1",
            self.char_id)
        tools = str(Path(__file__).resolve().parents[2] / "tools")
        with patch.object(sys, "path", [tools, *sys.path]), patch.dict(
            os.environ, {"MONSTER2_PLAYTEST_DSN": os.environ["TEST_DATABASE_URL"]}
        ):
            from audit_exploration_progress import audit

            report = await audit(self.char_id, "test")
        record, = report["records"]
        self.assertEqual((record["stored_mask"], record["evidence"]["receipt_mask"], record["proposed_mask"]),
                         (12, 1, 13))
        self.assertEqual(await self.db.pool.fetchval(
            "SELECT star_mask FROM character_adventure_clears WHERE char_id=$1 AND adventure_id=1",
            self.char_id), 12)
