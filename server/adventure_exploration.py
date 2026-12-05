"""Local Exploration totals and the target client's configured milestones."""

from collections import defaultdict
from functools import cache

from client_config import table, text_table
from reward_config import resolve_award_element

CLEAR_FLAG = 1 << 3
OBJECTIVE_FLAGS = (1 << 0, 1 << 1, 1 << 2)
TOTAL_KEY_PREFIX = "exploration_stars_"


def crown_flags_to_star_mask(crowns):
    return sum(flag for flag, earned in zip(OBJECTIVE_FLAGS, crowns, strict=True) if earned)


def star_mask_to_crown_flags(mask):
    return tuple(bool(mask & flag) for flag in OBJECTIVE_FLAGS)


def count_completed_stars(mask):
    return sum(star_mask_to_crown_flags(mask)) if mask & CLEAR_FLAG else 0


@cache
def stages_by_world():
    # WorldMapInfo.getSearchInfoByID uses type-2 nodes and the first map column.
    stages = table("AdventureInfo")
    worlds = defaultdict(set)
    for world, _, kind, adventure, *_ in text_table("map_node.txt")[1:]:
        if kind != "2":
            continue
        base = int(adventure)
        for mode in range(stages[base]["diffcultType"]):
            stage_id = base + mode * 10000
            if stage_id in stages:
                worlds[int(world)].add(stage_id)
    return {world: frozenset(ids) for world, ids in worlds.items()}


def world_totals(masks):
    return {world: sum(count_completed_stars(masks.get(stage, 0)) for stage in ids)
            for world, ids in stages_by_world().items()}


@cache
def milestones():
    rows = table("MapStarAward")
    for row in rows.values():
        if row["bMapID"] not in stages_by_world() or row["needStar"] <= 0:
            raise ValueError(f"invalid Exploration milestone {row['id']}")
        milestone_rewards(row["id"])
    return rows


@cache
def milestone_rewards(milestone_id):
    row = table("MapStarAward")[milestone_id]
    return tuple(resolve_award_element(element, quantity) for element, quantity in
                 zip(row["awardElements"], row["awardElementNums"], strict=True))


def claim_key(milestone_id):
    return f"msa_{milestone_id}"


def is_claimed(value):
    return value in (1, "1")
