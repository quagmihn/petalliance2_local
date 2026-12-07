#!/usr/bin/env python3
"""Report historical Adventure stars without writing to the database."""

import argparse
import asyncio
import json
import os
from pathlib import Path
import sys

import asyncpg

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "server"))
from adventure_config import verified_adventure_goals
from adventure_exploration import (CLEAR_FLAG, claim_key, count_completed_stars, crown_flags_to_star_mask,
                                  is_claimed, milestones, stages_by_world, world_totals)
from adventure_playtest import PROFILES


async def audit(char_id, profile):
    conn = await asyncpg.connect(os.environ["MONSTER2_PLAYTEST_DSN"], timeout=5)
    try:
        async with conn.transaction(isolation="repeatable_read", readonly=True):
            database = await conn.fetchval("SELECT current_database()")
            if database != PROFILES[profile]:
                raise ValueError(f"expected {PROFILES[profile]}, connected to {database}")
            values = await conn.fetchval("SELECT game_values FROM characters WHERE char_id=$1", char_id)
            if values is None:
                raise ValueError(f"unknown character {char_id}")
            values = json.loads(values)
            stored = dict(await conn.fetch(
                "SELECT adventure_id,star_mask FROM character_adventure_clears WHERE char_id=$1", char_id))
            latest = await conn.fetchrow(
                """SELECT adventure_id,started_at,completed_at,completion_star
                   FROM character_adventures WHERE char_id=$1 AND completed_at IS NOT NULL""", char_id)
            evidence = {}
            if latest and latest["completion_star"] & CLEAR_FLAG and latest["adventure_id"] in stored:
                stage, start, stop, _ = latest
                cells = await conn.fetch(
                    """SELECT floor,map_col,map_row FROM adventure_cell_claims
                       WHERE char_id=$1 AND adventure_id=$2 AND claimed_at BETWEEN $3 AND $4""",
                    char_id, stage, start, stop)
                battles = await conn.fetch(
                    """SELECT b.battle_type_id FROM tutorial_battle_sessions b
                       WHERE b.char_id=$1 AND b.adventure_id=$2 AND b.battle_type IN (2,3)
                         AND b.created_at BETWEEN $3 AND $4
                         AND (b.state='won' OR EXISTS (
                           SELECT 1 FROM wild_battle_capture_attempts c WHERE c.battle_id=b.battle_id AND c.caught
                         ))""", char_id, stage, start, stop)
                obstacles = await conn.fetch(
                    """SELECT -event_id AS scene_id FROM adventure_fired_events
                       WHERE char_id=$1 AND adventure_id=$2 AND event_id<0 AND fired_at BETWEEN $3 AND $4""",
                    char_id, stage, start, stop)
                goals = verified_adventure_goals(stage, {tuple(cell) for cell in cells},
                                                 {battle["battle_type_id"] for battle in battles},
                                                 {row["scene_id"] for row in obstacles})
                evidence[stage] = {"run_mask": latest["completion_star"], "receipt_goals": goals,
                                   "receipt_mask": crown_flags_to_star_mask(
                                       0 < required <= count for count, required in goals)}
    finally:
        await conn.close()

    worlds = stages_by_world()
    proposed = {stage: mask | evidence.get(stage, {}).get("receipt_mask", 0) for stage, mask in stored.items()}
    return {
        "database": database, "character": char_id,
        "records": [{"adventure": stage, "worlds": [world for world, ids in worlds.items() if stage in ids],
                     "stored_mask": mask, "stored_stars": count_completed_stars(mask), "evidence": evidence.get(stage),
                     "proposed_mask": proposed[stage], "proposed_stars": count_completed_stars(proposed[stage])}
                    for stage, mask in sorted(stored.items())],
        "old_clear_totals": {world: sum(bool(stored.get(stage, 0) & CLEAR_FLAG) for stage in ids)
                             for world, ids in worlds.items()},
        "exploration_totals": world_totals(stored),
        "proposed_totals": world_totals(proposed),
        "claimed": [key for key in sorted(milestones()) if is_claimed(values.get(claim_key(key)))],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=PROFILES, default="local")
    parser.add_argument("--char-id", type=int, required=True)
    args = parser.parse_args()
    try:
        print(json.dumps(asyncio.run(audit(args.char_id, args.profile)), indent=2))
    except (KeyError, OSError, ValueError, asyncpg.PostgresError) as exc:
        parser.exit(1, f"Exploration audit failed: {exc}\n")


if __name__ == "__main__":
    main()
