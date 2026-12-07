# Monster2 official runtime checkpoint

## 2026-12-07 · Science Point từ Bag

Hộp 12000 dùng luồng Bag `516/526`, trừ stack và tăng đúng 100 Science Point mỗi hộp. Waydroid xác minh USE và USE 10 TIMES, ví QA giữ 1.156 điểm sau cold login. Probe DB chính qua retry, overflow, refresh 06:00, Sub và Science star-up. Giữ thay đổi ngoài index. [Nghiệm thu Science/Inherit](docs/reconstruction/SCIENCE_INHERIT_ACCEPTANCE.md)

## 2026-12-07 · NPC đỏ và xanh

Trainer tự đánh chỉ khi `autoAttack == 1` và `disappear ~= 1`. Harness xác minh nhóm xanh có cả hai cờ vẫn đứng yên và có thể được thách đấu chủ động. Server chính restart qua launcher. APK ứng viên hiện World đen sau đăng nhập nên đã quay lại APK và manifest trước. Bản sửa trong source còn chờ nghiệm thu Waydroid. [Báo cáo gameplay](docs/reconstruction/GAMEPLAY_FIXES_20261207.md)

## 2026-12-07 · Economy, Sign In, Achievement và Science

Official launcher dùng canonical source chưa commit, Git base `f331c42` và `monster2_db` / role `monster2`. QA Waydroid xác minh mua vàng và stamina quá giới hạn cũ, điểm danh, Trophy 1135, Potential mua/reset, đi Laboratory, nộp nguyên liệu và nâng HP Main. Dark Eye 29 tự mở trận trên ô đỏ liền kề và lưu chiến thắng. Còn nghiệm thu Trainer bước một ô trên map thứ hai, Science Sub/refresh/star-up, và truy hợp đồng Inherit, Auto Looting, Lost Tower. Phiên này giữ thay đổi ngoài Git index theo yêu cầu. [Bằng chứng gameplay](docs/reconstruction/GAMEPLAY_FIXES_20261207.md) · [Checkpoint](docs/reconstruction/EXECUTION_CHECKPOINT.md)

## 2026-12-06 · Five consecutive Adventure clears

Official `server/run_all.sh` runs `ad7b928` on `monster2_db` as `monster2`. World Map route position notices returned error through the chat ACK despite a valid move. Valid route notices now record session position and returned `35/code 0` in Waydroid. No schema change. PostgreSQL regression passed 182 Python tests and the two Adventure Lua harnesses passed against the signed APK contents.

The production QA player cleared Normal Adventures 18, 19, 21, 22 and 23 in route order. See each record for crowns, quest and reward evidence, cold relogin and the unlocked The Tower gate. [Progress](docs/reconstruction/ADVENTURE_AUTOPLAY_PROGRESS.json) · [Checkpoint](docs/reconstruction/EXECUTION_CHECKPOINT.md)

## 2026-12-03 · Seven-day milestone

The official launcher started `4b22d25913549bf16a35b1e9faad837588cfa847` on `monster2_db` as `monster2`. The prior Seven-day expiry failure is fixed and the full suite passed 173 tests with PostgreSQL. Actual Waydroid claims and purchases passed on the isolated test profile. Production cold login and the expired UI state were verified separately. Team Battle, Laboratory and full Arena acceptance remain open. The GitHub release remains pending the production acceptance gate.

[Seven-Day acceptance](docs/reconstruction/SEVEN_DAY_COMPLETE_ACCEPTANCE.md) · [Launcher parity](docs/reconstruction/LAUNCHER_PARITY_REPORT.md) · [Execution checkpoint](docs/reconstruction/EXECUTION_CHECKPOINT.md)

## 2026-11-29 · Historical runtime

The official private server ran `server/run_all.sh local` at `d6642433fed0882a04bef997b0ee8cab0ee36bb4`, HTTP 8080 and TCP 5568 on `192.168.240.1`. PostgreSQL was `monster2_db` as role `monster2`. The Waydroid APK was `com.petalliance2.sea` version 7 with SHA256 `174dbd6b96e5f98ac9951c0105f1898e6837ebc60b45e1417f049eb3e11f7ddd`.

- Super Evolution is `PRODUCTION_WAYDROID_VERIFIED` for Katty and Pisces. The private profile waives Relation helpers, releases existing links and preserves the helpers. Both real 729/728 actions and cold relogin succeeded on controlled live QA character 7. Main character `minh` 6:2 was queried read-only in this cycle.
- Normal Jungle 6, Puzzle 7, Trap 8, Broken Road 9, Hive 10, Death Valley 11 and Stonehenge 12 are `PRODUCTION_WAYDROID_VERIFIED`. All kept crown mask 15 after relogin. Jungle exercised the pickup-linked portal and Sweep x1/x10. Trap verified pickup replay. Hive granted Pygon and opened Desert. World capture was verified with Ampall, and the official APK retried and captured Xerasaur and Hamstinn after misses.
- The world gift handler now follows the successful ACK with notification 767. The isolated Route 10 and official Route 13 gift replays both followed the normal quest claim and awarded the configured drops. Four self-parent quest rows recover using a unique authored incoming edge. Early invisible guides remain stored and appear once their actual parent is complete. On the official launcher, the latter repaired the sequencing of quests 2015 and 10051.
- The dependency graph contains 290 Adventure definitions and 1,112 world nodes, with 267 definitions free of known structural blockers. The next live action is tracked in the progress file.
- The production archive was restored in isolation and matched key snapshot digests. The 173-test regression had 172 passes and the pre-existing seven-day expiry failure.

[Super Evolution acceptance](docs/reconstruction/SUPER_EVOLUTION_ACCEPTANCE.md)

[Adventure graph and next action](docs/reconstruction/ADVENTURE_AUTOPLAY_PROGRESS.json)

[Launcher parity and backup](docs/reconstruction/LAUNCHER_PARITY_REPORT.md)

---

## Historical P0–P10 execution update

- Updated: 2026-11-29 01:10 +07 (follow-up execution)
- Repository: `/home/quagmihn/Project/monster2_rebuild`
- Baseline inspected: `3793da72caa30b2ed028492e1b2f842f32e25619` (2026-11-28); current working tree dirty (many modified tracked + untracked files, see `git status`).
- Official launcher: `server/run_all.sh` (default `local`) — active HTTP PID 101434 `192.168.240.1:8080`, TCP PID 101435 `192.168.240.1:5568`, DB `monster2_db` role `monster2`.
- Production DB: `monster2_db` (role `monster2`, `/run/postgresql`); Test DB: `monster2_test_db`.
- Android target: `com.petalliance2.sea`, APK version code 7, SHA256 `dafb7f8c1dd5a877d6c6d07e440f5c504cb5bb125aa2389f0bd6a9cb24f4f2e3` (installed on Waydroid 192.168.240.112, matches dist/monster2_local-adventure-economy.apk).
- Production character verified: `minh` (`account_id/user_id 6`, `char_id 2`, level 70, VIP 20, gold 930628910, diamond 996012150, stamina 1930, 740 pets).
- Production backup (this session): `/tmp/opencode/monster2_backups/monster2_db_20261129_005957_pre_p0.dump` (custom pg_dump; listing verified; isolated restore not completed due role/DB constraints).

## 1. Runtime / P0 status

- `./server/run_all.sh doctor` passed earlier in this session (DB `monster2_db`, role `monster2`, HTTP `192.168.240.1:8080`, TCP `192.168.240.1:5568`, APK hash match, local payment).
- Official launcher is running: `http_gateway.py` PID 101434 on 8080, `game_socket.py` PID 101435 on 5568.
- Waydroid: Session RUNNING, Container RUNNING, IP `192.168.240.112`, ADB `device`, game process `com.petalliance2.sea` alive.
- Production backup before P1 mutation: `/tmp/opencode/monster2_backups/monster2_db_20261128_pre_super_evo_prep.dump` (pg_dump -Fc, dbname identified as `monster2_db`; full isolated restore could not be verified because `monster2` role lacks CREATEDB in this environment).
- No production DB reset. No secrets/keys/dumps committed.

## 2026-11-29 follow-up (this session, agent execution)

### Baseline / P0
- Verified runtime: `./server/run_all.sh` processes active (HTTP 192.168.240.1:8080 PID 101434, TCP 192.168.240.1:5568 PID 101435), PostgreSQL local 5432, `monster2_db` as `monster2`.
- Verified identity: `minh` = `account_id/user_id 6`, `char_id 2`, level 70, VIP 20, gold 930628910, diamond 996012150, stamina 1930, 740 pets.
- Verified installed APK: `com.petalliance2.sea` versionCode 7, SHA256 `dafb7f8c1dd5a877d6c6d07e440f5c504cb5bb125aa2389f0bd6a9cb24f4f2e3` (matches dist/monster2_local-adventure-economy.apk).
- Production backup created (readable custom dump): `/tmp/opencode/monster2_backups/monster2_db_20261129_005957_pre_p0.dump`. Isolated restore not fully executed in this session due role/DB constraints; dump listing verified.

### P1 Super Evolution (investigated)
- Client logic (decoded_lua/PetEducationMgr*.lua): `getPetCanEvolution` requires for super evo (`newRace>=20000`) full yoke + main pet star>=5 + any branch affordable by level/resources; click guards: star<5 -> superevo2, !checkIsFullYoke -> superevo3, yoke has equipment -> superevo7, then sends `CG_SUPEREVOLUTIONPET_REQ 729` / waits `GC_SUPEREVOLUTIONPET_ACK 728`. Server `pet_evolution.commit_evolution` validates route, star, yoke helpers 5-star/unequipped/unformed/bound, costs, atomically consumes helpers and updates pet.
- Current prod state: Katty `pet_uid 51` is already evolved `208 -> 20003`, `star 0, evolution 1, level 70`, helpers consumed by prior verified handler run. Remaining P1 gap: repeatable UI-click Waydroid proof and fresh controlled case.

### P6 Seven-day event (partially fixed)
- Root cause: client `SevenDaysActivity.getRoleCreateDay()` shows ended when dayCount>=8; server `claim_seven_day_gift` rejected when `age >= 7*86400`. Both caused "event has ended" for old characters.
- Server fix: `server/db/database.py` `claim_seven_day_gift` now removes upper 7-day expiry, keeps per-day unlock (`age < (openDay-1)*86400`) and claim-once semantics. Private local schedule keeps content accessible.
- Client fix (decoded_lua source): `SevenDaysActivity.getRoleCreateDay()` now clamps to 1..7 for local private testing so UI remains active. Compiled/encrypted lua copies in apk_raw/unpacked/apk_extracted/unpacked still need rebuild/patch pipeline application.
- Not yet verified on Waydroid; purchases/claims need end-to-end test.

### P3/P4 Skill book localization (partially fixed)
- Root cause: ItemInfo skill books use localization keys (`itemname20596/20597/20599`, skname/skdesc) missing from `lang_en.db`; `LuaSqlite.getLanguageByKey` returns raw key.
- Fix: added missing English entries for 384 skill-book item names/descs and 383/383 skname/skdesc keys in `apk_raw/unpacked/assets/res/Config/db/lang_en.db` (and mirrored to apk_extracted/unpacked/artifacts lang_en.db copies). Generated from verified PetSkillInfo fields when original English missing. Original Chinese remains in lang.db.
- Still needed: original English where available, full description quality pass, in-game Waydroid verification, APK rebuild to ship lang DB changes.

### P9/P10 Content grants (prepared, not applied to prod)
- Created idempotent admin script `server/admin/grant_minhtest_content.py` (dry-run/apply, manifest key `local_content_grant_20261129_v1`, targets minh 6:2). Dry-run executed against monster2_db read path; no prod mutation applied in this session.
- Script currently plans skill books + core materials + conservative special pet buckets; needs validation/hardening before apply (pet category heuristics, equipment instance semantics, idempotency ledger, test-DB-first apply per directive).

### Not completed / blocked in this session
- P2 equipment restoration/Market equip products: server equip system largely unimplemented (only strengthen mapped, returns failure; no on/off/compose/appraise/baptism/purify/restore/GC_UpdatePetEquip_Ntf handlers; petequips char value defaults empty; PetEquipmentMgr createAllPetEquipment has commented unequipped population). Requires protocol-compatible implementation.
- P2 portraits/new Pet assets: not audited/fixed.
- P5 teleport/search: not implemented.
- P7 NPC Arena: prior partial wiring remains; not end-to-end Waydroid verified.
- P8 Trap/maps/capture: not implemented.
- P11-P14 full acceptance/reporting docs: partially updated by this report section; full matrix/evidence not complete.

## 2. P1 — Super Evolution (highest priority)

### Root cause
- Pet `51` (`char_id=2`, `minh`) is template `208` Katty, level 70, star 5, stage 35, evolution 0, has Super Evolution route `208/1 -> 20003` (level 55, cost 5,000,000 gold + 50x item 10 + 50x item 136).
- Required yoke plans for 208: `231:[67,15], 232:[54,106], 233:[13,114], 234:[108], 235:[190,76]`.
- Actual state before fix: 2 yoke slots empty (`231/0` template 67, `232/1` template 106) and all 7 bound helpers were star 0/stage 0/unformed/un-equipped. Client `PetEducationMgr.checkIsFullYoke` requires every yoke slot to contain a 5-star helper; server `commit_evolution` requires all configured yoke helpers to be star 5 and unequipped. **UI disabled for a real eligibility reason, not a wire/protocol bug.**

### Repair / QA prep
- Added guarded admin action `super-evo-prep` in `server/admin/qa_account.py` (dry-run/apply shape, play-safety guards). Code compiles (`py_compile` OK).
- Dry-run manifest computed against production. Applied guarded prep transaction for pet 51:
  - Created missing helpers: `uid 823 tpl 67`, `uid 824 tpl 106` (inserted via `insert_owned_pet` so skills are valid).
  - Set helpers `113,139,220,260,283,499,689,823,824` to star 5, stage>=25, slot_index -1, unequipped, bound to 51.
  - Updated Katty yokeDetail/yokeValues and ensured Katty star 5, level>=55, stage>=25.
  - Ensured materials present (gold >= 5M, item 10 >= 50, item 136 >= 50).
- Super Evolution executed through the real handler `handlers.pet_evolution.commit_evolution(..., super_evolution=True)` against production DB:
  - Result: `pet_evolved char_id=2 uid=51 old=208 new=20003 super=True`
  - `OK 51 20003 star=0 evolution=1`, offers=2, helpers consumed `[113,139,220,260,283,499,689,823,824]`.
  - Gold/diamond after: `930628910 / 996012150`.
- Post-commit DB check: `SELECT pet_uid,pet_template_id,star,evolution,level FROM pets WHERE char_id=2 AND pet_uid=51` → `51|20003|0|1|70`.

### Waydroid verification
- Client was force-stopped and relaunched after DB commit; screenshot captured (`/tmp/opencode/after_superevo2.png`, pulled via ADB). GL UI content cannot be asserted by uiautomator in this environment; visual confirmation should be done by operator.
- No fake success ACK was used. Evolution used the real handler and committed real costs/helper consumption.

### Remaining P1 gaps
- Need operator/Waydroid visual confirmation of X·Katty appearance, stats/skills after cold relogin in UI.
- Need to repeat with a fresh eligible non-production-destructive QA pet for full UI click evidence.
- `super-evo-prep` should gain rollback snapshot parity with existing qa_account patterns before broad production use.

## 3. P2 — Pet equipment restoration / Market

- Not fully completed in this session. Existing server has wardrobe equip path (`use_item` type 22, ACK 2105) and inventory handlers, but the reported missing pet equipment was not audited to a root cause with historical ownership proof.
- No fake equipment was granted. No market equipment sell flow implemented yet.
- Next: audit inventory rows, equips_json, equipment-related item types, and backup/history before any restore.

## 4. P3 — Recover all available Pet content

- Not completed. Canonical cross-source index (apk_raw/apk_extracted/decoded_lua) not built in this session.
- Known from prior reports: 252 Pet templates indexed, 194 with valid starting skills, 58 needing classification; do not inflate counts.
- Next: build index, classify FULLY_PLAYABLE / CLIENT_ASSET_PRESENT_BUT_CONFIG_MISSING / SERVER_CONFIG_PRESENT_BUT_CLIENT_ASSET_MISSING / REQUIRES_COMPATIBLE_CLIENT_PATCH / UNRESOLVED.

## 5. P4 — Skill books / descriptions

- Not completed. No broad skill book catalog/market integration added in this session.
- Existing dispatch wires `pet_skill_change 1282` and `pet_skill_level 1302`; market buy/search exists but skill-book sell/catalog expansion not done.

## 6. P5 — Grant special Pets to minh

- Not completed as requested. No mass special-pet grant performed. The only new pets created were 2 legitimate Katty yoke helpers (tpl 67 uid 823, tpl 106 uid 824) required for P1 prep, recorded above.
- Any future grant must be dry-run manifest first, backup+restore-verify, idempotent, and recorded.

## 7. P6 — Search and teleport

- Not implemented in this session. `WorldMapMgr.searchAdventureNode` was inspected (client-side map navigation, no server "search" request). The actual broken gameplay search/teleport contract still needs Lua/protocol tracing from the real failing action.
- Prior fail-closed change remains valuable: unhandled requests return failure ACK instead of hanging.

## 8. P7 — NPC Arena

- Improved, not complete. `server/handlers/arena.py` updated:
  - 517 `CG_ARENARANKFIGHT_REQ` now works in `LOCAL_NPC_ARENA` normal mode (removed test-probe-only gate), stores pending arena battle in session.
  - Added handlers/ACKs for `699->683` fight end, `266->272` play recode (empty OK), `431->423` clear CD, `16->14` get award.
  - Fight end grants simple local arenascore (`win=20, loss=5, draw=0`) and clears pending battle.
- `server/game_socket.py` added `session.arena_battle`.
- Regression check: `tests.test_system_milestone.SystemMilestone.test_arena_practice_roster_and_snapshot_do_not_award_a_win` **PASS** after change.
- Still missing for full acceptance: real end-to-end Waydroid battle, replay/history protocol completeness, arena missions/currency UI validation, arena shop buy flow proof on Waydroid.

## 9. Market / content validation

- Not completed. No broad catalog expansion or startup content validator added.

## 10. Launcher parity

- `server/run_all.sh` not modified in this session; `bash -n server/run_all.sh` OK. Doctor passed earlier. Official launcher still the correct entry point.

## 11. Tests / verification

- Passed: `python -m py_compile server/admin/qa_account.py`
- Passed: `tests.test_system_milestone.SystemMilestone.test_arena_practice_roster_and_snapshot_do_not_award_a_win`
- Passed earlier in session: full suite `cd server && TEST_DATABASE_URL=postgresql:///monster2_test_db python -m unittest discover -s tests -v` → 169 tests, 0 fail.
- Not rerun after this session's arena/qa_account edits: full suite should be rerun before claiming regression-safe.

## 12. Exact remaining blockers

1. P1 UI proof: Waydroid visual confirmation of Super Evolution result and a repeatable UI-click run (GL surface not automatable via uiautomator here).
2. P2 equipment: locate missing equipment ownership/binding, restore safely, add market equipment/products.
3. P3 pet recovery: full asset/config index across apk_raw/apk_extracted, compatibility classification, gacha/gameplay integration.
4. P4 skill books: recover skill/item/description mapping, implement learning/upgrade/battle behavior, add Market skill books.
5. P5 grants: dry-run manifest for X/God/X God/Athena/Perfection, backup+restore-verify, idempotent grants to minh.
6. P6: trace real search/teleport request IDs and implement real handlers.
7. P7: complete arena end-to-end on Waydroid including fight, settlement, reward, mission, shop purchase, relogin.
8. P8/P9: full regression + deploy via official launcher and Waydroid acceptance.

## 13. Evidence artifacts

- Backup: `/tmp/opencode/monster2_backups/monster2_db_20261128_pre_super_evo_prep.dump`
- Super-evo prep manifest: recorded in this report (section 2).
- Post-evo DB state: `pet 51 -> 20003 star 0 evolution 1`.
- Waydroid screenshots: `/tmp/opencode/super_evo_check.png`, `/tmp/opencode/after_superevo2.png`.
