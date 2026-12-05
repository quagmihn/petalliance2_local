from __future__ import annotations

import json
import logging
import time
from client_config import table as client_table
from adventure_config import (TOOL_USED_OFFSET, adventure_disposable_claims, adventure_tools,
                              npc_reward_plan, obstruction_skills, pickup_reward_plan, pickup_types,
                              scene_cells, scene_npc, scene_pickup, verified_adventure_goals)

from protocol import Reader, Writer
from quest_config import load_quests

_QUEST_CONFIG = None
log = logging.getLogger("game_socket.quest")

# Generic protocol failure ACK returned when no startup/empty-state handler owns a
# gameplay request. The body carries failure code 1 (Proto-style success code 0).
UNHANDLED_REQUEST_FAILURE_ACK = (0, Writer().u16(1).bytes())


def _quests():
    global _QUEST_CONFIG
    if _QUEST_CONFIG is None:
        _QUEST_CONFIG = load_quests()
    return _QUEST_CONFIG

# request_id -> (ack_id, body factory). These are the serialized empty states
# expected by LoginMsgMgr's initial, strictly sequential request chain.
EMPTY_STARTUP_ACKS = {
    1074: (1109, lambda: Writer().u16(0).vector_strings([]).string("").bytes()), # explore
    1338: (1433, lambda: Writer().u16(0).string("{}").bytes()),                 # map events
    806: (676, lambda: Writer().u16(0).string("").bytes()),                     # signin
    324: (320, lambda: Writer().i32(0).string("").i32(0).u8(0).bytes()),        # bulletin list
    18: (17, lambda: Writer().u16(0).bytes()),                                   # tower recovery
    55: (54, lambda: Writer().u16(0).u32(0).bytes()),                            # pet wiki
    96: (97, lambda: Writer().u16(0).u8(0).bytes()),                             # wishing trees
    69: (70, lambda: Writer().u16(0).u8(0).bytes()),                             # potentials
    347: (253, lambda: Writer().u16(0).u32(0).bytes()),                          # friends
    2999: (2997, lambda: Writer().u16(0).u32(0).string("").bytes()),             # current adventure
    3104: (3106, lambda: Writer().i32(0).string("").i32(0).u8(0).u32(1).bytes()), # month card
    412: (410, lambda: Writer().u16(0).u64(0).bytes()),                           # world open time
    659: (651, lambda: Writer().u16(0).u8(0).u8(0).u8(0).string("").bytes()),    # science data
    446: (450, lambda: Writer().u16(0).u32(0).u32(0).u32(0).u32(0).u32(0).bytes()), # world boss
    785: (26, lambda: Writer().u16(0).u32(0).bytes()),                            # quest list
}


async def adventure_clear_notifications(session):
    rows = await session.db.adventure_clears(session.char_id, include_sweeps=True)
    entries = [json.dumps({key: value for key, value in row.items() if not key.startswith("qc") or value},
                          separators=(",", ":")) for row in rows]
    return [(1749, Writer().vector_strings(entries[start:start + 32]).bytes())
            for start in range(0, len(entries), 32)]


async def quick_clear_adventure(session, payload):
    from adventure_sweep import sweep
    from handlers.inventory import award_strings, reward_packets
    from reward_config import RewardConfigError

    reader = Reader(payload)
    adventure_id, clear_type, count = reader.u32(), reader.u32(), reader.u32()
    operation = reader.string(limit=40) if reader.pos < len(payload) else None
    reader.finish()
    error = (1741, Writer().u16(1).bytes())
    if session.char_id is None or clear_type != 0:
        return error
    try:
        result = await sweep(session.db, session.char_id, adventure_id, count, operation)
    except RewardConfigError as exc:
        log.warning("sweep_rejected adventure_id=%s reason=%s", adventure_id, exc)
        return error
    if result is None:
        return error
    state = result["state"]
    notices = reward_packets(state) if state else []
    notices.append((1749, Writer().vector_strings([json.dumps(result["clear"], separators=(",", ":"))]).bytes()))
    notices.append((1741, Writer().u16(0).vector_strings(award_strings(result["awards"])).bytes()))
    log.info("sweep char_id=%s adventure_id=%s requested_count=%s replay=%s daily_total=%s",
             session.char_id, adventure_id, count, state is None, result["clear"]["qcTimes"])
    return notices


async def get_finished_adventures(session, payload: bytes):
    Reader(payload).finish()
    if session.char_id is None:
        return 3081, Writer().u16(1).u32(0).bytes()
    notifications = await adventure_clear_notifications(session)
    count = sum(body[0] for _, body in notifications)
    return [(3081, Writer().u16(0).u32(count).bytes()), *notifications]


async def claim_exploration_milestone(session, payload: bytes):
    from adventure_exploration import claim_key
    from handlers.inventory import award_strings, reward_packets

    reader = Reader(payload)
    milestone_id = reader.u32()
    reader.finish()
    result = await session.db.claim_exploration_milestone(session.char_id, milestone_id) if session.char_id else None
    if result is None:
        return 377, Writer().u16(1).bytes()
    state, rewards = result
    marker = Writer().string(json.dumps({claim_key(milestone_id): 1})).bytes()
    return [*reward_packets(state), (473, marker), (377, Writer().u16(0).vector_strings(award_strings(rewards)).bytes())]


async def get_exploration_claims(session, payload: bytes):
    Reader(payload).finish()
    if session.char_id is None:
        return 381, Writer().u16(1).bytes()
    claims = await session.db.claimed_exploration_milestones(session.char_id)
    writer = Writer().u16(0).u8(len(claims))
    for milestone_id in claims:
        writer.u32(milestone_id)
    return 381, writer.bytes()


async def create_adventure(session, payload: bytes):
    r = Reader(payload)
    adventure_id = r.u32()
    r.finish()
    cells = scene_cells(adventure_id)
    if not cells:
        return 3080, Writer().u16(1).bytes()
    if session.char_id is not None:
        await session.db.start_adventure(session.char_id, adventure_id, resume=True)
    fired = await session.db.fired_adventure_event_ids(session.char_id, adventure_id) if session.char_id else set()
    claims = await session.db.claimed_adventure_cells(session.char_id, adventure_id) if session.char_id else set()
    run_claims = (await session.db.claimed_adventure_cells(session.char_id, adventure_id, active_run=True)
                  if claims else set())
    won = await session.db.completed_adventure_battle_cells(session.char_id, adventure_id) if session.char_id else set()
    claimed_events = adventure_disposable_claims(cells, claims)
    disposable = client_table("DisposableInfo")
    events = []
    for scene in cells:
        event_id, event_type = scene["event"], scene["eventType"]
        cell = (scene["floor"], scene["eventY"], scene["eventX"])
        if event_type in (2, 8) and scene["id"] in won:
            # Target 99 normally clears the map as soon as the battle ends.
            event_id, event_type = (2, 4) if scene["target"] == "99" else (0, 0)
        elif (event_type == 3 and -scene["id"] in fired
                or event_type == 1 and (-(TOOL_USED_OFFSET + scene["id"]) in fired
                                       or cell in run_claims
                                       or pickup_types().get(event_id) == 4 and cell in claims)):
            event_id, event_type = 0, 0
        elif event_type == 21 and event_id in disposable:
            finished = disposable[event_id]
            if finished["eventType"] == 1:
                claimed = cell in claims
            elif finished["eventType"] in (2, 8) and scene["id"] in won:
                claimed = True
            else:
                condition = finished["conditionID"]
                linked = disposable.get(condition, {})
                claimed = event_id in fired and (linked.get("eventType") != 1 or condition in claimed_events)
            if claimed:
                event_id, event_type = finished["finishEvent"], finished["finishEventType"]
                if scene["id"] in won and scene["target"] == "99" and event_type == 0:
                    event_id, event_type = 2, 4
        events.append({
            "sceneID": scene["id"], "flo": scene["floor"],
            "eventID": event_id, "x": scene["eventX"],
            "y": scene["eventY"], "type": event_type,
        })
    state = {"advID": adventure_id, "events": events, "npcShop": []}
    cleared_obstacles = {-event_id for event_id in fired if event_id < 0}
    if run_claims or won or cleared_obstacles:
        state["restoredGoals"] = [
            count for count, _ in verified_adventure_goals(adventure_id, run_claims, won, cleared_obstacles)]
    session.current_adventure_id = adventure_id
    return 3080, Writer().u16(0).u32(adventure_id).string(json.dumps(state, separators=(",", ":"))).bytes()


async def get_adventure_award(session, payload: bytes):
    from handlers.inventory import award_strings, reward_packets
    from reward_config import RewardConfigError, roll_drop

    r = Reader(payload)
    floor, col, row = r.u32(), r.u32(), r.u32()
    r.finish()
    adventure_id = getattr(session, "current_adventure_id", None)
    if adventure_id is None and session.char_id is not None:
        adventure_id = await session.db.current_adventure_id(session.char_id)
    if adventure_id is None and session.char_id is not None:
        # Retry-safe resolution: after returning to the world map and re-entering
        # exploration the client may resume an awarded cell against the retained run.
        adventure_id = await session.db.latest_adventure_id(session.char_id)
    error = 3079, Writer().u16(1).bytes()
    if session.char_id is None or adventure_id is None:
        return error
    scene = next((entry for entry in scene_cells(adventure_id)
                  if entry["floor"] == floor
                  # Client convertToCoord returns (row, col), then serializes
                  # field=col,row=row; SceneInfo stores eventX as row, eventY as col.
                  and entry["eventX"] == row and entry["eventY"] == col), None)
    if scene is None:
        return error
    pickup, disposable = scene_pickup(scene)
    if disposable is None and pickup in adventure_tools():
        accepted = await session.db.adventure_tool(session.char_id, adventure_id, scene["id"])
        return 3079, (Writer().u16(0).vector_strings([]).bytes() if accepted
                      else Writer().u16(1).bytes())
    category = pickup_types().get(pickup)
    npc = scene_npc(scene) if pickup is None else None
    try:
        if npc:
            kind, goal = npc
            if kind not in (1, 2) or (kind == 1 and goal is None):
                return error
            rewards = roll_drop(npc_reward_plan(scene["award"]), 1) if scene["award"] > 0 else []
            result = await session.db.claim_adventure_cell(
                session.char_id, adventure_id, floor, col, row, rewards, npc_goal=goal if kind == 1 else None)
        else:
            if category not in (2, 3, 4, 5, 6) or (category != 4 and scene["award"] <= 0):
                return error
            rewards = roll_drop(pickup_reward_plan(scene, disposable), 1) if scene["award"] else []
            result = await session.db.claim_adventure_cell(
                session.char_id, adventure_id, floor, col, row, rewards)
    except RewardConfigError as exc:
        log.warning("adventure_pickup_rejected adventure_id=%s scene_id=%s reason=%s",
                    adventure_id, scene["id"], exc)
        return error
    if result is None:
        return error
    awards, state = result
    ack = 3079, Writer().u16(0).vector_strings(award_strings(awards)).bytes()
    log.info("adventure_pickup char_id=%s adventure_id=%s floor=%s scene_id=%s event_id=%s category=%s replay=%s",
             session.char_id, adventure_id, floor, scene["id"], pickup if npc is None else scene["event"],
             category if npc is None else "npc", state is None)
    notices = reward_packets(state) if state is not None else []
    return [*notices, ack] if notices else ack


async def fire_adventure_events(session, payload: bytes):
    """Acknowledge only event IDs belonging to the active configured map."""
    r = Reader(payload)
    adventure_id = r.u32()
    count = r.u8()  # Proto.writeVector serializes its size as a BYTE.
    if count > 64:
        raise ValueError("adventure event vector too large")
    event_ids = [r.u32() for _ in range(count)]
    r.finish()
    if session.char_id is None or adventure_id <= 0 or not event_ids:
        return 5, Writer().u16(1).bytes()
    known_events = {
        int(scene["event"]) for scene in scene_cells(adventure_id) if int(scene["event"]) != 0
    }
    if any(event_id not in known_events for event_id in event_ids):
        return 5, Writer().u16(1).bytes()
    if not await session.db.record_adventure_events(session.char_id, adventure_id,
                                                     sorted(set(event_ids))):
        return 5, Writer().u16(1).bytes()
    return 5, Writer().u16(0).bytes()


async def adventure_use_skill(session, payload: bytes):
    r = Reader(payload)
    source_id, scene_id = r.u32(), r.u32()
    error = 746, Writer().u16(1).bytes()
    # The local APK includes the active Adventure and interaction kind.
    if session.char_id is None or len(payload) - r.pos != 8:
        return error
    adventure_id, kind = r.u32(), r.u32()
    cells = {cell["id"]: cell for cell in scene_cells(adventure_id)}
    target = cells.get(scene_id)
    if not target or target["eventType"] != 3:
        return error
    accepted = False
    if kind == 2 and source_id == 0:
        families = obstruction_skills().get(target["event"], ())
        accepted = bool(families and await session.db.clear_skill_obstacle(
            session.char_id, adventure_id, scene_id, families))
    elif kind == 1:
        source = cells.get(source_id)
        if (source and source["eventType"] == 1
                and adventure_tools().get(source["event"]) == (3, target["event"])):
            accepted = await session.db.adventure_tool(session.char_id, adventure_id, source_id, scene_id)
    log.info("adventure_interaction char_id=%s adventure_id=%s scene_id=%s kind=%s accepted=%s",
             session.char_id, adventure_id, scene_id, kind, accepted)
    return 746, Writer().u16(0 if accepted else 1).bytes()


async def finish_adventure(session, payload: bytes):
    """Persist failure exits or grant configured rewards for a cleared adventure."""
    r = Reader(payload)
    star = r.u16()
    r.finish()
    if session.char_id is None:
        return 2995, Writer().u16(1).bytes()
    adventure_id = getattr(session, "current_adventure_id", None)
    if adventure_id is None:
        adventure_id = await session.db.current_adventure_id(session.char_id)
    if adventure_id is None:
        adventure_id = await session.db.latest_adventure_id(session.char_id)
    adventure = client_table("AdventureInfo").get(adventure_id) if adventure_id else None
    if adventure is None:
        return 2995, Writer().u16(1).bytes()
    rewards = []
    if star:
        # SearchingFuncMgr sets bit 8 only after the dungeon clear event.
        if not 8 <= star <= 15:
            return 2995, Writer().u16(1).bytes()
        exp = int(adventure.get("Exp_rewards", 0))
        if exp > 0:
            rewards.append({"kind": "exp", "id": 0, "num": exp})
        reward_id = int(adventure.get("rewards", 0))
        from reward_config import RewardConfigError, drop_plan, roll_drop
        try:
            rewards.extend(roll_drop(drop_plan(reward_id), 1))
        except RewardConfigError as exc:
            log.warning("adventure_clear_reward_rejected id=%s reason=%s", adventure_id, exc)
            return 2995, Writer().u16(1).bytes()
    completed = await session.db.finish_adventure(session.char_id, adventure_id, star, rewards)
    if completed is None:
        return 2995, Writer().u16(1).bytes()
    encoded, quest_updates = completed
    awards = []
    for value in encoded:
        reward = json.loads(value) if isinstance(value, str) else value
        awards.append(json.dumps({"elementType": reward["kind"],
                                  "elementID": reward["id"], "num": reward["num"]},
                                 separators=(",", ":")))
    ack = 2995, Writer().u16(0).vector_strings(awards).bytes()
    return [ack, *quest_notifications(quest_updates)] if quest_updates else ack


def quest_notifications(entries):
    now = int(time.time())
    for start in range(0, len(entries) or 1, 255):
        batch = entries[start:start + 255]
        ntf = Writer().u8(len(batch))
        for quest_id, status, progress in batch:
            write_quest_data(ntf, quest_id, status, now, progress)
        yield 404, ntf.bytes()


def write_quest_data(writer, quest_id, status, now, progress):
    writer.u32(quest_id).u8(status).u64(now).u8(len(progress))
    for value in progress:
        writer.u32(int(value))


async def quest_entries(session, config):
    rows = await session.db.pool.fetch(
        "SELECT quest_id,status,progress FROM quests WHERE char_id=$1 ORDER BY quest_id",
        session.char_id,
    )
    committed = {row["quest_id"] for row in rows if row["status"] == 1}
    entries = []
    for row in rows:
        quest = config.get(row["quest_id"])
        if row["status"] == 0 and quest and quest.defer_until_parent and quest.parent_id not in committed:
            continue
        progress = row["progress"]
        if isinstance(progress, str):
            progress = json.loads(progress)
        if isinstance(progress, dict):
            progress = progress.get("progressList", [])
        entries.append((row["quest_id"], row["status"], progress if isinstance(progress, list) else []))
    return entries


async def get_quests(session, payload: bytes):
    from handlers.progression import daily_rows, values_for

    entries = []
    if session.char_id is not None:
        config = _quests()
        await session.db.repair_completed_quest_unlocks(session.char_id, config)
        await session.db.ensure_first_quest_for_level_one(session.char_id)
        entries = await quest_entries(session, config)
    if session.char_id is not None and hasattr(session, "daily_entries") and hasattr(session.db, "character_values"):
        session.daily_entries = daily_rows(await values_for(session), time.time())
        daily_ids = {entry[0] for entry in session.daily_entries}
        entries = [entry for entry in entries if entry[0] not in daily_ids] + session.daily_entries
    ack = Writer().u16(0).u32(len(entries)).bytes()
    return [(26, ack), *quest_notifications(entries)]


async def get_home(session, payload: bytes):
    r = Reader(payload)
    char_id = r.u32()
    r.finish()
    home = await session.db.home_state(char_id)
    if home is None:
        return 32, Writer().u16(1).bytes()
    encoded = json.dumps(home, ensure_ascii=False, separators=(",", ":"))
    return 32, Writer().u16(0).string(encoded).u32(char_id).bytes()


async def update_quest(session, payload: bytes):
    """Persist configured quest progress only when supported server evidence exists."""
    r = Reader(payload)
    quest_id, _status, _updated_at = r.u32(), r.u8(), r.u64()
    count = r.u8()
    if count > 16:
        raise ValueError("quest progress vector too large")
    progress = [r.u32() for _ in range(count)]
    r.finish()
    config = _quests().get(quest_id)
    amount = config.objectives[0].amount if config and len(config.objectives) == 1 else 0
    ok = (session.char_id is not None and amount > 0
          and await session.db.update_configured_tutorial_progress(
              session.char_id, quest_id, progress, amount))
    ack = 3132, Writer().u16(0 if ok else 1).bytes()
    if ok and config.objectives[0].event_type == 18:
        from battle_group_config import world_map_event_types

        if world_map_event_types().get(config.objectives[0].final_id) == 2:
            row = await session.db.pool.fetchrow(
                "SELECT status,progress FROM quests WHERE char_id=$1 AND quest_id=$2",
                session.char_id, quest_id)
            if row:
                # The gift callback only waits for 3132. Notification 767
                # drives the client's normal hidden-quest commit and unlock.
                notice = Writer()
                write_quest_data(notice, quest_id, row["status"], int(time.time()), json.loads(row["progress"]))
                return [ack, (767, notice.bytes())]
    return ack


async def commit_quest(session, payload: bytes):
    r = Reader(payload)
    quest_id = r.u32()
    r.finish()
    from handlers.progression import daily_claim, daily_missions
    if quest_id in daily_missions():
        return await daily_claim(session, quest_id)
    config = _quests()
    quest = config.get(quest_id)
    ok, children, awards, pet_payloads = False, [], [], []
    if session.char_id is not None and quest is not None:
        from reward_config import RewardConfigError, drop_plan, resolve_reward, roll_drop
        try:
            configured_rewards = []
            if quest.award_id in client_table("RewardInfo"):
                # Historical releases used RewardInfo for these overlapping IDs.
                # Keep their established rewards while resolving DropInfo-only quests.
                configured_rewards = [resolve_reward(quest.award_id)]
            elif quest.award_id:
                configured_rewards = roll_drop(drop_plan(quest.award_id), 1)
        except RewardConfigError as exc:
            log.warning("quest_reward_config_rejected char_id=%s quest_id=%s award_id=%s reason=%s",
                        session.char_id, quest_id, quest.award_id, exc)
            return 726, Writer().u16(1).bytes()
        ok, children, awards, pet_payloads = await session.db.commit_configured_tutorial_quest(
            session.char_id, quest, config, configured_rewards)
    if not ok:
        return 726, Writer().u16(1).bytes()
    wire_awards = [json.dumps({"elementType": row["kind"], "elementID": row["id"],
                               "num": row["num"]}, separators=(",", ":"))
                   for row in awards]
    responses = []
    for pet_payload in pet_payloads:
        pet = json.loads(pet_payload)
        responses.append((3141, Writer().u64(pet["objID"]).string(pet_payload).bytes()))
    item_ids = sorted({int(row["id"]) for row in awards if row["kind"] == "item"})
    if item_ids:
        from handlers.inventory import item_counts_update

        counts = await session.db.pool.fetch(
            "SELECT item_id,count FROM inventory WHERE char_id=$1 AND item_id=ANY($2::int[])",
            session.char_id, item_ids)
        responses.append(item_counts_update((row["item_id"], row["count"]) for row in counts))
    if any(row["kind"] in ("g_cash", "m_cash", "goldCoin") for row in awards):
        from handlers.economy import wallet_update
        wallet = await session.db.pool.fetchrow(
            "SELECT * FROM characters WHERE char_id=$1",
            session.char_id)
        responses.append(wallet_update(wallet))
    ack = Writer().u16(0).u32(quest_id).vector_strings(wire_awards).bytes()
    responses.append((726, ack))
    newly_eligible = [q.quest_id for q in config.values()
                      if q.defer_until_parent and q.parent_id == quest_id]
    if newly_eligible or any(config[child_id].defer_until_parent for child_id in children):
        active = {entry[0]: entry for entry in await quest_entries(session, config) if entry[1] == 0}
        updates = [active[child_id] for child_id in dict.fromkeys(children + newly_eligible)
                   if child_id in active]
    else:
        updates = [
            (child_id, 0, [0] * len(config[child_id].objectives)) for child_id in children
        ]
    if updates:
        responses.extend(quest_notifications(updates))
    return responses


async def startup_empty_ack(session, msg_id: int, payload: bytes):
    entry = EMPTY_STARTUP_ACKS.get(msg_id)
    if entry is None:
        # Fail closed: a gameplay request the router did not map must still receive a
        # failure ACK. Returning no answer leaves the client blocking in its request
        # waiter forever, which stalls quest guidance and gameplay UI flows.
        return UNHANDLED_REQUEST_FAILURE_ACK
    ack_id, make_body = entry
    return ack_id, make_body()
