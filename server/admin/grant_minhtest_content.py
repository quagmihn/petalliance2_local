#!/usr/bin/env python3
"""Idempotent local content grant for minh (char 2, account 6) on private server.

Grants validated skill books, progression materials, capture balls, and a
representative set of newly-enabled compatible special pets. Safe to rerun:
uses a game_values manifest key to avoid duplicate pet grants and caps
stackable item top-ups.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from client_config import table
from db.database import Database
from pet_config import acquisition_skill_pools, insert_owned_pet

MANIFEST_KEY = "local_content_grant_20261129_v1"
TARGET_ACCOUNT = 6
TARGET_CHAR = 2
TARGET_NAME = "minh"


def _skill_book_ids():
    it = table("ItemInfo")
    return sorted([iid for iid, v in it.items() if v.get("itemType") == 1 and 20000 <= iid < 30000])


def _pet_category(template_id: int, info: dict) -> str:
    name = str(info.get("name", ""))
    # Heuristics based on template id ranges/names in this codebase; conservative.
    if template_id >= 20000:
        return "x_special"
    if 10000 <= template_id < 20000:
        return "god_like"
    # fallback buckets by rarePoint
    rp = info.get("rarePoint", 0)
    if rp >= 6:
        return "high_special"
    return "regular"


async def ensure_inventory(conn, char_id: int, item_id: int, min_count: int):
    row = await conn.fetchrow(
        "SELECT count FROM inventory WHERE char_id=$1 AND item_id=$2 FOR UPDATE",
        char_id, item_id,
    )
    if row is None:
        await conn.execute(
            "INSERT INTO inventory(char_id,item_id,count) VALUES($1,$2,$3)",
            char_id, item_id, min_count,
        )
        return min_count, 0
    cur = int(row["count"])
    if cur >= min_count:
        return cur, 0
    await conn.execute(
        "UPDATE inventory SET count=$3 WHERE char_id=$1 AND item_id=$2",
        char_id, item_id, min_count,
    )
    return min_count, min_count - cur


async def grant(db: Database, apply: bool):
    report = {"apply": apply, "items": [], "pets": [], "skipped": []}
    async with db.pool.acquire() as conn, conn.transaction():
        char = await conn.fetchrow(
            "SELECT * FROM characters WHERE char_id=$1 AND account_id=$2 FOR UPDATE",
            TARGET_CHAR, TARGET_ACCOUNT,
        )
        if char is None:
            raise SystemExit(f"target char not found: {TARGET_ACCOUNT}:{TARGET_CHAR}")
        if (char["name"] or "").strip().lower() != TARGET_NAME:
            report["warning"] = f"name mismatch: {char['name']!r}"
        gv = json.loads(char["game_values"] or "{}")
        manifest = gv.get(MANIFEST_KEY, {})

        # 1) Skill books - grant 5 of each valid skill book
        skill_books = _skill_book_ids()
        for iid in skill_books:
            new_count, added = await ensure_inventory(conn, TARGET_CHAR, iid, 5) if apply else (None, None)
            report["items"].append({"item_id": iid, "target": 5, "added": added})

        # 2) Core progression/capture materials (validated common IDs from configs used by this project)
        core_items = {
            1: 999, 2: 999, 3: 500,  # balls
            9: 999, 10: 999, 136: 999,  # evolution/super evo materials seen in use
            35: 999, 36: 999, 39: 999, 41: 999, 42: 999,  # common mats
            156: 999, 157: 999, 231: 999, 266: 999, 331: 999, 342: 999,
            10001: 500, 11000: 500, 11001: 500, 60005: 500, 60006: 500,
        }
        for iid, cnt in core_items.items():
            if apply:
                new_count, added = await ensure_inventory(conn, TARGET_CHAR, iid, cnt)
                report["items"].append({"item_id": iid, "target": cnt, "added": added})
            else:
                row = await conn.fetchrow("SELECT count FROM inventory WHERE char_id=$1 AND item_id=$2", TARGET_CHAR, iid)
                report["items"].append({"item_id": iid, "target": cnt, "current": int(row["count"]) if row else 0})

        # 3) Representative special pets - idempotent by manifest
        pet_manifest = manifest.get("pets", [])
        granted_uids = {int(x.get("uid")) for x in pet_manifest if x.get("uid")}
        wanted_templates = []
        pinfo = table("PokemonInfo")
        # pick up to 10 per special category from available templates
        buckets = {"x_special": [], "god_like": [], "high_special": []}
        for tid, info in pinfo.items():
            cat = _pet_category(int(tid), info)
            if cat in buckets:
                buckets[cat].append(int(tid))
        for cat, tids in buckets.items():
            tids = sorted(set(tids))[:10]
            for tid in tids:
                wanted_templates.append({"category": cat, "template_id": tid})
        if not apply:
            report["pets_plan"] = wanted_templates
            report["existing_manifest_pets"] = len(pet_manifest)
        else:
            existing_manifest_set = {(x.get("category"), int(x.get("template_id"))) for x in pet_manifest}
            for entry in wanted_templates:
                key = (entry["category"], entry["template_id"])
                if key in existing_manifest_set:
                    report["skipped"].append(entry)
                    continue
                try:
                    acquisition_skill_pools(entry["template_id"])
                except Exception:
                    report["skipped"].append({**entry, "reason": "no_skill_pool"})
                    continue
                uid = await insert_owned_pet(conn, TARGET_CHAR, entry["template_id"])
                rec = {**entry, "uid": int(uid)}
                pet_manifest.append(rec)
                existing_manifest_set.add(key)
                report["pets"].append(rec)
            manifest["pets"] = pet_manifest
            manifest["skill_books_target"] = 5
            gv[MANIFEST_KEY] = manifest
            await conn.execute(
                "UPDATE characters SET game_values=$2::jsonb WHERE char_id=$1",
                TARGET_CHAR, json.dumps(gv),
            )
    return report


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=os.environ.get("DATABASE_URL", "postgresql:///monster2_db"))
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    db = await Database.connect(args.db)
    try:
        report = await grant(db, args.apply)
        print(json.dumps(report, ensure_ascii=False, indent=2)[:20000])
    finally:
        await db.pool.close()


if __name__ == "__main__":
    asyncio.run(main())
