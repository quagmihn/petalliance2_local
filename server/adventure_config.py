"""Resolve the authored floor cells for an Adventure ID."""
from collections import defaultdict
from functools import cache

import re

from client_config import table, text_table

TOOL_PICKED_OFFSET = 1_000_000
TOOL_USED_OFFSET = 2_000_000

@cache
def _by_adventure():
    groups = defaultdict(list)
    for cell in table("SceneInfo").values():
        groups[cell["number"]].append(cell)
    return {key: tuple(sorted(cells, key=lambda cell: (cell["floor"], cell["id"])))
            for key, cells in groups.items()}


@cache
def scene_cells(adventure_id):
    adventure = table("AdventureInfo").get(adventure_id)
    if adventure is None or len(adventure["floorsizes"]) != adventure["floor"]:
        return ()
    cells = _by_adventure().get(adventure_id, ())
    # AdventureInfo.scene is read into fieldType in the Lua renderer.
    # SceneInfo.number is the Adventure ID and owns each cell and event.
    expected = {
        (floor, row, col)
        for floor, size in enumerate(adventure["floorsizes"], 1)
        for row in range(1, size["item"][1] + 1)
        for col in range(1, size["item"][0] + 1)
    }
    coords = {(cell["floor"], cell["eventX"], cell["eventY"]) for cell in cells}
    return cells if coords == expected and len(coords) == len(cells) else ()


def scene_encounter(adventure_id, scene_id, event_type):
    """Resolve authored battles, including the client's disposable overlay."""
    scene = next((cell for cell in scene_cells(adventure_id) if cell["id"] == scene_id), None)
    if scene is None:
        return None
    if scene["eventType"] == event_type:
        return int(scene["event"]), None
    if scene["eventType"] == 21:  # LtEventOption.EVENT_DISPOSABLE
        disposable = table("DisposableInfo").get(scene["event"])
        if disposable and disposable["eventType"] == event_type:
            # SearchingMapMgr passes this field directly to the event renderer.
            return int(disposable["eventRandomID"]), int(scene["event"])
    return None


def scene_pickup(scene):
    """Resolve a pickup and its optional one-shot event wrapper."""
    if scene["eventType"] == 1:
        return scene["event"], None
    if scene["eventType"] == 21:
        event = table("DisposableInfo").get(scene["event"])
        if event and event["eventType"] == 1:
            return event["eventRandomID"], event
    return None, None


@cache
def pickup_types():
    return {int(row[0]): int(row[2]) for row in text_table("fbpickup.txt")[1:]
            if row[0].isdigit()}


@cache
def adventure_npcs():
    return {int(row[0]): (int(row[6]), int(row[7]) if row[7].isdigit() else None)
            for row in text_table("fbnpc.txt")[1:] if row[0].isdigit() and row[6].isdigit()}


def scene_npc(scene):
    if scene["eventType"] == 22:
        return adventure_npcs().get(scene["event"])
    if scene["eventType"] == 21:
        wrapper = table("DisposableInfo").get(scene["event"])
        if wrapper and wrapper["eventType"] == 22:
            return adventure_npcs().get(wrapper["eventRandomID"])
    return None


def pickup_reward_plan(scene, disposable):
    from reward_config import drop_plan, reward_options

    award = scene["award"]
    if disposable and award not in table("RewardInfo") and award in table("DropInfo"):
        return drop_plan(award)
    return ((1, reward_options(award)),)


def npc_reward_plan(award):
    from reward_config import RewardConfigError, drop_plan, reward_options

    if award in table("DropInfo"):
        if award in table("RewardInfo"):
            raise RewardConfigError(f"ambiguous NPC award {award} in DropInfo and RewardInfo")
        return drop_plan(award)
    return ((1, reward_options(award)),)


def adventure_disposable_claims(cells, claimed_cells):
    """Map cell receipts to event IDs used by condition links."""
    return {
        scene["event"] for scene in cells
        if (scene["floor"], scene["eventY"], scene["eventX"]) in claimed_cells
        and scene_pickup(scene)[1] is not None
    }


@cache
def adventure_goals():
    return {int(row[0]): tuple(map(int, row[3:6])) for row in text_table("Fbmb.txt")[1:]
            if len(row) >= 6 and row[0].isdigit() and all(value.lstrip("-").isdigit() for value in row[3:6])}


def verified_adventure_goals(adventure_id, claimed_cells, won_scenes, cleared_obstacles=()):
    """Restore positive goals supported by receipts from this run."""
    interactions = []
    for scene in scene_cells(adventure_id):
        if scene["eventType"] == 3 and scene["id"] in cleared_obstacles:
            interactions.append((3, scene["event"]))
        if scene["id"] in won_scenes:
            kind = scene["eventType"]
            group = scene["event"]
            if kind == 21:
                event = table("DisposableInfo").get(group, {})
                kind, group = event.get("eventType"), event.get("eventRandomID")
            if kind in (2, 8):
                interactions.append((kind, group))
        if (scene["floor"], scene["eventY"], scene["eventX"]) in claimed_cells:
            pickup, _ = scene_pickup(scene)
            if pickup in pickup_types():
                interactions.append((1, pickup_types()[pickup]))
    results = []
    for goal_id in table("AdventureInfo")[adventure_id]["target"][:3]:
        event_type, subtype, amount = adventure_goals().get(goal_id, (0, 0, 0))
        count = sum(kind == event_type and (subtype == 0 or sub == subtype) for kind, sub in interactions)
        results.append((count if amount > 0 else 0, amount))
    return results


@cache
def obstruction_skills():
    """Skill-family conditions for the type-5 obstacle implementation."""
    return {int(row[0]): frozenset(int(value) for value in re.findall(r"\(0,(\d+)\)", row[11]))
            for row in text_table("obstruction.txt")[1:] if row[0].isdigit() and row[2] == "5"}


@cache
def adventure_tools():
    return {int(row[0]): tuple(map(int, target.groups()))
            for row in text_table("fbpickup.txt")[1:]
            if row[0].isdigit() and row[2] == "1"
            and (target := re.fullmatch(r"\((\d+),(\d+)\)", row[12]))}
