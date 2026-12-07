# Official launcher parity

## 2026-12-07 · Một launcher, một database gameplay

`./server/run_all.sh` và `./server/run_all.sh doctor` dùng chung preset, catalog và Python source trong checkout chính. Launcher kiểm tra `monster2_db` và role `monster2` trước khi mở dịch vụ. Các lệnh profile cũ bị từ chối. Tùy chọn local và cờ thanh toán mô phỏng vẫn theo cấu hình chính.

### Kết nối Waydroid

- Khi bắt đầu, không có listener 8080/5568. HTTP 8080 trả `Connection refused`. Nhật ký unit trước đó ghi HTTP child bị kill rồi launcher thoát 137. Chưa có bằng chứng đủ để xác định tác nhân gửi tín hiệu.
- Bridge host `192.168.240.1/24` tồn tại, nhưng container đang frozen và sau khi thức dậy không có địa chỉ IPv4. Restart session Waydroid hiện có làm DHCP cấp lại `192.168.240.112`. Giữ APK và dữ liệu app hiện có.
- Module địa chỉ trong APK cài đặt khớp HTTP `192.168.240.1:8080` và TCP `192.168.240.1:5568`. Android nhận `200 OK` từ discovery. Sau restart revision `9a968c8922a9b0331d66aa110b21b052bde7d5a3`, HTTP/TCP PID `149160/149161` phục vụ hai cổng đó. Login có ACK code 0 cho `2130/2126`, `131/132`, `2156/2183` và `770/747`; màn World Scene tải xong. SHA256 APK `35475aff376475240daffd175fdc09496cb6e32bf950f7a26d221ba0e9f9a707`.
- `doctor` ghi hash catalog, bind và APK tham chiếu. Probe chỉ đọc từ role `quagmihn` trên chính `monster2_db` bị từ chối bởi guard role. Kiểm thử thuần có 124 pass và 59 skip fixture DB cũ. Log và ảnh cục bộ ở `~/.local/state/monster2/production-first-20261207/`. Để nhường cổng cho launcher chạy thủ công khi unit vẫn hoạt động, dừng `systemctl --user stop monster2-production-first.service`.

### Kiểm kê và dọn dẹp

| Phân loại | Xử lý |
| --- | --- |
| REQUIRED_RUNTIME, REQUIRED_SOURCE, REQUIRED_ASSETS | Giữ launcher, Python, SQL, catalog, Lua, asset gốc và đầu vào build APK. |
| REQUIRED_TESTS, DOCUMENTATION | Giữ test và guard của fixture, công cụ phục dựng, báo cáo lịch sử. |
| GENERATED_BUILD, TEMPORARY_LOG | Giữ APK cài được và bằng chứng đang tham chiếu. Xóa 91 bytecode cache có thể tạo lại từ sáu thư mục đã kiểm tra. |
| OBSOLETE_QA | Prune metadata của một worktree không còn thư mục. Bỏ mẫu `server/.env.play.example` hết công dụng và lưu file `server/.env.play` ra ngoài Git. |
| OLD_BACKUP, UNREFERENCED_FILE | Giữ backup phục hồi và dữ liệu hoặc artifact chưa chứng minh được là dư. 162 lượt xóa artifact có trước vẫn để ngoài commit. |

Trước khi dọn PostgreSQL, xác minh tên, owner, kết nối đang hoạt động và tham chiếu launcher. Đã lưu custom dump cho `monster2_db` và năm DB cũ. Cả sáu archive qua `pg_restore --list`, giải mã toàn bộ và xác minh SHA256. Phiên này không tạo database để chạy restore thử. Archive và checksum nằm ngoài Git trong thư mục state riêng.

Đã xóa theo tên `monster2_test_db`, `monster2_restore_content_5b9f98eb`, `monster2_restore_gacha_b4bbb27f`, `monster2_restore_purchase_1217ccbe` và `monster2_restore_verify`. `monster2_play_db` đã không tồn tại trước phiên. Giữ `monster2_restore_verify_20261118` vì `pg_dump` gặp `permission denied for table accounts` trên bảng thuộc role `postgres`. Giữ `pet_alliance_2_emu` vì chưa xác nhận thuộc quy trình này. Launcher chỉ dùng `monster2_db`.

## 2026-11-28 · Connection recovery after stale listener mixup

The client was stuck at the start screen with the
"Your network is unstable" message. The live listeners on the Waydroid bridge
were leftovers from a `server/run_all.sh test` process:

- HTTP `192.168.240.1:18080` (`http_gateway.py` PID 58561)
- TCP `192.168.240.1:15568` (`game_socket.py` PID 58562)

Both served the isolated `monster2_test_db`, while the official local profile
expects HTTP `192.168.240.1:8080` and TCP `192.168.240.1:5568 against
`monster2_db`.

After stopping only those stale processes and starting `./server/run_all.sh`
again, the doctor run passed, the launcher served HTTP 8080 / TCP 5568 on the
Waydroid bridge, and a cold Waydroid relaunch of `com.petalliance2.sea` reached
a fully acknowledged login (platform login, device bind, client info, device
login, pet query) followed by successful gameplay ACKs. Details and evidence
live in [CONNECTION_FAILURE_ROOT_CAUSE.md](CONNECTION_FAILURE_ROOT_CAUSE.md).

[Current parity evidence](EXECUTION_CHECKPOINT.md)

## Acceptance on 2026-11-25

Run A launched `server/run_all.sh` as the official user service. Run B
started with `./server/run_all.sh` from the project root in an ordinary
terminal. Both reported commit `5f9a078efb8f15b6ab47a71228309b6149d26958`,
the same source directory, Waydroid endpoints 192.168.240.1:8080 and :5568,
and `monster2_db` as `monster2`. Each HTTP and TCP child verified its own
pool. Run A used PIDs 14320 and 14321. Run B used 14897 and 14898.

The normalized startup records match byte for byte, including the
configuration paths and hashes, expected APK, simulated payment mode
and commit. The HTTP version responses also match byte for byte. The
Gacha catalog hash is
`30e863eb46d64ff40f5d137cca98685a4993fd1e1495493249555afa74247900`.
The previous manual replay also tried a second launch while both ports
were owned. It returned the listening PIDs and preserved both processes.
Ctrl+C exited 130 and released both listeners.

Evidence is stored locally in `artifacts/gameplay-runtime-20261124`,
including `launcher-a-5f9a078.log`, `launcher-b-5f9a078.log`, their
matching `.identity` files and `version-a.xml` / `version-b.xml`.

[Current parity evidence](EXECUTION_CHECKPOINT.md)
# 2026-11-26 Pet and economy deployment

The official project is `/home/quagmihn/Project/monster2_rebuild`. The
default `server/run_all.sh` command selected private local payment,
VIP Shop unlimited, the three verified local Gacha pools, and
`monster2_db` as role `monster2`. The controlled Waydroid suite used
the same launcher in test mode. Both listeners independently logged their
database identity. `./server/run_all.sh doctor` provides the report
while the production listeners are already active.

The first production start on gameplay commit `3fb9561` opened HTTP 8080
as PID 20023 and TCP 5568 as PID 20024. The dirty flag at that start
reflected pending documentation changes. The final startup log recorded
with the documentation commit is `production-launcher-final.log` under
`artifacts/pet-economy-20261126/`.

The backup in that folder has SHA256
`93367692c8ed72d7d758c70ca800367ff3bff83a108c0a56d41aae156a20ab2f`.
Restore verification is in `restore.log`. Rollback uses the previous
server source and the preserved `installed-base.apk` with the same
signing certificate. Both new ledger tables can remain in place. Keep
the owner character and any newer transactions if a release rollback is
needed. The signed current APK and all QA evidence are recorded in the
[execution checkpoint](EXECUTION_CHECKPOINT.md).

## 2026-11-26 · Private freedom and expanded economy

The official `./server/run_all.sh` started the clean milestone `4768edb6afe0e1e6ae9ed7ac155a1496a649c3d6` and then the profile fix `822403b93b73b337e49dff208a56222dfe426287` from `/home/quagmihn/Project/monster2_rebuild`. Final HTTP PID 13990 listened on 8080 and TCP PID 13991 on 5568. The final startup marked the worktree dirty due to the pending report edits. Both listeners bound to the Waydroid bridge and independently authenticated to `monster2_db` as `monster2`. The integration profile used `monster2_test_db` as `quagmihn`.

- Payment provider `local` and simulated checkout are active on the private profile.
- The launcher prints the three freedom/storage flags, source and effective Gacha pool hashes, content hashes, and the expected APK hash. The effective Gacha pool SHA256 is `a145820735be48148e59543dfee6e4cce7fc6fa52a1329f793f8ec0de33ac677`.
- The installed APK is package `com.petalliance2.sea`, version code 7, SHA256 `e0c0fb48914610f158de5368cd45218534bdac77b9495bfe16032f74628cf10c`. `apksigner verify` confirmed signer SHA256 `f6a9b74ac979b6f3c221eb0b21789619b1238c89ca813b9033a60425cf489a3a`. The previous APK remains in `dist/` for rollback.
- The production dump `artifacts/freedom-level50-20261126/monster2_db-before.dump` has SHA256 `5a8f7db861ecae098a6f11fdd32092dace91cf48e7216d30bfce17ffb4266111`. It was restored in a separate socket-only cluster under a non-superuser role. The restore contained 207 constraints, 5 characters, 72 Pets, 83 inventory rows, and the matching owner state.
- The release suite passed 141 tests with `TEST_DATABASE_URL=postgresql:///monster2_test_db` and zero skips. The APK overlay's Lua files also passed `luac -p`. Deployment uses existing DB tables and the character JSON field.

## 2026-11-27 · Chest, Market and Adventure economy

`./server/run_all.sh doctor` verified the local profile, release APK, target content hashes, 90 Market offers, 236 chest plans and 270 sweep configurations. The local startup exposed HTTP 8080 and TCP 5568 on `192.168.240.1`. HTTP PID 3602 and TCP PID 3603 independently connected to `monster2_db` as `monster2`. The startup recorded clean code `4d088379d84067b4a06deb420273059e0a708ef7` and the official project source path. QA ran the same source through the launcher's `test` profile, connecting to `monster2_test_db` as `quagmihn`.

- Installed package `com.petalliance2.sea`, version code 7. Installed APK SHA256 `dafb7f8c1dd5a877d6c6d07e440f5c504cb5bb125aa2389f0bd6a9cb24f4f2e3`. The existing signer SHA256 `f6a9b74ac979b6f3c221eb0b21789619b1238c89ca813b9033a60425cf489a3a` allowed updating in place, with app data retained.
- `minh` was verified in PostgreSQL and on cold Waydroid login as account 6, character 2, Level 50 and VIP 20. Live Market displays 999999999 silver; the genuine stored balance remains 10600. Ground taps in the live Town also produced 45 → 35/code 0. Owner purchase resources were preserved during acceptance.
- Backup SHA256 `9ddee5cfad95db65aaede4185b4df33e4b3488963bde58a1990924abf2889dca`. The backup was restored as a non-superuser in an isolated PostgreSQL cluster before deployment. No schema migration was needed. Source and APK rollback points are `822403b93b73b337e49dff208a56222dfe426287` and `dist/monster2_local-freedom-runtime.apk`. Keep newer player state if rolling back source or APK.
- PostgreSQL regression passed 150 tests with no skips. Changed Lua files passed `luac -p`, and the APK passed signature and alignment checks.

Artifacts under `artifacts/adventure-economy-20261126/` include `live.log`, `doctor-final.log`, `live-minh-cold-login.png`, `live-minh-market-silver.png`, both QA logs, and the isolated backup verification. The artifact directory is local to the project machine.

## Arena lobby, Market and Pet progression · 2026-11-27

The active official invocation is `./server/run_all.sh` from `/home/quagmihn/Project/monster2_rebuild`. Revision `31363ce4fdd686735024ff437131554c1d660571` serves from its tracked server tree. The launcher reported a clean checkout. At 16:47 ICT, HTTP 86388 and TCP 86389 independently verified `monster2_db` as `monster2`; both ports bind to 192.168.240.1. The QA test profile verified the same catalogs against `monster2_test_db` as `quagmihn` and was stopped before the local profile started.

| Checked value | Recorded identity |
| --- | --- |
| APK SHA256 | `dafb7f8c1dd5a877d6c6d07e440f5c504cb5bb125aa2389f0bd6a9cb24f4f2e3` |
| Installed signing certificate SHA256 | `f6a9b74ac979b6f3c221eb0b21789619b1238c89ca813b9033a60425cf489a3a` |
| Market pricing SHA256 | `5b1acca7265f6d0b6b689914ba25180166bf21a8aab9330e911197a0290257e1` |
| NPC catalog SHA256 | `3058108688d9739e898edb30473bd64634f285093e68e17478296735a56724db` |
| Effective Gacha pool SHA256 | `a145820735be48148e59543dfee6e4cce7fc6fa52a1329f793f8ec0de33ac677` |

The backup and isolated restore preceded the additive Pet training and Relation column. For rollback, restart the previous server revision with the same configuration and leave the additive column in place to retain any new Pet progression. If an individual data correction is necessary, use a targeted transaction against the recorded affected rows. The safety evidence is in `artifacts/arena-missions-20261127/`.

## 2026-11-29 P0/P1 runtime check

- `server/run_all.sh` unchanged in this session; `bash -n server/run_all.sh` OK.
- `./server/run_all.sh doctor` PASS (DB `monster2_db`, role `monster2`, HTTP `192.168.240.1:8080`, TCP `192.168.240.1:5568`, APK hash match, local payment).
- Official launcher remained the only runtime used for checks; no second server implementation started.

## 2026-11-29 · Super Evolution and Adventure runtime

- The authoritative launcher was restarted from `/home/quagmihn/Project/monster2_rebuild/server/run_all.sh local` on commit `dc14300741eff14e8c871440f1d9c74f78c2da16`. It runs under the transient user unit `monster2-local-20261129.service`. Startup recorded the canonical server directory, `/usr/bin/python`, asyncpg 0.31.0 and the canonical `server/client_config.py`.
- The test instance used HTTP 18080 and TCP 15568 on the Waydroid bridge and was stopped before the official restart. The official listeners are HTTP 8080 and TCP 5568 on `192.168.240.1`, with `monster2_db` and role `monster2`. Startup PIDs were HTTP 18465 and TCP 18466. The private test used `monster2_test_db` and role `quagmihn`.
- Startup hashes match between test and local for all six shared manifest groups covering maps, quests, Pets, items, market and events. The expanded Gacha file SHA256 is `278f1382dddeb712331110c943532f4482fd8b2a6c94c7250fc7d570ce3d7f37`. Both processes loaded effective pool SHA256 `5193d7ce7d99984ac6ae947544ea6453e51cf5d5c53cf393a58ab7855cd0e562`.
- APK `com.petalliance2.sea` version code 7 was updated with `adb install -r`. Its SHA256 is `174dbd6b96e5f98ac9951c0105f1898e6837ebc60b45e1417f049eb3e11f7ddd` and its signer SHA256 is `f6a9b74ac979b6f3c221eb0b21789619b1238c89ca813b9033a60425cf489a3a`. The previous APK remains in `dist/` for rollback. The isolated QA APK has identical gameplay assets and a separate package and endpoint.
- The production backup `~/.local/state/monster2/backups/monster2_db_20261129_101744_before_official_restart.dump` has SHA256 `285622afec0328ffac007902e5bf60f0010ceb0be6a653e8991b6d3e81ea1ff4`. It was restored in a single transaction to `monster2_restore_verify`. Counts and row digests matched for characters, Pets, inventory, quests and Adventure clears before the restart. The official migration adds Gacha receipt and pity schema via the existing launcher path.
- Full isolated regression ran 170 tests. 169 passed. The pre-existing seven-day expiry test still expects rejection after seven days. Commit `3143cea` removes that rejection and predates this cycle.

The official unit subsequently restarted the same launcher at `7f55eb4fa73b62308f4360af1ec06504f4132b60` with HTTP PID 35964 and TCP PID 35965. The selected runtime files still come from the authoritative server directory and the APK hash is unchanged. The second release corrects the world gift quest notification and requires no additional schema change. Both temporary test listeners were stopped before each release start.

The same launcher started the quest prerequisite releases at `8eb17c83957b9963d12af9071a9627596f7217ca` and `0585c9bbba1c079bbccb304e1e4a22919402e91e`. Both profiles used the same gameplay catalog hashes and canonical Python module path. Cold Waydroid login in the isolated database recovered 2015 from the fixture. Official cold login recovered 2015 from the earned trainer result and then completed 10051.

The official launcher then started Adventure NPC rewards at `d6642433fed0882a04bef997b0ee8cab0ee36bb4`, HTTP PID 77715 and TCP PID 77716. The compatible APK remains version code 7 with the hash above. The isolated Waydroid replay used the same NPC, reward and Adventure data and fought both trainers. Its test-only map visibility flag did not mark any quest or map completed. Its listeners were stopped before the official restart. These quest and NPC releases did not need a schema migration.

The latest PostgreSQL regression command was `cd server && TEST_DATABASE_URL=postgresql:///monster2_test_db python -m unittest discover -s tests -v`. It executed 173 tests, including 172 passes. The only failure is the previously recorded seven-day expiry case. The full local log is `/tmp/monster2-cycle/final-suite.log`. The five modified Lua modules decrypted from the active APK passed `luac -p`.

## 2026-12-03 · Seven-day milestone smoke

- The canonical `server/run_all.sh` reported gameplay revision `4b22d25913549bf16a35b1e9faad837588cfa847`. Both Python processes ran from `/home/quagmihn/Project/monster2_rebuild/server` with a pool verified on `monster2_db` as `monster2`. HTTP PID 13404 bound `192.168.240.1:8080` and TCP PID 13405 bound `192.168.240.1:5568`. The world-list GET returned the same TCP address. The launcher reported a dirty tree due to existing handoff and artifact edits.
- Waydroid used `com.petalliance2.sea` version code 7. Installed SHA256 `174dbd6b96e5f98ac9951c0105f1898e6837ebc60b45e1417f049eb3e11f7ddd` matched doctor. The isolated `test` profile used `monster2_test_db` as `quagmihn` and was stopped before starting `local` on the same ports.
- No schema migration was part of the patch. Before official startup a custom-format dump restored successfully in a socket-only PostgreSQL cluster. Live and restored counts matched for characters, Pets, inventory and public constraints. The private dump and evidence remain under `~/.local/state/monster2-seven-day-20261203/`.
- Cold Waydroid login reached the world and opened Seven-day on the production process. The expired state was verified; the client did not send a claim or purchase request. See [Seven-Day acceptance](SEVEN_DAY_COMPLETE_ACCEPTANCE.md).
