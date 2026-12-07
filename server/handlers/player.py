from __future__ import annotations

import json
import logging
import re
import struct
import time

from character_values import validate_character_values, vip_info_id
from fashion_config import normalize_fashion_ids, stored_fashion_state
from protocol import Reader, Writer, success_code


def write_char_base(row, username: str) -> bytes:
    # Field order and optional-field flags mirror parseCharBaseInfo in
    # Proto_Login_Types.lua. Keep the optional sections disabled.
    now = int(time.time())
    w = Writer().string(username).string(row["name"])
    w.u8(row["gender"]).u8(1)  # gender, country
    w.u32(row["gold"]).u32(row["diamond"]).u32(0).u8(vip_info_id(row["vip_level"]))
    w.u32(0).u32(0).u32(0)  # client flags and achievement totals
    w.u8(1).u16(row["map_id"]).u32(0).u8(0)  # login country, town, team, garden
    w.u8(0).u32(0).u8(0)  # confraternity, char flags, forced location
    w.u8(0).u8(0)  # active garden, marriage
    w.u16(row["level"]).u32(row["exp"]).u16(row["stamina"]).u16(row["stamina"])
    w.u32(now).u32(0).u32(0)
    values = row["game_values"] or {}
    if isinstance(values, str): values = json.loads(values)
    curfashion = values.get("curfashion")
    if not isinstance(curfashion, str):
        from fashion_config import default_fashion_ids
        curfashion = json.dumps(default_fashion_ids(), separators=(",", ":"))
    w.string(curfashion)
    return w.bytes()


async def appoint_nickname(session, payload: bytes):
    """Validate the pre-creation nickname and release the client's waiter."""
    r = Reader(payload)
    nickname = r.string(limit=96).strip()
    valid = bool(nickname) and len(nickname.encode("utf-8")) <= 48
    if valid:
        existing = await session.db.pool.fetchval(
            "SELECT 1 FROM characters WHERE world_id=$1 AND lower(name)=lower($2) LIMIT 1",
            session.world_id, nickname,
        )
        valid = existing is None
    if valid:
        session.pending_nickname = nickname
    # MC_AppointNickName_Ack uses a WORD code, unlike most login ACKs that
    # carry Proto.parseCode (int32, string, int32).
    return 1104, Writer().u16(0 if valid else 1).bytes()


async def create_character(session, payload: bytes):
    r = Reader(payload)
    name = r.string()
    gender, country, pet_template_id, avatar = r.u8(), r.u8(), r.u8(), r.u8()
    world_id = r.i32()
    _spreader = r.string()
    fashions = normalize_fashion_ids([r.u32() for _ in range(r.u8())])
    if session.account_id is None: raise ValueError("character create before device login")
    session.world_id = world_id or session.world_id or 1
    char, pet_row = await session.db.create_character_with_pet(
        session.account_id, session.world_id, name, avatar, gender, pet_template_id,
        fashions,
    )
    session.char_id = char["char_id"]
    account = await session.db.pool.fetchrow("SELECT username FROM accounts WHERE user_id=$1", session.account_id)
    w = success_code().u32(char["char_id"]).raw(write_char_base(char, account["username"]))
    return 807, w.bytes()


async def get_character_values(session, payload: bytes):
    from adventure_exploration import TOTAL_KEY_PREFIX
    from progress import local_day
    from stamina import QUOTE_KEYS, purchases_today
    from vip_config import unlimited_shop

    r = Reader(payload)
    keys = [r.string() for _ in range(r.u8())]
    r.finish()
    if session.char_id is None:
        raise ValueError("character values requested before character selection")
    raw_values = await session.db.character_values(session.char_id, keys)
    values = validate_character_values(keys, raw_values)
    if any(key.startswith(TOTAL_KEY_PREFIX) for key in keys):
        totals = await session.db.exploration_totals(session.char_id)
        values.update({key: total for world, total in totals.items()
                       if (key := f"{TOTAL_KEY_PREFIX}{world}") in keys})
    if QUOTE_KEYS <= {key.lower() for key in keys}:
        now = int(time.time())
        lower_values = {k.lower(): v for k, v in values.items()}
        session.exchange_quotes = {kind: (session.char_id, local_day(now),
                                          purchases_today(lower_values, now, kind))
                                   for kind in ("power", "gcash")}
    if "vipShopUnlimited" in keys:
        values["vipShopUnlimited"] = unlimited_shop()
    logger = logging.getLogger("game_socket")
    logger.info("character_values_typed char_id=%s requested=%d returned=%d types=%s",
                session.char_id, len(keys), len(values),
                {key: type(value).__name__ for key, value in values.items()})
    return 747, Writer().u16(0).string(json.dumps(values, separators=(",", ":"))).bytes()


async def get_fashions(session, payload: bytes):
    r = Reader(payload); r.finish()
    if session.char_id is None:
        return 2102, Writer().u16(1).bytes()
    row = await session.db.pool.fetchrow(
        "SELECT game_values FROM characters WHERE char_id=$1", session.char_id)
    if row is None:
        return 2102, Writer().u16(1).bytes()
    values = row["game_values"] or {}
    if isinstance(values, str): values = json.loads(values)
    state = stored_fashion_state(values)
    return 2102, Writer().u16(0).string(json.dumps(state, separators=(",", ":"))).bytes()


async def set_fashions(session, payload: bytes):
    r = Reader(payload)
    count = r.u8()
    if count > 6:
        return 2109, Writer().u16(1).bytes()
    try:
        requested = [r.u32() for _ in range(count)]
        r.finish()
        from fashion_config import validate_equipped_fashions
        if session.char_id is None:
            raise ValueError("character not selected")
        async with session.db.pool.acquire() as conn:
            async with conn.transaction():
                row = await conn.fetchrow(
                    "SELECT game_values FROM characters WHERE char_id=$1 FOR UPDATE",
                    session.char_id)
                if row is None:
                    raise ValueError("character not found")
                values = row["game_values"] or {}
                if isinstance(values, str): values = json.loads(values)
                state = values.get("fashion_info")
                if isinstance(state, str): state = json.loads(state)
                current = validate_equipped_fashions(requested, state)
                state = dict(state)
                state["curFashion"] = current
                values["fashion_info"] = state
                values["curfashion"] = json.dumps(current, separators=(",", ":"))
                await conn.execute(
                    "UPDATE characters SET game_values=$2::jsonb WHERE char_id=$1",
                    session.char_id, json.dumps(values))
        encoded = json.dumps(state, separators=(",", ":"))
        return 2109, Writer().u16(0).string(encoded).bytes()
    except (ValueError, json.JSONDecodeError):
        return 2109, Writer().u16(1).bytes()


async def restore_fashions(session, payload: bytes):
    r = Reader(payload); r.finish()
    if session.char_id is None:
        return 2066, Writer().u16(1).bytes()
    async with session.db.pool.acquire() as conn:
        async with conn.transaction():
            row = await conn.fetchrow(
                "SELECT game_values FROM characters WHERE char_id=$1 FOR UPDATE", session.char_id)
            if row is None:
                return 2066, Writer().u16(1).bytes()
            values = row["game_values"] or {}
            if isinstance(values, str): values = json.loads(values)
            state = values.get("fashion_info")
            if isinstance(state, str): state = json.loads(state)
            if not isinstance(state, dict) or not isinstance(state.get("defaultFashion"), list):
                return 2066, Writer().u16(1).bytes()
            restored = dict(state, curFashion=state["defaultFashion"])
            values["fashion_info"] = restored
            values["curfashion"] = json.dumps(restored["curFashion"], separators=(",", ":"))
            await conn.execute(
                "UPDATE characters SET game_values=$2::jsonb WHERE char_id=$1",
                session.char_id, json.dumps(values))
    return 2066, Writer().u16(0).string(json.dumps(restored, separators=(",", ":"))).bytes()


async def change_character_info(session, payload: bytes):
    r = Reader(payload)
    char_id, key, content = r.u32(), r.string(limit=96), r.string(limit=4096)
    r.finish()
    normalized = key.lower()
    if normalized == "maplock":
        normalized = "map_lock"
    if (session.char_id is None or char_id != session.char_id
            or not re.fullmatch(r"[a-z0-9_]{1,64}", normalized)
            or normalized in ("fashion_info", "curfashion", "vip_local_awards", "vipshopunlimited",
                              "arena_shop", "arenascore", "local_freedom",
                              "local_unlimited_pet_storage", "local_unlimited_item_storage", "adventure_sweeps", "chest_receipts",
                              "goldcoin", "todaybuypowercount", "lastbuypowertime", "lastactionvaluechangetime",
                              "gameplay_daily", "gameplay_lifetime", "achievement_claims", "pet_achievement_claims",
                              "achievementpoint", "local_arena", "recharge_daily_mail", "recharge_campaign_claims")
            or re.fullmatch(r"seven[0-9]+", normalized)
            or normalized.startswith("first_recharge_mail_")
            or normalized.startswith(("buymarketitemnum_", "buymarketitemtime_"))):
        return 630, Writer().u16(1).bytes()
    await session.db.set_character_value(session.char_id, normalized, content)
    return 630, Writer().u16(0).bytes()


async def get_server_time(session, payload: bytes):
    return 1216, Writer().u16(0).u64(int(time.time())).raw(struct.pack("<f", 25200.0)).bytes()
