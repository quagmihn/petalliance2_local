"""Configured diamond exchanges, stamina regeneration, and purchase quotes."""
import json
import time

from character_values import vip_info_id
from client_config import table
from local_play import enabled
from progress import local_day, record

QUOTE_KEYS = {"todaybuypowercount", "lastbuypowertime", "todaybuygcashcount", "lastbuygcashtime"}
FLAGS = {"power": "LOCAL_UNLIMITED_STAMINA_PURCHASES", "gcash": "LOCAL_UNLIMITED_GOLD_PURCHASES"}


def purchases_today(values, now, kind="power"):
    timestamp = values.get(f"lastbuy{kind}time", 0)
    if type(timestamp) is not int or not timestamp or local_day(now) != local_day(timestamp):
        return 0
    return max(0, int(values.get(f"todaybuy{kind}count", 0)))


def purchase_offer(kind, count, vip_level):
    vip = table("VipInfo").get(vip_info_id(vip_level))
    is_gold = kind == "gcash"
    if not vip or (count >= vip["goldTimes" if is_gold else "buyPower"] and not enabled(FLAGS[kind])):
        return None
    offers = table("GoldPointInfo" if is_gold else "BuyPowerInfo")
    index = min(count + 1, max(offers)) if enabled(FLAGS[kind]) else count + 1
    return offers.get(index)


def balance_at(row, values, now):
    maximum = table("ExperienceInfo")[row["level"]]["limitPower"]
    stored = row["stamina"]
    timestamp = values.get("lastactionvaluechangetime", int(row["created_at"].timestamp()))
    if type(timestamp) is not int or timestamp <= 0 or timestamp > now:
        timestamp = now
    if stored >= maximum:
        return stored, now
    seconds = table("GlobalConfigAddInfo")[4]["values"][0]
    gained = min(maximum - stored, (now - timestamp) // seconds)
    updated = stored + gained
    return updated, (now if updated == maximum else timestamp + seconds * gained)


async def purchase(db, char_id, quote, kind, expected_count):
    now = int(time.time())
    if not quote or quote[:2] != (char_id, local_day(now)):
        return None
    async with db.pool.acquire() as conn, conn.transaction():
        row = await conn.fetchrow("SELECT * FROM characters WHERE char_id=$1 FOR UPDATE", char_id)
        if not row:
            return None
        values = json.loads(row["game_values"])
        count = purchases_today(values, now, kind)
        if count != quote[2] or (expected_count is not None and count != expected_count) or count >= 0xffffffff:
            return None
        offer = purchase_offer(kind, count, row["vip_level"])
        if not offer:
            return None
        updates = {f"todaybuy{kind}count": count + 1, f"lastbuy{kind}time": now}
        gold, stamina = row["gold"], row["stamina"]
        if kind == "gcash":
            from handlers.progression import potential_bonus

            cost = offer["jewel"]
            gold += offer["gold"] + potential_bonus(values, "gold")
        else:
            cost = offer["cost"]
            stamina, _ = balance_at(row, values, now)
            stamina += offer["power"]
            updates["lastactionvaluechangetime"] = now
        if row["diamond"] < cost or gold > 0xffffffff or stamina > 0xffff:
            return None
        row = await conn.fetchrow(
            """UPDATE characters SET diamond=diamond-$2,stamina=$3,gold=$4,game_values=game_values || $5::jsonb
               WHERE char_id=$1 RETURNING *""", char_id, cost, stamina, gold, json.dumps(updates))
        if kind == "power":
            await record(conn, char_id, "STAMINA_PURCHASED", now=now)
    # Legacy empty frames have no replay identity. A fresh popup quote is required.
    next_quote = (char_id, local_day(now), count + 1) if expected_count is not None else None
    return row, updates, next_quote
