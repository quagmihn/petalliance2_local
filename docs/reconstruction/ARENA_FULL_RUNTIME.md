# Arena initialization and Android replay

As of 2026-12-03 the recorded lobby and shop acceptance still applies to their respective earlier revisions. The backend has fight startup and a local point update, while authoritative combat, history playback and award settlement have no end-to-end acceptance. This cycle did not promote Arena to `WAYDROID_VERIFIED` for combat.

The installed version 7 APK opens Arena with 277/51, loads the formation with 460/416, and renders three opponents from 317/356. Ranking uses 1175/1239, opponent inspection 1235/1305, and battle history 267/265. Each response follows its Lua decoder. Eight stable local profiles use configured MonsterGroupManInfo and MonstrosityInfo opponents with valid Pokémon, skills and formation.

Waydroid loaded the NPC list and reached Arena BattleScene on the isolated replay probe (517/589). Both sides rendered, but BattleCotroller requested the first missing combat record. Arena marks the scene as replay-driven, so BattleMapMgr does not create its local BattleMgr. Live rounds arrive on 831 (GC_MESSAGE_NTF) as command `ntf.mxmevo.battleNtf` plus a parameter containing `turnIndex` and a Lua-serialized `report`. 278 and 645/642/643 serve recorded history and its Pet snapshots. The retry path asks 11/12, but the shipped ACK callback leaves replay insertion commented out. Sending only the formation and battle ID leaves Android waiting, as recorded in `qa-android.log` and `qa-arena-battle.png` under `artifacts/arena-missions-20261127/`.

The official profile exposes the lobby and shop. Challenge returns a protocol rejection until a validated replay implementation exists. NPC victories, rank changes, battle attempts, Arena mission progress, ranking rewards, daily rewards and score issuance are pending. The next step is to run the target BattleMgr in a headless test harness and compare 831 playback and the distinct recorded history encoders against the shipped parsers before enabling settlement.

The owner subsequently opened the NPC roster through the official launcher on monster2_db. The client initialized rank 9 and rendered the generated profile cards, without spending any Arena currency.


## 2026-11-29 local NPC arena wiring update

- `server/handlers/arena.py`: 517 `CG_ARENARANKFIGHT_REQ` allowed in normal `LOCAL_NPC_ARENA` mode (not test-probe-only); pending battle stored in `session.arena_battle`; 699 `CG_ARENARANKFIGHTEND_REQ` settles local arenascore (win 20/loss 5/draw 0); 266 play recode returns empty OK; 431 clear CD and 16 get award return OK.
- Verified: `tests.test_system_milestone.SystemMilestone.test_arena_practice_roster_and_snapshot_do_not_award_a_win` PASS.
- Not yet verified: full Waydroid Arena battle/settlement/replay/history/mission/shop flow.
