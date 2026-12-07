#!/usr/bin/env python3
"""Collect a read-only Adventure QA snapshot with an optional Android APK hash."""

import argparse
import asyncio
import json
import os
import re
import shlex
import subprocess
from pathlib import Path

import asyncpg


PROGRESS = Path(__file__).resolve().parents[1] / "docs/reconstruction/ADVENTURE_AUTOPLAY_PROGRESS.json"
PROFILES = {"test": "monster2_test_db", "local": "monster2_db"}
ACKS = {181, 186, 210, 726, 746, 2995, 3079, 3080, 3081, 3132}


def route_options(adventures, start_id, level, clears, quests):
    """Show authored successors and unresolved prerequisites for this character."""
    result = []
    for adventure_id in adventures[str(start_id)]["next"]:
        row = adventures[str(adventure_id)]
        issues = list(row.get("reference_errors", ()))
        issues.extend(row.get("missing_route_assets", ()))
        if level < row["level"]:
            issues.append(f"level {level} < {row['level']}")
        if row["prepose"] and row["prepose"] not in clears:
            issues.append(f"missing clear {row['prepose']}")
        for quest_id in row["unlock_quest_ids"]:
            if quests.get(quest_id) != 1:
                issues.append(f"quest {quest_id} not committed")
        result.append({
            "id": adventure_id,
            "mode": row["mode"],
            "stored_crowns": clears.get(adventure_id),
            "catalog_status": row["progress"]["test_status"],
            "prerequisite_issues": issues,
        })
    return result


def packet_evidence(lines, char_id):
    # Match the response to its immediately preceding handler on each connection.
    handlers, result = {}, []
    for line in lines:
        connection = re.search(r"\bconnection_id=(\w+)", line)
        if not connection:
            continue
        connection = connection[1]
        if " tcp handler_complete " in line:
            match = re.search(r"\bid=(\d+)\b.*\bchar_id=(\d+|None)\b", line)
            handlers[connection] = tuple(map(int, match.groups())) if match and match[2] != "None" else None
        elif " tcp response " in line:
            match = re.search(r"\brequest_id=(\d+) response_id=(\d+)\b.*\bpayload_hex=([0-9a-f]{4})", line)
            if match:
                request_id, ack_id = map(int, match.groups()[:2])
                if handlers.get(connection) == (request_id, char_id) and ack_id in ACKS:
                    result.append({"time": " ".join(line.split(maxsplit=2)[:2]), "request": request_id,
                                   "ack": ack_id, "code": int.from_bytes(bytes.fromhex(match[3]), "little")})
    return result


def android_identity(device, package):
    adb = ["adb", "-s", device, "shell"]

    def read(*command):
        return subprocess.check_output([*adb, shlex.join(command)], text=True, timeout=10).strip()

    user = int(read("am", "get-current-user"))
    apk_paths = read("pm", "path", "--user", str(user), package).splitlines()
    apk = next((line.removeprefix("package:") for line in apk_paths if line.endswith("/base.apk")), None)
    if not apk:
        raise ValueError(f"{package} has no base APK for Android user {user}")
    return {"package": package, "user": user, "apk_sha256": read("sha256sum", apk).split()[0]}


async def snapshot(args):
    conn = await asyncpg.connect(os.environ["MONSTER2_PLAYTEST_DSN"], timeout=5)
    try:
        async with conn.transaction(isolation="repeatable_read", readonly=True):
            database, role = await conn.fetchrow("SELECT current_database(), current_user")
            if database != PROFILES[args.profile]:
                raise ValueError(f"expected {PROFILES[args.profile]}, connected to {database}")
            level = await conn.fetchval("SELECT level FROM characters WHERE char_id=$1", args.char_id)
            if level is None:
                raise ValueError(f"unknown character {args.char_id}")
            clears = dict(await conn.fetch(
                "SELECT adventure_id,star_mask FROM character_adventure_clears WHERE char_id=$1", args.char_id))
            quests = dict(await conn.fetch("SELECT quest_id,status FROM quests WHERE char_id=$1", args.char_id))
            run = await conn.fetchrow(
                "SELECT adventure_id,completed_at IS NOT NULL AS completed,completion_star,completion_awards_json "
                "FROM character_adventures WHERE char_id=$1", args.char_id)
            run = dict(run) if run else None
            if run:
                run["completion_awards_json"] = json.loads(run["completion_awards_json"])
            return {"database": database, "role": role, "char_id": args.char_id, "level": level,
                    "last_run": run, "clears": clears, "quests": quests}
    finally:
        await conn.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--char-id", type=int, required=True)
    parser.add_argument("--after", type=int, required=True, help="Adventure ID whose graph successors to inspect")
    parser.add_argument("--profile", choices=PROFILES, default="local")
    parser.add_argument("--device", help="ADB serial for the optional APK identity probe")
    parser.add_argument("--package", default="com.petalliance2.sea")
    parser.add_argument("--log", type=Path, help="Private launcher log for this playtest")
    args = parser.parse_args()
    try:
        report = asyncio.run(snapshot(args))
        adventures = json.loads(PROGRESS.read_text())["adventures"]
        report["successors"] = route_options(adventures, args.after, report["level"],
                                             report["clears"], report.pop("quests"))
        if args.device:
            report["android"] = android_identity(args.device, args.package)
        if args.log:
            log = subprocess.check_output(["tail", "-n", "2000", "--", str(args.log)], text=True)
            report["packet_evidence"] = packet_evidence(log.splitlines(), args.char_id)
    except (KeyError, OSError, ValueError, asyncpg.PostgresError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Playtest snapshot failed: {exc}\n")
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
