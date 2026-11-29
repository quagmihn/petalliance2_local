# Monster2 agent handoff

Repository: `/home/quagmihn/Project/monster2_rebuild`

Official gameplay release inspected: `d6642433fed0882a04bef997b0ee8cab0ee36bb4` (2026-11-29).

Target client: `com.petalliance2.sea`, APK version code 7. Recheck live process, DB, APK hash and Git state before runtime claims.

## 1. Tổng quan & Cách chạy server

- Backend: Python 3 asyncio, `asyncpg`; HTTP gateway uses stdlib asyncio, no web framework. PostgreSQL is authoritative. Client/content parsers and catalogs are Python; client is Cocos2d-x/Lua.
- Run from repo root: `./server/run_all.sh` (default `local`, DB `monster2_db`, role `monster2`, HTTP 8080, TCP 5568). `./server/run_all.sh doctor` validates config/DB/catalogs without listening. Profiles: `local`, `test`, `play`, `production`; tests must use `monster2_test_db`.
- Install dependency: `python -m pip install -r server/requirements.txt` (`asyncpg`). Local DB setup: `server/db/setup_db.sh`; launcher applies idempotent `server/db/schema.sql` under advisory transaction lock. Set test `DATABASE_URL` and `TEST_DATABASE_URL` explicitly, e.g. `postgresql:///monster2_test_db` with local peer auth.
- Tests: `cd server && TEST_DATABASE_URL=postgresql:///monster2_test_db python -m unittest discover -s tests -v`. Some integration tests skip unless `TEST_DATABASE_URL` points to the isolated test DB. `./run_all.sh test` also needs explicit `DATABASE_URL`. Never point destructive tests at `monster2_db`.
- Android uses the patched target APK. `tools/build_client_patch.py` patches `ServerIPMrg.lua`/version endpoints to HTTP `192.168.240.1:8080` and TCP `192.168.240.1:5568`; `GAME_HOST` controls the advertised TCP host. `dist/` is ignored. Verify package, signature and SHA256 before installing; use `adb install -r` to preserve app data. Stock Lua server addresses are not automatically redirected by the server.
- Runtime local settings are in ignored `server/config/local-play.env`; credentials/overrides may be in ignored `server/.env.production` or `.env.play`. Never print, commit or copy secret values. Local profile enables local simulated payments only on loopback/Waydroid bridge; explicit production profile disables them.
- The current official private runtime is managed by the transient user unit `monster2-local-20261129.service`, which executes this checkout's `server/run_all.sh local`. Check the listener PIDs and source path before restarting it. Use the launcher directly when the unit is absent and the ports are free. `server/config/runtime_client.json` identifies the compatible signed APK. Keep the previous APK and a restore-verified DB dump.
- DB stores accounts/device bindings, characters (wallets, flags, appearance and progression JSON), pets, inventory, Adventure state, reward/transaction ledgers and feature-specific state. See `server/db/schema.sql`; gameplay/config definitions are loaded from target APK `.dat`/text sources and validated JSON under `server/config/`.

## 2. Giao thức & Định dạng dữ liệu (Protocol)

- Game channel is custom framed TCP, not WebSocket/UDP/Protobuf. Frame: 2-byte little-endian total length, then 2-byte little-endian message ID, then payload. Length includes the 4-byte header; max 65535.
- Payload uses little-endian fixed-width integers, NUL-terminated UTF-8 strings, and client-defined vectors. Some fields contain compact JSON strings; there is no single JSON packet envelope. `server/protocol.py` implements `Reader`, `Writer`, `frame`, ACK code and decoding.
- Payload obfuscation is symmetric positional XOR using `XOR_KEY = b"4inch_MxM"` in two passes. No packet signature/checksum or cryptographic encryption was identified. Do not describe XOR as secure encryption.
- HTTP gateway (`server/http_gateway.py`) serves patch/version, world/server list and optional local API routes. Responses are JSON, plain text or XML/version bytes depending on route; request body is not a REST framework model.
- Login uses client-supplied username/token (2130/2126), device bind/login (2211/2179, 2156/2183) and character relogin (1684/773). Tokens are persisted in `accounts`/`device_bindings`; logs hash/redact identities and tokens. Do not weaken token checks or log secrets.
- Core request/ACK contracts (request → ACK; notifications where stated): login `2130→2126`, device login `2156→2183`, relogin `1684→773`, create character `1655→807`; Pet query `3140→3139`, formation `1755→1756`; inventory `59→37`, use item `516→526` plus item/wallet/Pet notifications; battle `136→210`, end `263→186`, capture `15→198`; quests `785→26` + `404`, commit `400→726` + `404`; Adventure create `2996→3080`, finish `3082→2995` + state notifications; Gacha `1392→1561`; local recharge `90→89` + wallet `473`; Market query `478→493`, search `492→520`, buy `577→563` + inventory/wallet updates; evolve `1247→777`, Super Evolve `729→728`.
- `server/game_socket.py` owns command registry, dispatch, session, ACK expectations and TCP lifecycle. ID 4 is ambiguous: empty body is native `SYSPING_ACK` (no reply); populated body is Adventure event request `4→5`. Do not treat heartbeat as a pending request.
- Protocol registry and client contracts: `docs/reconstruction/PROTOCOL_REGISTRY.md`, `docs/reconstruction/protocol_registry.json`, client source `apk_raw/unpacked/assets/src/Net/Proto/` and `Net/Send/`, `Net/Process/`.

## 3. Bản đồ mã nguồn & Tham chiếu APK

- `server/game_socket.py`: TCP listener, session, request dispatch, ACK/notification ordering, safe diagnostics.
- `server/http_gateway.py`: patch/version/world list and local HTTP shims.
- `server/protocol.py`: wire primitives, XOR, framing, safe/redacted logging.
- `server/handlers/`: auth, player/character, Pet, battle, map/quest, inventory, economy, events, arena, territory and world boss handlers. Keep handlers thin and use shared config/service modules.
- Shared domain/config: `db/database.py`, `db/schema.sql`, `client_config.py`, `pet_config.py`, `skill_config.py`, `quest_config.py`, `adventure_config.py`, `battle_group_config.py`, `reward_config.py`, `reward_service.py`, `market_config.py`, `local_draw.py`, `recharge_config.py`, `recharge_events.py`, `pet_development.py`, `pet_evolution.py`, `progress.py`.
- `server/admin/`: guarded QA/migration utilities. Prefer dry-run, explicit DB/account/character and rollback artifacts. `server/tests/`: unittest unit, protocol, Lua harness and PostgreSQL integration tests; fixtures in `server/tests/fixtures/`.
- Launcher/config: `server/run_all.sh`, `server/launcher_preflight.py`, `server/config/*.json`, `server/config/local-play.env` (ignored), `server/.env.*` (ignored). Launcher is authoritative; avoid temporary server copies and verify its printed source/DB identity.
- Target APK tree: `apk_raw/unpacked/assets/src/` (decompiled Lua, `GameMgr/`, `Net/`, `Data/`, `DatReader/`, scenes); `apk_raw/unpacked/assets/res/` (Cocos resources/config); `apk_extracted/assets/` (alternate extraction); `decoded_lua/assets/src/` (decoded/encrypted Lua working copies). Native libraries/classes are under `apk_raw/unpacked/lib/` and `classes.dex`. `unpacked/` is another extracted resource tree; compare hashes/version before mixing.
- Decompiled client mapping: locate serializer in `Net/Send/` or `Net/Proto/Proto_*.lua`, ACK decoder in corresponding `Proto_*.lua`, caller/state manager in `GameMgr/` or scene Lua, then map request ID through `game_socket.CMD`/`dispatch()` to `server/handlers/`. Check `EXPECTED_ACKS` and notification ordering. Config parsers in `DatReader/` are evidence for `.dat` schemas; do not infer all `.dat` formats are alike.
- Evidence/current scope: `docs/reconstruction/EXECUTION_CHECKPOINT.md`, `IMPLEMENTATION_BACKLOG.md`, `CONTENT_COVERAGE.md`, `FINAL_RUNTIME_ACCEPTANCE.md`, subsystem acceptance reports and `artifacts/`. Artifacts may be ignored/local; do not assume present or commit DB dumps, APKs, credentials or device data.

## 4. Trạng thái tính năng (Ma trận tiến độ)

Statuses below are scoped to recorded evidence, not blanket feature completion. Recheck current checkpoint before changing a verified path.

| Area | Verified / protect | Partial, reconstructed or mocked | Missing / not yet accepted |
|---|---|---|---|
| Login/Town | HTTP discovery, account/device login, character creation/relogin; PostgreSQL persistence | Optional HTTP endpoints return generic local JSON; not all external service semantics exist | External identity/payment services intentionally unavailable |
| Pet | Query/serialization, formation save/restore, feed/EXP, Stage, ordinary/Super evolution, star-up, Train and Relation have scoped DB/Waydroid evidence; evolution uses configured branches and validates costs/eligibility | 252 Pet templates indexed; 194 had valid starting skills, 58 need classification. Relation Super Evolution requires configured five-star helpers. | Full skills/equipment lifecycle and all Pet templates |
| Battle/Adventure | configured PvE start/end, authored trainer/wild subsets, capture, Adventure clear/reward, sweep paths each have scoped evidence | Local enemy/map/reward behavior is limited to validated config families | Arena live replay/settlement; many Adventure rows, map events and battle groups |
| Quest/reward | configured commit/reward, child notification 404, persistence on tested tutorial paths | Objective adapters, daily missions and achievements cover selected types/rows | Full 747-quest semantics, many reward references/objective types |
| Economy | Gacha `1392/1561`; Market `577/563`; local recharge `90/89`; M-PASS; Arena Shop catalog; shared inventory/wallet transactions in tested paths. Reports cover 610 Market offers, 384 valid skill books and five Pet EXP potion sizes. | Gacha is a validated local catalog, not original server odds; local Market additions/prices are reconstructed. `local-market.json` includes selectable box 248; option 3 grants template 10001 `petname10001` as same-grade star-up material only. | Broad event/shop claims, unmatched content refs, Arena win/replay loop |
| Fashion/storage | selected voucher redemption/equip/relogin; bounded list serialization and local policies | Not every appearance/item category has ownership/equip semantics | Equipment instances, mounts, furniture and all fashion paths |
| Production character | `minh` was previously confirmed `account_id=6,char_id=2`, Level 70; verified reports record progression | Runtime identity/state may have changed; check DB before use | Never assume an old account ID or modify production as part of QA |

## 5. Quy ước & Các "bẫy" của client game (Gotchas)

- Match exact wire types, field order, vector width, endianness and NUL string format to Lua serializer/decoder. Wrong/missing fields can hang callback chains or crash a scene even when the server ACKs.
- `Proto.parseCode` is `int32 code + NUL string + int32 line`; success code is not always a bare `0`. Many messages carry JSON as a NUL-terminated string.
- ACKs and notifications can be ordered and multi-packet. Use `EXPECTED_ACKS` as a diagnostic contract, not a substitute for source. Persist/commit first, then emit authoritative state and ACK in client-expected order.
- Do not return generic empty ACK/success for state-changing requests. Validate ownership, prerequisites, config references and costs; commit atomically; retry safely. Unknown content must fail clearly rather than map to unrelated IDs.
- Pet `training_stage`, level/EXP, star and evolution are separate fields/systems. Pet template IDs differ from owned `pet_uid`; inventory template IDs differ from row IDs. Star-material Pets (including `petname10001`, template 10001) have restricted use and must not enter formation or combat unless source says otherwise.
- Formation has fighting/support slots; persisted team and battle snapshot must agree, except source-backed scripted tutorial teams. Bound Relation helpers cannot be consumed/formed where restrictions apply.
- Adventure 1 Lost Forest and Adventure 2 Secret Path share source SceneInfo geometry in target assets, but have separate Adventure IDs, goals/rewards/progress. Do not substitute one map's gameplay/progress for another or claim unique geometry without evidence.
- Native empty packet ID 4 is ping; Lua Adventure event ID 4 has a payload and requires ACK 5. Classify using payload and source contract.
- `server/run_all.sh` refuses occupied ports and verifies expected DB. Do not kill unrelated processes or launch a second server on 8080/5568. It uses project-relative defaults; local `.env` files are ignored secrets/config.
- Local checkout requires private profile, `LOCAL_PAYMENT_SANDBOX=1`, `PAYMENT_PROVIDER=local`, and loopback/Waydroid bind. Never contact payment providers or enable sandbox on external binds.
- Preserve production character/progress. Test destructive operations only with explicit `monster2_test_db` fixtures. Back up and restore-verify before production schema/data changes.
- Before claiming PASS record source commit, launcher/process path, DB+role, APK package/version/hash, relevant TCP request/ACK and DB/UI state. ACK-only and unit-only evidence is not Android gameplay verification. Check Android logcat for Lua errors, loading/touch locks and reconnects.
- Keep source-derived original configuration distinct from compatible local reconstruction and unknown semantics. Update scoped coverage/checkpoint docs; never inflate coverage counts by catalog discovery alone.
- Do not commit `.env*`, tokens, signing keys, APKs, dumps, or private QA manifests. No force-push. Preserve known-good commits and APK rollback candidates.

## 6. Việc cần làm tiếp theo (Next Steps)

1. **Adventure QA paused**: The user stopped map expansion after the verified Normal 6–13 sequence. See `docs/reconstruction/ADVENTURE_AUTOPLAY_PROGRESS.json` for the active Tomb run and partial acceptance records if work resumes. Use `PandaGuideQA` (75:7, Android user 12) after verifying identity. Preserve `minh` (6:2) for real play.
   **Super Evolution**: `PRODUCTION_WAYDROID_VERIFIED` for Katty and Pisces. Private `local` enables `LOCAL_SUPER_EVOLUTION_RELATION_OPTIONAL=1`. Strict profiles still require and consume configured helpers. See `docs/reconstruction/SUPER_EVOLUTION_ACCEPTANCE.md` for exact requirements, fees and cold relogin evidence.
2. **P7 NPC Arena (in progress)**: `server/handlers/arena.py` now allows 517 fight start in normal `LOCAL_NPC_ARENA` mode, handles 699 fight end (local arenascore 20/5/0), wires 266/431/16; `session.arena_battle` added. Still need full Waydroid end-to-end: open arena, fight NPC, settle, reward, arena mission, shop buy, relogin. Recheck replay/history 278/645/642/643 and 266 semantics against Lua before claiming complete.
3. **P2 Equipment**: audit missing pet equipment ownership/binding; restore only with evidence; add Market equipment/material products with real ownership effect.
4. **P3/P4/P5 Content**: build canonical Pet/skill index across `apk_raw/unpacked/assets` and `apk_extracted/assets`; classify compatibility; integrate playable pets/skills/gacha; grant verified special variants to minh with dry-run manifest and backup.
5. **P6 Search/Teleport**: trace real client request IDs/contracts from Lua; implement real handlers (no fake ACKs). Fail-closed ACK remains in place for unknown requests.
6. Batch-audit remaining Adventure structural blockers and run Normal/Elite/Hero plus three consecutive clears; resolve missing chest/sweep reward references before enabling them. Files: `server/adventure_config.py`, `server/adventure_sweep.py`, `server/handlers/map.py`, `server/reward_config.py`, `server/launcher_preflight.py`, `docs/reconstruction/ADVENTURE_BATCH_COVERAGE.md`.
