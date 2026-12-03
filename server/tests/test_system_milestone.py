import json
import os
import unittest
from unittest.mock import patch

import test_item_event_rewards
from client_config import table
from game_socket import Session
from handlers.arena import opponents
from market_config import local_offers, search_local_offers
from pet_config import SS_STAR_SUBSTITUTE, insert_owned_pet, star_steps
from protocol import Reader, Writer
from recharge_config import normal_families

PRIVATE = {"GAME_ENV": "test", "LOCAL_PAYMENT_SANDBOX": "1", "PAYMENT_PROVIDER": "local",
           "MONSTER2_LAUNCH_PROFILE": "test", "LOCAL_NPC_ARENA": "1", "LOCAL_MARKET_SHOP": "1",
           "LOCAL_ARENA_REPLAY_PROBE": "1"}


class SystemMilestone(unittest.IsolatedAsyncioTestCase):
    asyncSetUp = test_item_event_rewards.ItemEventRewards.asyncSetUp
    send = test_item_event_rewards.ItemEventRewards.send
    stack = test_item_event_rewards.ItemEventRewards.stack

    async def test_pet_max_feed_accepts_large_configured_stack_to_reach_level_70(self):
        await self.db.pool.execute("UPDATE characters SET level=70,exp=873260 WHERE char_id=$1", self.char_id)
        pet = await insert_owned_pet(self.db.pool, self.char_id, 208, level=61, slot=0)
        uid = pet["pet_uid"]
        await self.db.pool.execute("UPDATE pets SET exp=1574799 WHERE pet_uid=$1", uid)
        await self.db.grant_item(self.char_id, 10005, 415)
        count = 160
        request = Writer().u32(10005).u32(uid).string("").u32(count).bytes()
        response = dict(await self.send(516, request))
        self.assertEqual(Reader(response[526]).u16(), 0)
        self.assertEqual(await self.stack(10005), 255)
        self.assertEqual(tuple(await self.db.pool.fetchrow("SELECT level,exp FROM pets WHERE pet_uid=$1", uid)),
                         (70, 3574799))
        self.assertEqual(await self.send(516, request), [(526, b"\x01\x00")])
        self.assertEqual(await self.stack(10005), 255)

    async def test_evolution_uses_eligible_route_and_persists_optional_skill(self):
        from pet_evolution import evolution_costs, validate_route

        pet = await insert_owned_pet(self.db.pool, self.char_id, 1, level=11, stage=5, star=1, slot=0)
        uid = pet["pet_uid"]
        request = Writer().u32(uid).u16(1).u8(0).bytes()
        self.assertEqual(await self.send(1247, request), [(777, b"\x01\x00")])
        await self.db.pool.execute("UPDATE pets SET level=12,exp=2150 WHERE pet_uid=$1", uid)
        costs = evolution_costs(validate_route(1, 1))
        for (kind, key), cost in costs.items():
            if kind == 3:
                await self.db.grant_item(self.char_id, key, cost + 2)
            elif kind == 1:
                await self.db.pool.execute("UPDATE characters SET gold=$2 WHERE char_id=$1", self.char_id, cost + 3)
        self.assertEqual(await self.send(729, request), [(728, b"\x01\x00")])
        packets = dict(await self.send(1247, request))
        reply = Reader(packets[777])
        self.assertEqual((reply.u16(), reply.u32(), reply.u32(), reply.u8()), (0, uid, 2, 1))
        self.assertEqual((reply.u32(), reply.u32(), reply.u32()), (0, 1751, 0))
        reply.finish()
        self.assertEqual(await self.send(1247, request), [(777, b"\x01\x00")])
        self.assertEqual(await self.send(1667, Writer().u32(uid).u32(0).u32(1751).bytes()),
                         [(1653, b"\x01\x00")])
        result = dict(await self.send(1667, Writer().u32(uid).u32(1).u32(1751).bytes()))
        self.assertEqual(Reader(result[1653]).u16(), 0)
        self.assertEqual(await self.send(415, Writer().u32(uid).bytes()), [(414, b"\x00\x00")])
        row = await self.db.pool.fetchrow(
            "SELECT pet_template_id,level,exp,slot_index,training_stage,star,evolution,skills_json,development_json "
            "FROM pets WHERE char_id=$1 AND pet_uid=$2", self.char_id, uid)
        self.assertEqual(tuple(row)[:7], (2, 12, 2150, 0, 5, 1, 1))
        self.assertEqual(json.loads(row["skills_json"])[1], 1751)
        self.assertNotIn("evo_offers", json.loads(row["development_json"]))
        for (kind, key), _ in costs.items():
            if kind == 3:
                self.assertEqual(await self.stack(key), 2)
            elif kind == 1:
                self.assertEqual(await self.db.pool.fetchval("SELECT gold FROM characters WHERE char_id=$1",
                                                            self.char_id), 3)

    async def test_super_evolution_requires_and_consumes_the_configured_five_star_relations(self):
        pet = await insert_owned_pet(self.db.pool, self.char_id, 208, level=61, star=5, slot=0)
        uid = pet["pet_uid"]
        request = Writer().u32(uid).u16(1).u8(0).bytes()
        await self.db.pool.execute("UPDATE characters SET gold=5000001 WHERE char_id=$1", self.char_id)
        for item in (10, 136):
            await self.db.grant_item(self.char_id, item, 51)
        self.assertEqual(await self.send(729, request), [(728, b"\x01\x00")])
        self.assertEqual(await self.stack(10), 51)
        detail, helpers = {}, []
        for plan in table("PokemonInfo")[208]["yokeVec"]:
            detail[str(plan)] = []
            for template in table("YokeInfo")[plan]["pets"]:
                helper = await insert_owned_pet(self.db.pool, self.char_id, template, star=5)
                detail[str(plan)].append(helper["pet_uid"])
                helpers.append(helper["pet_uid"])
                await self.db.pool.execute("UPDATE pets SET development_json=$2::jsonb WHERE pet_uid=$1",
                                           helper["pet_uid"], json.dumps({"yoke": {"bindTo": uid}}))
        await self.db.pool.execute("UPDATE pets SET development_json=$2::jsonb WHERE pet_uid=$1",
                                   uid, json.dumps({"yoke": {"yokeDetail": detail}, "hpx": 5}))
        await self.db.pool.execute("UPDATE pets SET star=4 WHERE pet_uid=$1", helpers[-1])
        self.assertEqual(await self.send(729, request), [(728, b"\x01\x00")])
        self.assertEqual((await self.stack(10), await self.stack(136)), (51, 51))
        self.assertEqual(await self.db.pool.fetchval("SELECT gold FROM characters WHERE char_id=$1",
                                                   self.char_id), 5000001)
        self.assertEqual(await self.db.pool.fetchval("SELECT count(*) FROM pets WHERE char_id=$1",
                                                   self.char_id), 1 + len(helpers))
        await self.db.pool.execute("UPDATE pets SET star=5 WHERE pet_uid=$1", helpers[-1])
        result = await self.send(729, request)
        reply = Reader(dict(result)[728])
        self.assertEqual((reply.u16(), reply.u32(), reply.u32()), (0, uid, 20003))
        self.assertEqual([Reader(p).u64() for n, p in result if n == 3138], helpers)
        self.assertEqual((await self.stack(10), await self.stack(136)), (1, 1))
        self.assertEqual(tuple(await self.db.pool.fetchrow(
            "SELECT pet_template_id,level,star,slot_index FROM pets WHERE pet_uid=$1", uid)), (20003, 61, 0, 0))
        self.assertEqual(await self.db.pool.fetchval("SELECT gold FROM characters WHERE char_id=$1",
                                                   self.char_id), 1)
        self.assertEqual(await self.db.pool.fetchval("SELECT count(*) FROM pets WHERE char_id=$1", self.char_id), 1)

    async def test_private_super_evolution_preserves_helpers_and_costs_for_shared_routes(self):
        from unittest.mock import patch

        from pet_evolution import evolution_costs, validate_route

        flags = {"MONSTER2_LAUNCH_PROFILE": "test", "LOCAL_PAYMENT_SANDBOX": "1",
                 "PAYMENT_PROVIDER": "local", "LOCAL_SUPER_EVOLUTION_RELATION_OPTIONAL": "1"}
        for slot, (source, target) in enumerate(((208, 20003), (223, 20017))):
            pet = await insert_owned_pet(self.db.pool, self.char_id, source, level=54, slot=slot)
            uid = pet["pet_uid"]
            helper = await insert_owned_pet(self.db.pool, self.char_id, 67, star=2)
            await self.db.pool.execute(
                "UPDATE pets SET development_json=$2::jsonb WHERE pet_uid=$1",
                helper["pet_uid"], json.dumps({"yoke": {"bindTo": uid}, "hpx": 3}))
            costs = evolution_costs(validate_route(source, 1))
            gold = costs[1, 0]
            for (kind, key), amount in costs.items():
                if kind == 3:
                    await self.db.grant_item(self.char_id, key, amount)
            await self.db.pool.execute("UPDATE characters SET gold=$2 WHERE char_id=$1", self.char_id, gold)
            request = Writer().u32(uid).u16(1).u8(0).bytes()
            failure = [(728, b"\x01\x00")]
            with patch.dict("os.environ", flags):
                await self.db.pool.execute("UPDATE pets SET star=5 WHERE pet_uid=$1", uid)
                self.assertEqual(await self.send(729, request), failure)
                await self.db.pool.execute("UPDATE pets SET level=55,star=4,exp=1234 WHERE pet_uid=$1", uid)
                self.assertEqual(await self.send(729, request), failure)
                await self.db.pool.execute("UPDATE pets SET star=5 WHERE pet_uid=$1", uid)
                await self.db.pool.execute("UPDATE characters SET gold=gold-1 WHERE char_id=$1", self.char_id)
                self.assertEqual(await self.send(729, request), failure)
                await self.db.pool.execute("UPDATE characters SET gold=gold+1 WHERE char_id=$1", self.char_id)
                await self.db.pool.execute(
                    "UPDATE inventory SET count=count-1 WHERE char_id=$1 AND item_id=10", self.char_id)
                self.assertEqual(await self.send(729, request), failure)
                self.assertEqual(await self.stack(10), 49)
                await self.db.grant_item(self.char_id, 10, 1)
                with patch.dict("os.environ", {"MONSTER2_LAUNCH_PROFILE": "production"}):
                    self.assertEqual(await self.send(729, request), failure)
                result = await self.send(729, request)
                reply = Reader(dict(result)[728])
                self.assertEqual((reply.u16(), reply.u32(), reply.u32()), (0, uid, target))
                self.assertNotIn(3138, dict(result))
                self.assertEqual(await self.send(729, request), failure)
            evolved = await self.db.pool.fetchrow("SELECT * FROM pets WHERE pet_uid=$1", uid)
            self.assertEqual(tuple(evolved[key] for key in
                             ("pet_template_id", "level", "star", "exp", "slot_index")),
                             (target, 55, 0, 1234, slot))
            self.assertEqual(evolved["skills_json"], pet["skills_json"])
            self.assertEqual(json.loads(await self.db.pool.fetchval(
                "SELECT development_json FROM pets WHERE pet_uid=$1", helper["pet_uid"])), {"hpx": 3})
            self.assertEqual(await self.stack(10), 0)
            self.assertEqual(await self.db.pool.fetchval(
                "SELECT gold FROM characters WHERE char_id=$1", self.char_id), 0)

    async def test_story_drop_only_award_fails_atomically_then_commits_once(self):
        # A persisted, completed objective is required before a story claim.
        await self.db.pool.executemany(
            "INSERT INTO quests(char_id,quest_id,status,progress) VALUES($1,$2,$3,$4::jsonb)",
            [(self.char_id, 2004, 1, "[1]"), (self.char_id, 2005, 0, "[1]")])
        await self.db.pool.execute("INSERT INTO inventory(char_id,item_id,count) VALUES($1,10002,$2)",
                                   self.char_id, (1 << 32) - 1)
        request = Writer().u32(2005).bytes()
        self.assertEqual(await self.send(400, request), [(726, b"\x01\x00")])
        self.assertEqual(await self.db.pool.fetch(
            "SELECT quest_id FROM quests WHERE char_id=$1 AND quest_id=20002", self.char_id), [])
        await self.db.pool.execute("UPDATE inventory SET count=0 WHERE char_id=$1 AND item_id=10002",
                                   self.char_id)
        packets = await self.send(400, request)
        reader = Reader(dict(packets)[726])
        self.assertEqual((reader.u16(), reader.u32(), reader.u8()), (0, 2005, 1))
        self.assertEqual(json.loads(reader.string()), {"elementType": "item", "elementID": 10002, "num": 2})
        reader.finish()
        self.assertIn(404, dict(packets))
        self.session = Session(self.db)
        self.session.char_id = self.char_id
        self.assertEqual(dict(await self.send(400, request))[726], dict(packets)[726])
        self.assertEqual(await self.stack(10002), 2)
        quests = dict(await self.db.pool.fetch(
            "SELECT quest_id,status FROM quests WHERE char_id=$1", self.char_id))
        self.assertEqual(quests, {2004: 1, 2005: 1, 20002: 0})

    async def test_story_gates_use_prior_full_clear_without_requiring_a_replay(self):
        await self.db.pool.executemany(
            "INSERT INTO quests(char_id,quest_id,status,progress) VALUES($1,$2,$3,$4::jsonb)",
            [(self.char_id, 2005, 1, "[1]"), (self.char_id, 20002, 0, "[0]")])
        request = Writer().u32(20002).bytes()
        self.assertEqual(await self.send(400, request), [(726, b"\x01\x00")])
        await self.db.pool.execute(
            "INSERT INTO character_adventure_clears(char_id,adventure_id,star_mask) VALUES($1,3,15)",
            self.char_id)
        self.assertEqual(await self.send(400, request), [(726, b"\x01\x00")])
        await self.db.pool.execute(
            "INSERT INTO character_adventure_clears(char_id,adventure_id,star_mask) VALUES($1,4,8)",
            self.char_id)
        packets = dict(await self.send(400, request))
        self.assertEqual(packets[726], Writer().u16(0).u32(20002).u8(0).bytes())
        self.assertIn(404, packets)
        quests = dict(await self.db.pool.fetch(
            "SELECT quest_id,status FROM quests WHERE char_id=$1", self.char_id))
        self.assertEqual(quests, {2005: 1, 20002: 1, 30004: 0, 2006: 0})

    async def test_story_self_parent_recovers_using_authored_incoming_edge(self):
        await self.db.pool.executemany(
            "INSERT INTO quests(char_id,quest_id,status,progress) VALUES($1,$2,$3,$4::jsonb)",
            [(self.char_id, 2012, 0, "[1]"), (self.char_id, 2013, 0, "[1]")])
        await self.db.pool.execute(
            """UPDATE characters SET game_values=game_values || '{"map_lock":"21-0"}'::jsonb
               WHERE char_id=$1""", self.char_id)
        request = Writer().u32(2013).bytes()
        self.assertEqual(await self.send(400, request), [(726, b"\x01\x00")])
        await self.db.pool.execute(
            "UPDATE quests SET status=1 WHERE char_id=$1 AND quest_id=2012", self.char_id)
        packets = dict(await self.send(400, request))
        self.assertEqual(packets[726], Writer().u16(0).u32(2013).u8(0).bytes())
        self.assertIn(404, packets)
        self.assertEqual(await self.send(400, request), [(726, packets[726])])
        self.assertEqual(await self.db.character_values(self.char_id, ["map_lock"]), {"map_lock": "22-0"})
        clear_quest = Writer().u32(20006).bytes()
        self.assertEqual(await self.send(400, clear_quest), [(726, b"\x01\x00")])
        await self.db.pool.execute(
            "INSERT INTO character_adventure_clears(char_id,adventure_id,star_mask) VALUES($1,8,15)",
            self.char_id)
        self.assertEqual(dict(await self.send(400, clear_quest))[726],
                         Writer().u16(0).u32(20006).u8(0).bytes())
        self.assertEqual(await self.db.character_values(self.char_id, ["map_lock"]), {"map_lock": "23-0"})

    async def test_early_guide_waits_for_its_configured_parent_on_wire(self):
        def updates(packets):
            seen = {}
            for packet_id, body in packets:
                if packet_id != 404:
                    continue
                reader = Reader(body)
                for _ in range(reader.u8()):
                    quest_id, status = reader.u32(), reader.u8()
                    reader.u64()
                    seen[quest_id] = (status, [reader.u32() for _ in range(reader.u8())])
                reader.finish()
            return seen

        await self.db.pool.executemany(
            "INSERT INTO quests(char_id,quest_id,status,progress) VALUES($1,$2,$3,'[1]')",
            [(self.char_id, 20004, 1), (self.char_id, 2010, 0),
             (self.char_id, 2014, 1), (self.char_id, 2015, 0)])
        notifications = updates(await self.send(400, Writer().u32(2010).bytes()))
        self.assertIn(20005, notifications)
        self.assertNotIn(10051, notifications)
        await self.db.pool.execute(
            "UPDATE quests SET progress='[1]' WHERE char_id=$1 AND quest_id=10051",
            self.char_id)
        self.assertNotIn(10051, updates(await self.send(785)))
        self.assertEqual(await self.send(400, Writer().u32(10051).bytes()), [(726, b"\x01\x00")])
        notifications = updates(await self.send(400, Writer().u32(2015).bytes()))
        self.assertEqual(notifications[10051], (0, [1]))
        self.assertEqual(notifications[20007], (0, [0]))
        self.assertEqual(updates(await self.send(785))[10051], (0, [1]))
        self.assertEqual(dict(await self.send(400, Writer().u32(10051).bytes()))[726],
                         Writer().u16(0).u32(10051).u8(0).bytes())

    async def test_stamina_purchase_and_daily_claim_commit_once(self):
        await self.db.pool.execute("UPDATE characters SET diamond=1000,stamina=190,vip_level=20 WHERE char_id=$1",
                                   self.char_id)
        req = Writer().vector_strings(["todayBuyPowerCount", "lastBuyPowerTime",
                                       "todayBuyGCashCount", "lastBuyGCashTime"]).bytes()
        self.assertEqual(await self.send(1242), [(991, b"\x01\x00")])
        await self.send(770, req)
        self.assertEqual((await self.send(1242))[-1], (991, b"\x00\x00"))
        self.session = Session(self.db)
        self.session.char_id = self.char_id
        self.assertEqual(await self.send(1242), [(991, b"\x01\x00")])
        self.assertEqual((await self.send(400, Writer().u32(1011).bytes()))[-1][0], 726)
        self.assertEqual(await self.send(400, Writer().u32(1011).bytes()), [(726, b"\x01\x00")])
        row = await self.db.pool.fetchrow(
            "SELECT stamina,diamond,exp,game_values FROM characters WHERE char_id=$1", self.char_id)
        self.assertEqual((row["stamina"], row["diamond"], row["exp"]), (310, 950, 400))
        self.assertEqual(json.loads(row["game_values"])["gameplay_daily"]["power"], 15)

    async def test_local_market_page_quote_paid_delivery_and_reconnect(self):
        await self.db.pool.execute('UPDATE characters SET currencies_json=$2 WHERE char_id=$1',
                                   self.char_id, '{"goldCoin":500}')
        with patch.dict(os.environ, PRIVATE):
            query = Writer().u32(17).u32(4).u32(10002).u32(1).u32(0).u32(6).string("").bytes()
            listing = Reader((await self.send(492, query))[0][1])
            self.assertEqual((listing.u16(), listing.u8()), (0, 1))
            card = json.loads(listing.string())
            self.assertEqual((card["itemID"], card["unitPrice"]), (10002, local_offers()["local:10002"]["num"]))
            purchase = Writer().string(card["productID"]).u32(2).bytes()
            self.assertEqual((await self.send(481, purchase))[-1], (471, b"\x00\x00"))
            self.session = Session(self.db)
            self.session.char_id = self.char_id
            self.assertEqual(await self.send(481, purchase), [(471, b"\x01\x00")])
            self.assertEqual(await self.stack(10002), 2)
            wallet = await self.db.character_values(self.char_id, ["goldCoin"])
            self.assertEqual(wallet["goldCoin"], 500 - 2 * card["unitPrice"])

    def test_market_catalog_covers_each_configured_book_and_all_supported_potion_sizes(self):
        from draw_expansion import compatible_books

        expected = {subtype: set(compatible_books()[kind]) for subtype, kind in ((1, 0), (2, 6), (3, 1))}
        for subtype, books in expected.items():
            visible = set()
            for start in range(0, len(books), 6):
                visible.update(row["itemID"] for row in search_local_offers(1, subtype, 0, 0, start, 6, ""))
            self.assertEqual(visible, books)
        self.assertEqual(len(expected[2]), 95)
        self.assertEqual(search_local_offers(1, 2, 20555, 0, 0, 6, "1_2_3_ATTR_COMMON")[0]["itemID"], 20555)
        self.assertEqual(search_local_offers(1, 1, 20555, 0, 0, 6, ""), [])
        materials = {offer["itemID"] for offer in local_offers().values() if offer["category"] == (17, 4)}
        self.assertTrue(set(table("GlobalConfigAddInfo")[9]["values"][:-1]) <= materials)
        self.assertTrue({131, 137, 248, 11000, 11001, 154, 157, 231, 232} <= materials)

    async def test_market_box_delivers_ss_star_material_that_only_valid_ss_targets_can_consume(self):
        await self.db.pool.execute("UPDATE characters SET level=30,currencies_json=$2::jsonb WHERE char_id=$1",
                                   self.char_id, '{"goldCoin":10000}')
        with patch.dict(os.environ, PRIVATE):
            query = Writer().u32(17).u32(4).u32(248).u32(1).u32(0).u32(6).string("").bytes()
            listing = Reader((await self.send(492, query))[0][1])
            self.assertEqual((listing.u16(), listing.u8()), (0, 1))
            card = json.loads(listing.string())
            purchase = Writer().string(card["productID"]).u32(1).bytes()
            self.assertEqual((await self.send(481, purchase))[-1], (471, b"\0\0"))
            self.assertEqual(await self.stack(248), 1)
            use = Writer().u32(248).u32(2).string("").u32(1).bytes()
            self.assertEqual([message for message, _ in await self.send(516, use)], [112, 3141, 526])
            self.assertEqual(await self.stack(248), 0)
        substitute = await self.db.pool.fetchval(
            "SELECT pet_uid FROM pets WHERE char_id=$1 AND pet_template_id=$2", self.char_id, SS_STAR_SUBSTITUTE)
        self.assertIsNotNone(substitute)
        lower, target = [await insert_owned_pet(self.db.pool, self.char_id, template, level=10, stage=5)
                         for template in (1, 116)]
        step = star_steps(116)[0]
        await self.db.grant_item(self.char_id, step.item, step.count)
        self.assertFalse(await self.db.update_primary_army(self.char_id, [substitute], []))
        self.assertIsNone(await self.db.advance_pet_training_stage(self.char_id, substitute))
        self.assertIsNone(await self.db.feed_pet_exp(self.char_id, substitute, 10002, 1, 100))
        self.assertEqual(await self.send(1596, Writer().u32(lower["pet_uid"]).u8(1).u32(substitute).bytes()),
                         [(1650, b"\x01\x00")])
        self.assertEqual(await self.stack(step.item), step.count)
        action = Writer().u32(target["pet_uid"]).u8(1).u32(substitute).bytes()
        result = await self.send(1596, action)
        self.assertEqual([message for message, _ in result], [112, 3138, 3141, 1650])
        self.assertEqual(result[-1][1], b"\0\0")
        self.assertEqual(await self.send(1596, action), [(1650, b"\x01\x00")])
        self.assertEqual(await self.stack(step.item), 0)
        pets = dict(await self.db.pool.fetch("SELECT pet_uid,star FROM pets WHERE char_id=$1", self.char_id))
        self.assertEqual(pets, {lower["pet_uid"]: 0, target["pet_uid"]: 1})

    async def test_achievement_collection_and_level_rewards(self):
        for template in (10, 11, 12):
            await insert_owned_pet(self.db.pool, self.char_id, template)
        packet = Writer().u16(1).bytes()
        self.assertEqual((await self.send(73, packet))[-1], (67, b"\x00\x00\x01\x00"))
        self.assertEqual(await self.send(73, packet), [(67, b"\x01\x00")])
        self.assertEqual(await self.send(72), [(74, b"\x00\x00\x01\x01\x00")])
        await self.db.pool.execute("UPDATE characters SET level=5 WHERE char_id=$1", self.char_id)
        first = next(row for row in table("AchievementInfo").values() if row["countFieldName"] == "zldj")
        packet = Writer().u16(first["id"]).bytes()
        self.assertEqual((await self.send(328, packet))[-1], (485, b"\0\0" + packet))
        points = await self.db.character_values(self.char_id, ["achievementpoint", "zldj"])
        self.assertEqual(points, {"achievementpoint": 50 + first["point"], "zldj": 5})

    async def test_daily_recharge_mail_uses_second_qualifying_order(self):
        bonus, repeat = normal_families()[2]
        with patch.dict(os.environ, PRIVATE):
            for sku, order in ((bonus["id"], "event-first"), (repeat["id"], "event-daily")):
                result = await self.send(90, Writer().u32(sku).string(f"local:N{sku}:{order}").bytes())
                self.assertEqual(result[-1], (89, b"\0\0"))
            listing = Reader((await self.send(978, Writer().string("0").u32(0).u16(10).bytes()))[0][1])
            self.assertEqual(listing.u16(), 0)
            messages = json.loads(listing.string())
            daily = next(message for message in messages.values() if message["_id"].startswith("local-daily:"))
            self.assertEqual(daily["mCash"], 80)
            packet = Writer().string(daily["_id"]).u16(0).bytes()
            self.assertEqual((await self.send(1054, packet))[-1], (1106, b"\0\0"))
            self.assertEqual(await self.send(1054, packet), [(1106, b"\x01\x00")])
            self.assertEqual((await self.stack(10004), await self.stack(178)), (10, 2))

    async def test_pet_training_and_relation_persist_authoritative_stats(self):
        await self.db.pool.execute("UPDATE characters SET gold=10000 WHERE char_id=$1", self.char_id)
        main, first, second = [await insert_owned_pet(self.db.pool, self.char_id, template)
                               for template in (1, 13, 15)]
        uid = main["pet_uid"]
        train = Writer().u32(uid).json_string({"hpx": 2}).bytes()
        results = await self.send(1717, train)
        self.assertEqual([message for message, _ in results], [473, 1699, 3141])
        self.assertEqual((await self.db.character_values(self.char_id, ["gold"]))["gold"], 8000)
        for slot, pet in enumerate((first, second)):
            wire = Writer().u32(uid).u16(1).u16(slot).u32(pet["pet_uid"]).bytes()
            self.assertEqual((await self.send(2010, wire))[-1], (2035, b"\0\0"))
        saved = json.loads(await self.db.pool.fetchval("SELECT development_json FROM pets WHERE pet_uid=$1", uid))
        self.assertEqual(saved["hpx"], 2)
        self.assertGreater(saved["yoke"]["yokeValues"][0], 0)
        self.assertFalse(await self.db.update_primary_army(self.char_id, [first["pet_uid"]], []))
        wire = Writer().u32(uid).u16(1).u16(0).bytes()
        self.assertEqual((await self.send(1966, wire))[-1], (1973, b"\0\0"))
        saved = json.loads(await self.db.pool.fetchval("SELECT development_json FROM pets WHERE pet_uid=$1", uid))
        self.assertEqual(saved["yoke"]["yokeValues"][0], 0)

    async def test_arena_practice_roster_and_snapshot_do_not_award_a_win(self):
        await self.db.pool.execute("UPDATE characters SET level=30 WHERE char_id=$1", self.char_id)
        pet = await insert_owned_pet(self.db.pool, self.char_id, 1, slot=0)
        with patch.dict(os.environ, PRIVATE):
            body = Reader((await self.send(277))[0][1])
            self.assertEqual((body.u16(), body.u32(), body.u8(), body.u32(), body.u32()),
                             (0, len(opponents()) + 1, 1, pet["pet_uid"], 1))
            roster = Reader((await self.send(317, Writer().u32(len(opponents()) + 1).bytes()))[0][1])
            self.assertEqual((roster.u16(), roster.u8()), (0, 3))
            npc = json.loads(roster.string())
            challenge = Writer().u32(npc["rank"]).u32(1).u8(0).bytes()
            result = Reader((await self.send(517, challenge))[0][1])
            self.assertEqual(result.u16(), 0)
            battle_id = result.string()
            self.assertTrue(battle_id.startswith("local-practice-"))
            self.assertEqual((result.u8(), json.loads(result.string())["objID"]), (1, pet["pet_uid"]))
            self.assertGreater(result.u8(), 0)
            end = Writer().string(battle_id).u32(1).vector_strings([]).bytes()
            for _ in range(2):
                self.assertEqual(await self.send(699, end), [(683, b"\x01\x00")])
            self.assertEqual((await self.db.character_values(self.char_id, ["arenascore"]))["arenascore"], 0)

            for settings in ({"LOCAL_ARENA_REPLAY_PROBE": "0"}, {"MONSTER2_LAUNCH_PROFILE": "local"}):
                with self.subTest(settings=settings), patch.dict(os.environ, settings):
                    self.assertEqual(await self.send(517, challenge), [(589, b"\x01\x00")])
                    self.assertEqual(Reader((await self.send(277))[0][1]).u16(), 0)
