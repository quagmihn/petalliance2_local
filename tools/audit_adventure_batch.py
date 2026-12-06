"""Enumerate authored Adventure geometry, event dependencies and reward plans."""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "server"))

from adventure_config import (adventure_tools, npc_reward_plan, obstruction_skills, pickup_reward_plan,
                              pickup_types, scene_cells, scene_npc, scene_pickup)
from battle_group_config import resolve_monster_man_group, resolve_wild
from client_config import CONFIG, ROOT, table, text_table
from quest_config import load_quests
from reward_config import RewardConfigError, drop_plan

EVENT_COVERAGE = {0: "movement", 1: "2998/3079 pickup", 2: "136/210 wild",
                  3: "722/746 obstacle", 4: "3082/2995 exit", 5: "client start",
                  7: "client floor/portal", 8: "136/210 trainer", 21: "4/5 disposable"}


def portal_destinations(target):
    # Match the client tuple parser, including targets wrapped with fullwidth parentheses.
    return [tuple(map(int, match[:3])) for match in re.findall(r"(\d+),(\d+),(\d+),(\d+)", target)]


def world_routes(stages):
    worlds = {int(row[0]): row for row in text_table("map_list.txt")[1:]}
    nodes, neighbours, locks = defaultdict(list), defaultdict(list), defaultdict(list)
    world_graph = {world: {"name": row[1], "asset": row[2],
                          "unlock": int(row[7]) if row[7].isdigit() else None, "nodes": {}}
                   for world, row in worlds.items()}
    for world, row in worlds.items():
        for edge in row[3].split(","):
            if "-" in edge:
                start, end = map(int, edge.split("-"))
                neighbours[world, start].append(end)
                neighbours[world, end].append(start)
    for row in text_table("map_node.txt")[1:]:
        world, node, family = map(int, row[:3])
        lock = int(row[5]) if row[5].isdigit() else None
        connected = sorted(neighbours[world, node])
        node_record = {"type": family, "parameter": row[3], "lock": lock,
                       "label": row[6], "connections": connected,
                       "events": [int(value) for value in row[7].split(",") if value.isdigit()]}
        destination = row[3].split("-")
        if family == 4 and len(destination) == 2 and all(part.isdigit() for part in destination):
            next_world, next_node = map(int, destination)
            node_record["world_transition"] = {"world": next_world, "node": next_node}
        world_graph[world]["nodes"][node] = node_record
        if lock is not None:
            locks[lock].append((world, node))
        if family not in (2, 5) or not row[3].isdigit():
            continue
        base = int(row[3])
        limit = stages.get(base, {}).get("diffcultType", 0) if family == 2 else 1
        for mode in range(limit):
            nodes[base + mode * 10000].append({
                "world": world, "node": node, "family": "story" if family == 2 else "team",
                "display_world": int(row[4]), "lock": lock, "connected_nodes": connected,
                "assets": [worlds[world][2], *([f"Map/WorldMap/icon/{row[8]}.png"] if row[8] != "nil" else [])],
            })
    return nodes, locks, world_graph


def quest_dependencies():
    objectives, unlocks = defaultdict(list), defaultdict(list)
    for quest in load_quests().values():
        for objective in quest.objectives:
            if objective.event_type == 19:
                objectives[objective.main_id].append(quest.quest_id)
        for value in quest.unlock_map_id.split("-"):
            if value.isdigit() and int(value):
                unlocks[int(value)].append(quest.quest_id)
    return objectives, unlocks


def audit():
    stages = table("AdventureInfo")
    routes, locks, world_graph = world_routes(stages)
    quest_goals, quest_unlocks = quest_dependencies()
    next_stages = defaultdict(list)
    for key, stage in stages.items():
        if stage["prepose"]:
            next_stages[stage["prepose"]].append(key)
    with sqlite3.connect((CONFIG / "db/lang_en.db").as_uri() + "?mode=ro", uri=True) as conn:
        names = dict(conn.execute("SELECT code,lang FROM tbl_lang WHERE code LIKE 'fbname%'"))
    resources = ROOT / "apk_raw/unpacked/assets/res"
    goals = {int(row[0]): row for row in text_table("Fbmb.txt") if row[0].isdigit()}
    event_tables = {2: table("MonstrosityInfo"), 8: table("MonsterGroupManInfo"),
                    21: table("DisposableInfo")}
    for kind, name in ((1, "fbpickup.txt"), (3, "obstruction.txt"), (7, "teleport.txt"),
                       (22, "fbnpc.txt")):
        event_tables[kind] = {int(row[0]): row for row in text_table(name) if row[0].isdigit()}
    result = {}
    for key, stage in stages.items():
        reasons, deferred = set(), set()
        cells = scene_cells(key)
        positions = {(cell["floor"], cell["eventX"], cell["eventY"]) for cell in cells}
        counts = Counter()
        pickup_overlays, feature_cells, portal_links, capture_cells = [], [], [], []
        npc_award_cells = []
        pickup_events = {}
        floors = {index: {"size": size["item"], "events": defaultdict(set), "exits": []}
                  for index, size in enumerate(stage["floorsizes"], 1)}
        blocked_groups, blocked_wild, blocked_npc, blocked_items, blocked_assets = set(), set(), set(), set(), set()
        for route in routes[key]:
            blocked_assets.update(path for path in route["assets"] if not (resources / path).is_file())
        for cell in cells:
            _, disposable = scene_pickup(cell)
            if disposable:
                pickup_events.setdefault(cell["event"], []).append(cell["id"])
        if not cells:
            reasons.add("missing or incomplete authored geometry")
        if stage["prepose"] and stage["prepose"] not in stages:
            reasons.add(f"missing prepose {stage['prepose']}")
        for target in stage["target"]:
            if target not in goals:
                reasons.add(f"missing goal {target}")
        try:
            drop_plan(stage["rewards"])
            reward = True
        except RewardConfigError as exc:
            reasons.add(str(exc))
            reward = False
        for cell in cells:
            kind, value = cell["eventType"], cell["event"]
            counts[kind] += 1
            floor = floors[cell["floor"]]
            if kind:
                floor["events"][kind].add(value)
            if kind in event_tables and value not in event_tables[kind]:
                reasons.add(f"cell {cell['id']} missing event {kind}:{value}")
                target = {1: blocked_items, 2: blocked_wild, 8: blocked_groups, 22: blocked_npc}.get(kind)
                if target is not None:
                    target.add(value)
                continue
            pickup, disposable = scene_pickup(cell)
            category = pickup_types().get(pickup)
            if pickup is not None and category is None:
                reasons.add(f"cell {cell['id']} missing configured pickup {pickup}")
                blocked_items.add(pickup)
            if disposable:
                pickup_overlays.append(cell["id"])
            if category == 4:
                feature_cells.append(cell["id"])
            if pickup is not None and pickup not in adventure_tools() and (category != 4 or cell["award"]):
                try:
                    pickup_reward_plan(cell, disposable)
                except RewardConfigError as exc:
                    deferred.add(f"pickup {cell['id']}: {exc}")
                    blocked_items.add(pickup)
            if kind == 3 and value not in obstruction_skills():
                deferred.add(f"obstacle {value} lacks a confirmed skill requirement")
            if kind not in EVENT_COVERAGE:
                deferred.add(f"event family {kind} needs its own acceptance")
            if kind == 21:
                wrapper = event_tables[21][value]
                effective_type, effective_id = wrapper["eventType"], wrapper["eventRandomID"]
                if effective_type in event_tables and effective_id not in event_tables[effective_type]:
                    reasons.add(f"cell {cell['id']} missing disposable event {effective_type}:{effective_id}")
                if effective_type == 7 and wrapper["conditionID"] in pickup_events:
                    portal_links.append({"portal_cell": cell["id"], "portal_event": value,
                                         "pickup_cells": pickup_events[wrapper["conditionID"]],
                                         "pickup_event": wrapper["conditionID"]})
            else:
                effective_type, effective_id = kind, value
            if effective_type == 22 and effective_id not in event_tables[22]:
                blocked_npc.add(effective_id)
            if effective_type == 22 and cell["award"] > 0:
                npc = scene_npc(cell)
                if npc and npc[0] in (1, 2):
                    npc_award_cells.append({"cell": cell["id"], "npc_id": effective_id,
                                            "goal": npc[1], "award": cell["award"]})
                    try:
                        npc_reward_plan(cell["award"])
                    except RewardConfigError as exc:
                        deferred.add(f"cell {cell['id']} {exc}")
            if effective_type in (4, 7):
                floor["exits"].append({"cell": cell["id"], "row": cell["eventX"], "col": cell["eventY"],
                                       "type": effective_type, "event": effective_id, "objective": cell["target"]})
            if effective_type == 7:
                destinations = portal_destinations(cell["target"])
                if not destinations or any(destination not in positions for destination in destinations):
                    reasons.add(f"cell {cell['id']} has no valid configured portal destination")
            if effective_type == 8 and not resolve_monster_man_group(effective_id):
                blocked_groups.add(effective_id)
            if effective_type == 2:
                encounter = event_tables[2].get(effective_id)
                if not resolve_wild(effective_id):
                    blocked_wild.add(effective_id)
                if encounter and encounter["capture"] > 0:
                    capture_cells.append(cell["id"])
        for floor in floors.values():
            floor["events"] = {kind: sorted(values) for kind, values in sorted(floor["events"].items())}
        mode = {0: "Normal", 1: "Elite", 2: "Hero"}.get(key // 10000, "Other")
        if routes[key] and all(route["family"] == "team" for route in routes[key]):
            mode = "Team"
        result[key] = {"name": names.get(stage["name"]) or stage["name"], "mode": mode,
                       "route": routes[key], "floors": stage["floor"], "floor_dependencies": floors,
                       "authored_cells": len(cells), "scene": stage["scene"],
                       "level": stage["level"], "prepose": stage["prepose"],
                       "next": sorted(next_stages[key]), "clear_quest_ids": sorted(set(quest_goals[key])),
                       "unlock_quest_ids": sorted({quest for route in routes[key] for quest in quest_unlocks[route["lock"]]}),
                       "unlocks_world_nodes": {str(quest): [node for index, nodes in locks.items()
                           if quest in quest_unlocks[index] for node in nodes] for quest in sorted(set(quest_goals[key]))},
                       "goals": stage["target"], "event_types": dict(counts), "clear_drop": stage["rewards"],
                       "handler_coverage": {kind: EVENT_COVERAGE.get(kind, "unverified") for kind in sorted(counts)},
                       "invalid_battle_groups": sorted(blocked_groups), "invalid_wild_encounters": sorted(blocked_wild),
                       "invalid_npc_refs": sorted(blocked_npc), "npc_award_cells": npc_award_cells,
                       "invalid_items": sorted(blocked_items),
                       "missing_route_assets": sorted(blocked_assets),
                       "pickup_overlays": pickup_overlays, "feature_pickups": feature_cells,
                       "portal_pickup_links": portal_links, "capture_cells": capture_cells,
                       "valid_clear_drop": reward, "reference_errors": sorted(reasons), "pending": sorted(deferred)}
    return result, world_graph


def refresh_progress(path, entries, summary, world_graph):
    old = json.loads(path.read_text()) if path.is_file() else {}
    previous = old.get("adventures", {})
    records = {}
    for key, entry in entries.items():
        blockers = [*entry["reference_errors"], *entry["missing_route_assets"]]
        status = "BLOCKED" if blockers else "CONFIG_VALIDATED"
        failure = ("MAP_LAYOUT_FAILURE" if not entry["authored_cells"] else
                   "MISSING_CONFIG" if entry["missing_route_assets"] else
                   "INVALID_CONTENT_REFERENCE" if blockers else None)
        history = {"unlock_status": "NOT_TESTED", "test_status": status, "failure_type": failure,
                   "fix_commit": None, "verified_apk_hash": None, "verified_server_commit": None,
                   "database_environment": None, "last_successful_checkpoint": None,
                   "next_required_action": "Resolve " + blockers[0] if blockers else "Verify entry and quest in Waydroid"}
        history.update(previous.get(str(key), {}).get("progress", {}))
        records[str(key)] = {"id": key, **entry, "progress": history}
    # One row per Adventure makes sequential play updates easy to review.
    lines = [f'    "{key}": {json.dumps(record, ensure_ascii=False)}' for key, record in records.items()]
    header = json.dumps({"summary": summary}, ensure_ascii=False, indent=2)
    graph = ",\n".join(f'    "{key}": {json.dumps(world)}' for key, world in world_graph.items())
    path.write_text(header[:-2] + ',\n  "adventures": {\n' + ",\n".join(lines) +
                    '\n  },\n  "world_graph": {\n' + graph + "\n  }\n}\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--progress", type=Path, help="refresh static fields and retain recorded gameplay evidence")
    args = parser.parse_args()
    entries, world_graph = audit()
    summary = {"adventures": len(entries), "authored": sum(bool(entry["authored_cells"]) for entry in entries.values()),
               "authored_with_valid_drop": sum(bool(entry["authored_cells"]) and entry["valid_clear_drop"]
                                                 for entry in entries.values()),
               "without_known_reference_errors": sum(not entry["reference_errors"] for entry in entries.values()),
               "with_resolved_battle_groups": sum(bool(e["authored_cells"]) and not e["invalid_battle_groups"] for e in entries.values()),
               "with_resolved_npc_refs": sum(bool(e["authored_cells"]) and not e["invalid_npc_refs"] for e in entries.values()),
               "with_resolved_wild_encounters": sum(bool(e["authored_cells"]) and not e["invalid_wild_encounters"] for e in entries.values()),
               "with_resolved_item_events": sum(bool(e["authored_cells"]) and not e["invalid_items"] for e in entries.values()),
               "quest_definitions_resolved": len(load_quests()),
               "with_clear_quests": sum(bool(e["clear_quest_ids"]) for e in entries.values()),
               "with_unlock_quests": sum(bool(e["unlock_quest_ids"]) for e in entries.values()),
               "npc_award_cells": sum(len(entry["npc_award_cells"]) for entry in entries.values()),
               "with_unverified_event_families": sum("unverified" in e["handler_coverage"].values() for e in entries.values()),
               "with_missing_route_assets": sum(bool(e["missing_route_assets"]) for e in entries.values()),
               "modes": dict(Counter(e["mode"] for e in entries.values())),
               "worlds": len(world_graph),
               "world_nodes": sum(len(world["nodes"]) for world in world_graph.values()),
               "pickup_overlays": sum(len(entry["pickup_overlays"]) for entry in entries.values()),
               "portal_pickup_links": sum(len(entry["portal_pickup_links"]) for entry in entries.values()),
               "capture_cells": sum(len(entry["capture_cells"]) for entry in entries.values()),
               "event_types": sorted({key for entry in entries.values() for key in entry["event_types"]})}
    if args.progress:
        refresh_progress(args.progress, entries, summary, world_graph)
        print(json.dumps(summary, indent=2))
    else:
        print(json.dumps({"summary": summary, "adventures": entries, "world_graph": world_graph}, indent=2))


if __name__ == "__main__":
    main()
