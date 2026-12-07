from __future__ import annotations

import json
import logging
import re
from functools import cache

from character_values import vip_info_id
from client_config import ROOT, text_table
from fashion_config import stored_fashion_state
from protocol import ProtocolDecodeError, Reader, Writer


log = logging.getLogger("game_socket")
TOWN_MAPS = frozenset(
    str(path.relative_to(ROOT / "apk_raw/unpacked/assets/res"))
    for pattern in ("town_[0-9][0-9].csb", "lab_01.csb")
    for path in (ROOT / "apk_raw/unpacked/assets/res/Map/TownMap").glob(pattern)
)


def town_position(data):
    map_resource, position = data.get("mapres"), data.get("posx")
    if (isinstance(map_resource, str) and map_resource in TOWN_MAPS
            and type(position) in (int, float) and (position == -999 or 0 <= position <= 100_000)
            and isinstance(data.get("nickname"), str)):
        return map_resource, position
    return None


@cache
def world_route_nodes():
    return {(int(row[0]), int(row[1])) for row in text_table("map_node.txt")[1:]}


def world_position(data):
    required = {"mapid", "startP", "endP", "nickname"}
    if not required <= data.keys() <= required | {"level", "playerSkin", "petID", "king"}:
        return None
    world, start, end = (data[key] for key in ("mapid", "startP", "endP"))
    if (all(type(value) is int for value in (world, start, end))
            and isinstance(data["nickname"], str)
            and (world, start) in world_route_nodes() and (world, end) in world_route_nodes()):
        return world, start, end
    return None


async def send_chat(session, payload: bytes):
    """Track local position notifications carried over the client's chat protocol."""
    r = Reader(payload)
    recipient, channel, content = r.string(), r.string(), r.string()
    r.finish()
    if (session.char_id is not None and recipient == "" and channel == session.channel
            and re.fullmatch(r"zhucheng_[0-9]{1,5}", channel)):
        try:
            data = json.loads(content)
        except (ValueError, RecursionError):
            data = None
        if isinstance(data, dict):
            position = town_position(data)
            if position is not None:
                new_position = None if position[1] == -999 else position
                moved = session.town_position != new_position
                session.town_position = new_position
                log.info("town_position char_id=%s channel=%s resource=%s x=%s changed=%s",
                         session.char_id, channel, *position, moved)
                return 35, Writer().u16(0).bytes()
            route = world_position(data)
            if route is not None:
                session.world_position = route
                log.info("world_position char_id=%s channel=%s world=%s start=%s end=%s",
                         session.char_id, channel, *route)
                return 35, Writer().u16(0).bytes()
    # There is no chat relay/storage in this offline backend. Return the
    # protocol error code instead of claiming a message was delivered.
    log.info(
        "chat_rejected connection_id=%s session_id=%s account_id=%s char_id=%s "
        "request_id=45 response_id=35 recipient_char_id=%s reason=relay_unavailable",
        getattr(session, "connection_id", None), getattr(session, "session_id", None),
        getattr(session, "account_id", None), session.char_id,
        recipient if recipient.isascii() and recipient.isdecimal() and len(recipient) <= 20 else None,
    )
    return 35, Writer().u16(1).bytes()


async def change_channel(session, payload: bytes):
    """Join the requested chat channel and ACK using Proto_Chat's schema."""
    r = Reader(payload)
    channel, data = r.string(), r.string()
    r.finish()
    if not channel:
        raise ProtocolDecodeError("CG_CHANGECHANNEL_REQ has an empty channel")
    # The private server has no cross-world chat service. Retain the requested
    # channel on this live session so later chat traffic can be scoped to it.
    session.channel = channel
    session.channel_data = data
    session.town_position = None
    session.world_position = None
    return 386, Writer().u16(0).string(channel).bytes()


async def get_friend_detail(session, payload: bytes):
    """Return the selected character's profile for the wardrobe entry point."""
    r = Reader(payload)
    friend_id = r.string()
    r.finish()
    if not friend_id:
        raise ProtocolDecodeError("CG_GETFRIENDDETAIL_REQ has an empty friend ID")
    error = 1261, Writer().u16(1).bytes()
    if session.char_id is None or friend_id != str(session.char_id):
        return error
    row = await session.db.pool.fetchrow(
        """SELECT c.name,c.level,c.vip_level,c.game_values,
                  (SELECT count(*) FROM pets WHERE char_id=c.char_id) AS owned_pets,
                  (SELECT count(DISTINCT pet_template_id) FROM pets WHERE char_id=c.char_id) AS pet_species
           FROM characters c WHERE c.char_id=$1""", session.char_id,
    )
    if row is None:
        return error
    values = json.loads(row["game_values"])
    detail = {
        "charID": session.char_id, "nickname": row["name"], "level": row["level"],
        "vipLevel": vip_info_id(row["vip_level"]), "charSign": values.get("charsign", ""),
        "pets.num": row["owned_pets"], "diffPets.num": row["pet_species"],
        "lifeSkill": {"career": values.get("lifeskillcareer", 0), "level": values.get("lifeskilllevel", 0)},
        "fashion": {"curFashion": stored_fashion_state(values)["curFashion"]},
    }
    return 1261, Writer().u16(0).string(json.dumps(detail, separators=(",", ":"))).bytes()
