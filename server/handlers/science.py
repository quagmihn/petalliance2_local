"""Laboratory material orders and configured Main/Sub upgrades."""
import json
import random
import time
from collections import Counter

from client_config import table
from handlers.economy import wallet_update
from handlers.inventory import inventory_packets
from progress import local_day
from protocol import Reader, Writer

ACKS = {652: 646, 653: 650, 654: 656, 659: 651, 660: 661}


def orders(char_id, day, refresh):
    # Local rotation uses the three configured categories and their row weights.
    rng = random.Random(f"science:{char_id}:{day}:{refresh}")
    items = table("ItemInfo")
    rows = table("ScienceConsumeInfo").values()
    result = []
    for category in (1, 2, 3):
        valid = [row for row in rows if row["consumeType"] == category
                 and row["sciencePoint"] > 0 and row["rate"] > 0
                 and len(row["consumeItems"]) == 2 and row["consumeItems"][0] in items
                 and row["consumeItems"][1] > 0]
        result.append(rng.choices(valid, [row["rate"] for row in valid])[0]["id"])
    return result


def write_orders(body, ids, submitted):
    body.u8(len(ids))
    for order in ids:
        body.u32(order)
    body.u8(len(ids))
    for order in ids:
        body.u32(submitted.get(str(order), 0))
    return body


def next_research(config, research, star_up, max_level, max_star):
    level, star = research
    if star_up:
        if level != max_level or star >= max_star or star >= len(config["starUpSciencePoints"]):
            return None
        return (1, star + 1), config["starUpSciencePoints"][star]
    step = star * (max_level - 1) + level - 1
    if level >= max_level or step >= len(config["levelUpSciencePoints"]):
        return None
    return (level + 1, star), config["levelUpSciencePoints"][step]


async def handle(session, msg_id, payload):
    reader = Reader(payload)
    key = reader.u32() if msg_id in (653, 654, 660) else None
    count = reader.u32() if msg_id == 660 else None
    reader.finish()
    ack = ACKS[msg_id]
    fail = (ack, Writer().u16(1).bytes())
    if session.char_id is None:
        return fail
    now = int(time.time())
    day = local_day(now)
    catalog = table("ScienceInfo")
    materials = table("ScienceConsumeInfo")
    config = table("GlobalConfigAddInfo")
    max_level, max_star = config[92]["values"][0], config[93]["values"][0]
    body = Writer().u16(0)
    async with session.db.pool.acquire() as conn, conn.transaction():
        row = await conn.fetchrow("SELECT * FROM characters WHERE char_id=$1 FOR UPDATE", session.char_id)
        if row is None:
            return fail
        values = json.loads(row["game_values"])
        research = values.get("science_research", {})
        daily = values.get("science_daily", {})
        if daily.get("day") != day:
            daily = {"day": day, "refresh": 0, "submitted": {}}
        ids = orders(session.char_id, day, daily["refresh"])
        submitted = daily["submitted"]
        if msg_id == 659:
            body.u8(len(research))
            for index, (level, star) in research.items():
                body.u32(int(index)).u16(level).u16(star)
            start = day * 86400 + config[6900]["values"][0] - 25200
            return ack, write_orders(body, ids, submitted).string(str(start)).bytes()

        points = int(values.get("sciencepoint", 0))
        diamond = 0
        consumed = Counter()
        if msg_id == 660:
            if key not in ids:
                return fail
            order = materials[key]
            item, quantity = order["consumeItems"]
            previous = submitted.get(str(key), 0)
            if not 1 <= count <= quantity - previous:
                return fail
            consumed[item] += count
            points += order["sciencePoint"] * count
            submitted[str(key)] = previous + count
            write_orders(body, ids, submitted)
        elif msg_id == 652:
            prices = config[61004]["values"]
            if daily["refresh"] >= len(prices):
                return fail
            diamond = prices[daily["refresh"]]
            daily["refresh"] += 1
            daily["submitted"] = {}
            write_orders(body, orders(session.char_id, day, daily["refresh"]), {})
        else:
            node = catalog.get(key)
            if not node or row["level"] < node["openLevel"]:
                return fail
            old = research.get(str(key), (1, 0))
            upgrade = next_research(node, old, msg_id == 653, max_level, max_star)
            if upgrade is None:
                return fail
            new, price = upgrade
            if msg_id == 653 and old[1] < len(node["starUpConsumes"]):
                ingredients = materials[node["starUpConsumes"][old[1]]]["consumeItems"]
                for item, amount in zip(ingredients[::2], ingredients[1::2], strict=True):
                    consumed[item] += amount
            points -= price
            research[str(key)] = new
            body.u32(key).u16(new[0]).u16(new[1])
        if not 0 <= points <= 0xffffffff or row["diamond"] < diamond:
            return fail

        stacks = dict(await conn.fetch(
            "SELECT item_id,count FROM inventory WHERE char_id=$1 AND item_id=ANY($2::int[]) ORDER BY item_id FOR UPDATE",
            session.char_id, sorted(consumed))) if consumed else {}
        if any(stacks.get(item, 0) < amount for item, amount in consumed.items()):
            return fail
        for item, amount in consumed.items():
            stacks[item] -= amount
            await conn.execute("UPDATE inventory SET count=$3 WHERE char_id=$1 AND item_id=$2",
                               session.char_id, item, stacks[item])
        counters = {"sciencepoint": points,
                    "sciencelevel": sum(level - 1 + star * max_level for level, star in research.values())}
        if msg_id == 652:
            counters.update(resetscienceconsumetime=now, resetscienceconsumenum=daily["refresh"])
        updated = await conn.fetchrow(
            """UPDATE characters SET diamond=diamond-$2,game_values=game_values || $3::jsonb
               WHERE char_id=$1 RETURNING *""", session.char_id, diamond, json.dumps({
                **counters, "science_daily": daily, "science_research": research}))
    return [*inventory_packets(stacks.items()), wallet_update(updated, counters), (ack, body.bytes())]
