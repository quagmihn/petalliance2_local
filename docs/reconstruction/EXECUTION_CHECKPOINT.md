## 2026-12-07 · Science Point từ Bag

- Kiểm tra tiếp nối vào `HANDOFF_ONLY` khi quota App Server còn 47% cửa sổ 5 giờ và 4% cửa sổ tuần. Runtime PID `223723/223724`, `monster2_db` / `monster2`, Git base `f331c42`. `doctor`, cú pháp launcher và `git diff --check` qua. QA vẫn có 1.156 điểm và 0 hộp 12000. Chưa chạy nghiệm thu UI mới. Việc đầu tiên khi tiếp tục là Refresh và Sub node 7 trên Waydroid.
- Mở hộp 12000 qua `516/526` dùng loại thưởng Science Point trong catalog, cộng điểm và trừ stack cùng giao dịch. 9988 chỉ hiển thị kết quả, balance thông báo `473`. Probe DB chính qua mở 1/10, trùng token sau kết nối lại và rollback. Refresh 06:00, phí 100/200/300, Sub node 7 và Main star-up cũng qua rollback.
- Launcher restart Git base `f331c42`, HTTP/TCP PID `223723/223724`, `monster2_db` / `monster2`. 188 tests, 129 pass và 59 skip. Inherit tiếp tục từ chối `371/374`, không có tiêu donor. [Ma trận, giao thức và bằng chứng](SCIENCE_INHERIT_ACCEPTANCE.md)
- Waydroid mở 1 rồi 10 hộp, popup ghi 100 và 1.000. QA giữ số dư 1.156 và hết hộp sau cold login. Quota 5 giờ 52%, tuần 5%. Việc tiếp theo xác minh Laboratory Refresh và node Sub 7 qua UI.

## 2026-12-07 · Phân loại Trainer đỏ và xanh

- Sửa `AdvCharMgr.lua` và mở rộng Trainer harness. Phân loại từ hai cờ trong `MonsterGroupManInfo`, tái sử dụng đường `clickEvent → battle_ → 136/210` cho thách đấu tay. 187 test được chạy, 128 qua và 59 skip. Không sửa dữ liệu map hoặc schema.
- Launcher chính đã restart với Git base `f331c42`, working tree chưa commit, `monster2_db` / `monster2`, PID `215333/215334`. APK ứng viên đăng nhập được nhưng World bị đen. APK rollback render bình thường sau cold login. Việc tiếp theo là cô lập đóng gói bằng bản APK trước và thay riêng `AdvCharMgr.lua`. Quota lúc bàn giao 5 giờ 78%, tuần 9%. [Chi tiết](GAMEPLAY_FIXES_20261207.md)

## 2026-12-07 · Economy, Sign In, Achievement, Potential và Science

- Runtime chính nạp mã sửa trực tiếp từ checkout `f331c42` chưa commit, DB `monster2_db` role `monster2`. Hai cờ diamond exchange private-local bật theo profile. APK overlay giữ các resource offset, cài cập nhật cùng chứng thư. APK cũ giữ trong `dist`.
- Bằng chứng QA trên Waydroid gồm Gold lượt 31, stamina lượt 20, calendar day 7, USER STRENGTH I, Potential 101/201/301 và reset, Lab movement, order 61 và Science HP Lv.2. Lua Trainer harness qua. 128 Python qua, 59 skip. Phần mutation probe trên cùng database rollback.
- Dark Eye 29 tự mở trận khi QA bước lên ô đỏ liền kề Krakken và lưu `won`. Ca NPC bước một ô qua Lua harness, còn thiếu ca Waydroid trên map thứ hai và defeated sau reconnect. Inherit `371/374` có failure ACK và chưa dùng donor. Auto Looting và Lost Tower chờ source và trace. Khi bàn giao, App Server báo 10%. Giữ 162 lượt xóa artifact ngoài index. [Ma trận và bằng chứng](GAMEPLAY_FIXES_20261207.md)

## 2026-12-07 · Production-first và đăng nhập

- APK chính đã cold login vào World Scene trên `9a968c8922a9b0331d66aa110b21b052bde7d5a3`. Hai process `149160/149161` chạy từ thư mục `server/` chính, `monster2_db` role `monster2`. HTTP discovery từ Android trả đúng TCP endpoint và ACK `2130/2126`, `131/132`, `2156/2183`, `770/747` đều code 0. [Launcher parity](LAUNCHER_PARITY_REPORT.md)
- Lỗi đầu phiên nằm ở runtime. HTTP cũ thoát 137, HTTP 8080 từ chối kết nối, Waydroid không giữ IP. Đã khởi động official launcher và restart session Waydroid đang có. Không có bằng chứng serializer đăng nhập lỗi. Nguyên nhân hệ thống giết process cũ chưa xác định.
- Giữ một launcher với mode `doctor` và một database/role cho gameplay. Các bài integration cũ vẫn có guard. 124 test qua, 59 skip. Validator của skill và `check-env.sh --doctor` qua.
- Năm DB phụ đã sao lưu và xóa theo tên. Giữ một DB restore thiếu quyền dump. Không reset nhân vật, sửa APK, đổi schema hoặc chạy thêm Adventure. Tiến độ cũ Dark Eye 29 có mask 15 và quest 2048 sau cold relogin, đã cập nhật bản ghi từ bằng chứng phiên trước. Depot 30 là điểm tiếp tục của tuyến QA.
- Người dùng tự chơi qua launcher chính từ đây. Bước tiếp theo khi có lỗi là thu thao tác và timestamp từ Human Playtest, truy HTTP/TCP, Lua và DB trên cùng phiên. [Backlog](IMPLEMENTATION_BACKLOG.md)

## 2026-12-06 · Lô Normal 24–28

- Launcher chính đã restart tại canonical root, revision `f65f1818ed9330536d7e9a61819f57c63480caaf`. HTTP/TCP `90479/90480` lắng nghe `192.168.240.1:8080/5568` với `monster2_db` role `monster2`. APK Waydroid khớp hash trong AGENTS. Bash syntax và `doctor` qua, không cần chỉnh launcher, migration hay thay APK.
- QA clear năm màn Normal qua APK. Ba vương miện mỗi màn, quest `20033–20037` đã nộp. World 3 đạt 24 sao. Sau cold relogin Dark Eye mở, kết quả và Bag giữ trên PostgreSQL. Route 45 bắt Gheist sau một lần trượt và hai Para Ball đã tiêu. Banner Failed của Home được phân biệt với thông báo vị trí route thành công.
- Cả 182 test chạy trên `monster2_test_db` qua sau lô. Ảnh, snapshot và packet log riêng tư ở `~/.local/state/monster2/adventure-batch-20261206/`. 162 lượt xóa artifact có sẵn vẫn ngoài commit. [Bảng nghiệm thu](ADVENTURE_BATCH_COVERAGE.md)
- Lô kế tiếp bắt đầu Dark Eye 29 Normal, unlock quest `2045`, clear quest `20038`. Đồ thị nối 29 → 30 → 31 → 32 → 33. [Tiến độ](ADVENTURE_AUTOPLAY_PROGRESS.json)

## 2026-12-06 · Adventure 18–23

- Production restarted through `server/run_all.sh` on `ad7b92860dd2b94362ce7806402d6bcb887f2d5a`, `monster2_db` / `monster2`, HTTP/TCP PID `19611/19612`. Installed APK `35475aff376475240daffd175fdc09496cb6e32bf950f7a26d221ba0e9f9a707`. No migration. Gameplay writes came from the controlled QA character.
- Last Ditch 18: mask 13, 98 EXP, 10 silver, items 10003/154. First Trainer opening crashed in Android MediaCodec after a valid 136/210, then succeeded after re-entry. Horror Base 19: mask 15, 100 EXP, 10 silver, items 10003/39. Restart and cold relogin preserved both results, World 2 reached 23 and retained claims 9/18.
- Reception 21: mask 15, Officer event 19, 108 EXP, 10 silver, items 10003/41. Route 33 caught Aqusaur with one Para Ball. Gym 22: mask 15, both trees handled by supporting Pet with 722/746, 110 EXP, 10 silver, items 10003/154. Icy Square 23: mask 15, ice switch and all three objectives, 112 EXP, 10 silver, items 10003/40. World 3 reached 9. Quest 20032 and Routes 36/37 committed. Cold relogin retained all five clears and World 3 at 9 stars. Quest 2036 unlocked The Tower.
- `ad7b928` handles configured World Map position notices on a joined channel without changing DB coordinates or accepting normal chat. Before the fix Route 30 showed Failed with 45/35 code 1. After rollout Route 31 and later valid notices returned code 0. The unrelated Home chat channel still lacks relay.
- 182 Python tests passed with `monster2_test_db`, including sweep/retry and route validation. Both Lua harnesses passed on modules extracted from the signed APK. Batch review checked 290 definitions and 318 portal cells, 267 definitions have no known structural errors, 23 have blockers and 145 still include unverified event families.
- Private screenshots and correlated logs in `~/.local/state/monster2/adventure-20261206/`. Working tree retains the 162 pre-existing artifact deletions outside commits. Authoritative quota 99% at start and 8% at stabilization. The Tower is the next map. [Progress](ADVENTURE_AUTOPLAY_PROGRESS.json)

## 2026-12-05 · Exploration production

- `f341cbc` là revision chạy thật qua `server/run_all.sh`, HTTP/TCP PID `45757/45758`, database `monster2_db`, role `monster2`. `doctor` qua và APK đã cài khớp hash `35475aff376475240daffd175fdc09496cb6e32bf950f7a26d221ba0e9f9a707`. Backup cũ đã restore thử thành công. Launcher QA qua `monster2_test_db` và đã dừng.
- Waydroid production xác minh Temple ba sao. Replay Observatory có bốn vàng, hai Trainer và bụi đã dọn, mask `9 → 15`. World 2 theo số clear cũ là 6. Theo số vương miện mới là 16 trước replay và 18 sau replay. Claim mốc 9/18 cấp đúng vật phẩm và 15 kim cương. Cold relogin giữ hai claim, Bag và sao. Hai sweep không tăng tổng. QA trên test DB đã claim cả mốc 27.
- Có 27 mốc thực tế trong 9 world. 180 Python test và hai Lua harness qua. Dry-run trên production kiểm tra 27 clear, không có đề xuất sửa mask. Tất cả thay đổi production trong phiên chơi chỉ do gameplay của tài khoản QA đã có.
- [Báo cáo ảnh, packet và cách tính](ADVENTURE_STAR_AND_EXPLORATION_REWARDS.md). Lô map chưa mở rộng. Điểm tiếp tục là Last Ditch 18 và quest `20028` khi chuyển sang milestone Adventure kế tiếp.

## 2026-12-04 · World Map crowns và Exploration

- Tái hiện Temple bằng Lua từ APK và mask `15` có thật trong DB. Ba vương miện là ba bit mục tiêu, một sao World Map là một độ khó clear. [Báo cáo và hợp đồng wire](ADVENTURE_STAR_AND_EXPLORATION_REWARDS.md)
- Build overlay World Map unsigned, xác nhận ZIP chỉ đổi một module và Lua harness qua. `doctor` xác nhận checkout, `monster2_db`, role `monster2`, APK tham chiếu. Live chưa restart. Không ghi DB, không thay APK đã cài.
- Exploration dùng tổng độ khó clear và `MapStarAward.dat`. Đã tìm được 30 mốc cấu hình, chưa có handler milestone hoặc dry-run repair. Quota đo 13% đầu lượt, 5% trước bàn giao. Bước đầu phiên sau ký overlay để test Temple trên Waydroid QA.

## 2026-12-04 · Adventure QA, Temple Normal

- Waydroid và ADB hoạt động lại sau khi khởi động session, mở UI và kết nối bridge. APK chính đang cài có SHA256 `174dbd6b96e5f98ac9951c0105f1898e6837ebc60b45e1417f049eb3e11f7ddd`. Alias QA đăng nhập trên `monster2_test_db`, role `quagmihn`, cổng `18080/15568`. Launcher canonical chạy revision `9861aed` trên `monster2_db`, role `monster2`, cổng `8080/5568`, HTTP/TCP PID `31943/31944`. Các thao tác gameplay production trong lượt này dành cho nhân vật QA đã có.
- Tomb 16 có mask `15` trong DB và menu ba vương miện sau đăng nhập. Lượt này chưa tái hiện toàn bộ quá trình clear Tomb. Route 25 chạy trận hoang dã và bắt Cottail. Route 26 chạy trận và quest `2025` mở Temple.
- Temple 17 đạt `PRODUCTION_WAYDROID_VERIFIED`. QA chơi hai floor qua APK, thắng hai Trainer, nhặt hai vàng và hai rương, dùng kỹ năng dọn bụi và qua hội thoại Fenix. `3082/2995` thành công. Sau cold relogin, DB và UI giữ mask `15`, biên nhận EXP `96`, vàng `10` và item `10003`, `36` mỗi loại một. Quest `20027` đã nhận. Route 27 (node 59), 28 (node 62), 29 (node 69) và các quest `2026–2028` đã mở Last Ditch 18, gate `47-0`.
- [Công cụ snapshot](../../tools/adventure_playtest.py) kiểm tra database read-only, graph successor, hash APK và mã ACK đã lọc theo nhân vật. Dùng `MONSTER2_PLAYTEST_DSN` với `--char-id ID --after ADVENTURE_ID --device ADB_SERIAL --log PRIVATE_LOG`. Mặc định profile `test`, chọn `--profile local` để quan sát production. Thao tác APK theo màn hình bằng ADB. [Progress JSON](ADVENTURE_AUTOPLAY_PROGRESS.json)
- Audit catalog xác nhận `290` Adventure, `275` có bố cục khai báo, `267` chưa thấy lỗi tham chiếu cấu trúc và `145` còn họ event chưa nghiệm thu. Tổng 50 bài qua gồm 21 Adventure, 4 map identity, 5 registry và 20 gameplay quest. Bằng chứng đã lọc và ảnh QA giữ ngoài Git tại `~/.local/state/monster2/adventure-20261204/`.
- Quota App Server 67% khi khôi phục thiết bị, 15% khi mở Last Ditch. Một Adventure mới đạt nghiệm thu đầy đủ. Lô năm map còn dở. Bắt đầu lượt sau tại Last Ditch Normal 18, quest `20028`, rồi tiếp Route 30 để mở Horror Base. Tài liệu và tool QA là thay đổi duy nhất, production tiếp tục chạy source đã xác minh.

## 2026-12-03 · HANDOFF_ONLY trước đồng bộ Git

- App Server báo 4% quota 5 giờ. `20018/20019` chưa kích hoạt, Waydroid chưa nghiệm thu. Chỉ rà soát Git và tài liệu, để nguyên 162 lượt xóa artifact cục bộ ngoài commit.
- `bash -n server/run_all.sh` và `./server/run_all.sh doctor` qua tại `2bd1c6e`. Doctor xác nhận `monster2_db`, role `monster2` và hash APK tham chiếu. Launcher và runtime production không thay đổi trong lượt bàn giao.
- Bước tiếp theo là khôi phục ADB, lấy hash APK cài và kiểm tra tên cùng avatar `184` qua launcher `test` với tài khoản QA trên `monster2_test_db`.

## 2026-12-03 · Pet đỏ và bàn giao QA

- Canonical `main`, baseline code `07d9825`. Có 52 ID rarity đỏ khi gộp hai nguồn. Registry đích có 46, Supreme hiện có 43. ID `184` qua kiểm tra tĩnh ngoài pool, có tên TW và bị bộ lọc EN chặn. Hai ID `20018/20019` thiếu template đích dù đã có asset và ID dependency kỹ năng. 0 kích hoạt và 0 thêm vào Gacha. [Danh sách ID và phương pháp](MOBILE_ASSET_COMPATIBILITY.md)
- Kiểm tra tĩnh catalog có assertion kiểm tra quan hệ giữa tập đủ kỹ năng, đủ asset và Supreme. `bash -n server/run_all.sh` và `./server/run_all.sh doctor` qua. Doctor kết nối `monster2_db` role `monster2` và kiểm tra APK tham chiếu khớp manifest. ADB không thấy thiết bị, container `FROZEN`. Chưa đo lại APK đã cài hoặc thực hiện test gameplay/QA database trong lượt này.
- HTTP PID `13404` và TCP PID `13405` vẫn lắng nghe. Mốc live gần nhất ghi nhận `4b22d25`. Chỉ cập nhật tài liệu, không có thay đổi gameplay hoặc migration chờ triển khai. Không restart hoặc push. Giữ 162 lượt xóa artifact có sẵn ngoài commit.
- Quota 5 giờ của App Server ghi 7% đầu lượt và 5% trước khi bàn giao. Bước đầu phiên sau là khôi phục ADB, đo hash APK cài rồi kiểm tra avatar và tên `184` trên tài khoản QA chạy từ launcher `test` với `monster2_test_db`. Ghi locale, template ID và log avatar cùng phiên.

## 2026-12-03 · Pet compatibility check and OpenCode index cleanup

- Canonical registry 252 template IDs, alternate 257 with five alternate-only IDs (`20018–20022`). The reference APK already has the five portraits and front/back battle asset sets byte-for-byte. All five lack a canonical target template and English name. Three lack target skill dependencies. Zero new Pet activations, Gacha additions or Waydroid runs for the candidates. [Evidence and blockers](MOBILE_ASSET_COMPATIBILITY.md)
- The audit tool now distinguishes missing from different packaged assets and has a regression fixture. 174 tests passed on `monster2_test_db`. The official launcher passed Bash syntax and `doctor`; live remains on `4b22d25` with `monster2_db`. No production writes, APK update or restart. ADB returned `No route to host`.
- `ab36060` commits the two `.opencode` ignore rules and removes 283 existing Markdown agent files from the Git index. All 283 files were still present locally with identical hashes after removal. The 162 other artifact deletions were kept outside these changes.
- Five-hour quota: 23% at start, 12% at final validation. Resume with the exact APK hash and a captured failing template ID from a controlled Waydroid case before touching avatar mappings. The five alternate-only candidates stay outside acquisition.

## 2026-12-03 · Arena settlement guard

- `05bd3e2` fixes the missing `Reader.vector_strings()` call path by rejecting unverified Arena settlement. Request 517 opens an isolated snapshot only in the explicit QA probe. Lobby and shop remain available. No schema change.
- 173 tests passed on `monster2_test_db`. Framed TCP via the canonical test launcher confirmed lobby and practice startup, two rejected settlements without an Arena score change, and a usable connection afterwards. The QA service was stopped. Live `monster2_db` still runs `4b22d25` with its existing HTTP/TCP processes.
- Waydroid reported a running session, but ADB returned `No route to host`. Production deployment and Waydroid UI acceptance for the guard are pending. See [Arena runtime](ARENA_FULL_RUNTIME.md) and the exact next QA step in [AGENTS.md](../../AGENTS.md).
- The app server reported 41% of the five-hour quota remaining at the milestone checkpoint. `HANDOFF_ONLY` was not triggered. The guard and handoff are local on canonical `main`. The last confirmed remote HEAD is `62d2d7f`.

## 2026-12-03 · Repository handoff

- The [root README](../../README.md) is now the entry point for architecture, setup, tests and feature status. The [repository audit](REPOSITORY_CLEANUP_REPORT.md) records retained evidence and removed QA manifests. The handoff publishes the checked milestones with the gameplay acceptance scope below.

## 2026-12-03 · Seven-day window and production smoke

- Latest tested server revision `4b22d25913549bf16a35b1e9faad837588cfa847`. PostgreSQL/TCP/Lua regression suite passed 173/173 using `monster2_test_db`. The Seven-day change rejects expired transactions at the cutoff enforced by the installed APK.
- Waydroid QA on the test profile verified the Day 1 free claim, the 800-diamond offer, wallet and rewards, and cold relogin. The temporary QA account binding was restored. Official `local` profile now runs from the canonical checkout on `monster2_db` as `monster2`. Production cold login and Seven-day expired state were verified; positive production claim/purchase is pending an eligible controlled character.
- No migration. The prestart production archive restored in isolation. Runtime identity and evidence are in [launcher parity](LAUNCHER_PARITY_REPORT.md) and [Seven-Day acceptance](SEVEN_DAY_COMPLETE_ACCEPTANCE.md).
- Team Battle, Laboratory and full Arena combat are still open. Preserve the existing artifact deletions and `AGENTS.md` edits. The requested cleanup, README and GitHub release remain gated on production gameplay acceptance. `origin/main` was verified at `ea727b2bc8477f793db11c2633e8f39c22641cb5`.

## 2026-11-29 · Follow-up execution (P0/P1/P3/P6 partial)

- P0: re-verified runtime (HTTP 101434 8080, TCP 101435 5568, monster2_db/monster2), minh 6:2, APK dafb7f8c...v7 installed. Backup `/tmp/opencode/monster2_backups/monster2_db_20261129_005957_pre_p0.dump`.
- P1 Super Evolution: inspected client PetEducationMgr getPetCanEvolution/checkIsFullYoke and server 729/728 handler; logic matches required constraints. Katty 51 already 20003 in prod. UI-click Waydroid proof still pending.
- P6 Seven-day: server `claim_seven_day_gift` no longer expires after 7 days (local private schedule); decoded_lua SevenDaysActivity clamps dayCount 1..7. Needs APK rebuild + Waydroid verification.
- P3 Skill localization: added missing EN lang keys for 384 skill-book item names/descs and skname/skdesc in lang_en.db copies. Needs rebuild + QA.
- P9/P10 grants: added idempotent `server/admin/grant_minhtest_content.py` (dry-run ok); not applied to prod.
- Still open: equipment lifecycle, portraits, teleport/search, arena end-to-end, trap/maps/capture, full grants, rebuild, full regression.

# Execution checkpoint

## 2026-11-29 · Super Evolution prep and NPC Arena local fight wiring

- **P1 Super Evolution**: Katty `pet 51` (`char 2 minh`, template 208, level 70, star 5) was blocked by real eligibility state: 2 empty yoke slots and 7 helpers at star 0/stage 0. Client `checkIsFullYoke` and server `commit_evolution` both require 5-star, unequipped, unformed configured helpers. Guarded QA prep (backup `/tmp/opencode/monster2_backups/monster2_db_20261128_pre_super_evo_prep.dump`) created missing helpers uid 823(tpl67),824(tpl106), set 9 helpers to star 5/stage>=25/bound, ensured materials, then executed real `commit_evolution(..., super_evolution=True)`: `51 208->20003 star 0 evolution 1`, helpers consumed `[113,139,220,260,283,499,689,823,824]`, 2 skill offers. DB-verified; Waydroid cold relogin screenshot captured but GL UI not automatable via uiautomator.
- **P7 Arena**: `server/handlers/arena.py` now allows 517 fight start in `LOCAL_NPC_ARENA` normal mode, stores pending battle, handles 699 fight end (local arenascore gain 20/5/0), and wires 266/431/16. `game_socket.py` adds `session.arena_battle`. `test_arena_practice_roster_and_snapshot_do_not_award_a_win` passes.
- Remaining: Waydroid UI proof for super evolution, full arena end-to-end on Waydroid, P2-P6/P8-P10 items.

## 2026-11-28 · Connection recovery and live cold Waydroid login

The official launcher was restarted through `./server/run_all.sh` after the
Android client reported the start screen network-unstable message. The live
listeners were stale `run_all.sh test` processes on HTTP 192.168.240.1:18080 and
TCP 192.168.240.1:15568 serving the isolated `monster2_test_db`; the official
local instance on 8080/5568 had exited. The stale processes were stopped and the
official launcher was started again.

`./server/run_all.sh doctor` passed (source commit `3793da72…`, PostgreSQL pool
to `monster2_db` as `monster2`, HTTP 192.168.240.1:8080, TCP 192.168.240.1:5568,
advertised TCP `5568`, APK SHA256 `dafb7f8c…f2e3`, local payment). After a clean
Waydroid session restart and cold relaunch of the client, the full login ACK
chain completed successfully (platform login 2126, device bind 2179, client info
132, device login 2183, pet query 3139) and subsequent gameplay traffic (quest
commit, pet formation, market, chat) returned ACK code 0.

The connection failure root cause, repair steps and remaining scope are recorded
in [CONNECTION_FAILURE_ROOT_CAUSE.md](CONNECTION_FAILURE_ROOT_CAUSE.md). The
full gameplay fix batch from the same session (fail-closed unhandled request
ACK, adventure reward fallback, pet evolution fail-closed handling) passed the
regression suite.

## 2026-11-28 · Pet Evolve and FEED/MAX at Level 70

The official launcher is running gameplay revision `a825b95872eb99a893282a734321e8f862126a97` on `monster2_db` as `monster2`. HTTP PID 8511 and TCP PID 8512 started on the Waydroid bridge. The installed APK is unchanged.

[Pet Evolution and feeding](PET_EVOLUTION_LEVEL70.md) records the Pet 516 rejection above 99, the working Waydroid QA Level 61 → 70 and the X·Katty Super Evolution, the ordinary evolution PostgreSQL tests, and the matching configuration requirements. The full suite passed 163 tests. Before further testing, verify the target account and database again. On 2026-11-28 production PostgreSQL showed `6:2:minh` and Katty UID 51 already at Level 70. The actual Katty still needs its remaining Relations at five stars before Super Evolution becomes eligible.


## 2026-11-27 · Minh Level 70 and Pet Market

The official launcher serves `7276a6cd3f111162e1f085df41a4682ea9510196` from the project source, with HTTP PID 96321 and TCP PID 96322 on the Waydroid bridge. Both use `monster2_db` as `monster2`. The current unchanged version-7 APK SHA256 is `dafb7f8c1dd5a877d6c6d07e440f5c504cb5bb125aa2389f0bd6a9cb24f4f2e3`.

The verified character `6:2:minh` moved from Level 50 with 193,430 EXP to Level 70 with 873,260 EXP. The PostgreSQL backup was restored in an isolated cluster before the transaction. The guarded per-character snapshot and before/after fingerprints are in `artifacts/minh-level70-market-20261127/`. VIP 20, current stamina, balances, Pet rows, inventory, quests, Adventure and saved appearance matched before and after the update. Waydroid cold relogin displayed Level 70 and opened both Market skill tabs. The usual login callback claimed the already-completed quest 2006 and granted one Milchick Cookie.

The [Market listing and rules](MARKET_CATALOG_COMPLETE.md#pet-progression-and-skill-books-for-level-70) cover 610 offers, including 54 materials and 384 actual books. Waydroid on QA bought selectable box 248 from the live Market screen, chose its third option, and consumed Pet 10001 with five stones to add one star to orange SS Whittiger. The server additionally checks formation, action restrictions and same-grade configured eligibility. PostgreSQL regression passed all 160 tests.


## 2026-11-27 · Market, daily rewards, Pet Train and Relation

Serving commit `31363ce4fdd686735024ff437131554c1d660571` started through the repository's `server/run_all.sh`. HTTP PID 86388 and TCP PID 86389 identify `monster2_db` as `monster2`, on Waydroid bridge 192.168.240.1:8080 and :5568. The installed `com.petalliance2.sea` 1.0.0 (version code 7), SHA256 `dafb7f8c1dd5a877d6c6d07e440f5c504cb5bb125aa2389f0bd6a9cb24f4f2e3`, passed signature verification. No replacement APK was installed.

| System | Coverage and runtime evidence |
| --- | --- |
| [Market Shop](MARKET_CATALOG_COMPLETE.md) | 607 local products plus the existing 90 Commerce/Mall definitions. Android bought a Skill Book, style voucher, medium EXP potions and Super Evolution Stones in the QA account. |
| [Daily Mission](MISSION_REWARD_ENGINE.md) | 9/18 visible missions wired to real actions. Android mission 1011 granted 400 character EXP and 15 activity points. |
| [Story quest rewards](MISSION_REWARD_ENGINE.md) | Resolves 349 previously rejected DropInfo-only links while retaining historical payouts for overlapping IDs. The official APK automatically claimed completed quest 2005, awarded two small EXP potions and opened child 20002. PostgreSQL tests checked overflow and replay. |
| [Achievement](ACHIEVEMENT_REWARD_ENGINE.md) | 55/150 regular tiers have progress sources, plus 25 parsed collection entries with ownership-based eligibility. Android claimed achievement 1000 for five diamonds and five points. |
| [Stamina](STAMINA_PURCHASE.md) | Android bought 120 stamina with 50 diamonds and the state survived cold relogin. |
| [Recharge](RECHARGE_BANNER_CLAIMS.md) | Android simulated a repeatable N3 purchase, then claimed the Daily Recharge gift from town mail. Both the wallet and claim survived cold relogin. |
| [Arena and Shop](ARENA_NPC_AND_SHOP.md) | Android saw the NPC roster and purchased two Wulbertroy fragments for 2,000 seeded QA score. The ranked challenge is blocked until server replay records can be generated. |
| [Train](PET_TRAIN_SYSTEM.md) and [Relation](PET_RELATION_SYSTEM.md) | Android trained Panda's HP, then linked Chubby for +195 HP. Saved training, link, final HP 5,845 and power 4,783 were visible after cold relogin. |
| [Adventure](ADVENTURE_BATCH_COVERAGE.md) | 290 structures audited, 275 have authored geometry, 270 have geometry and resolvable clear rewards, 267 have no identified structural dependency error in the audit. A 1–3 sequence passed TCP/PostgreSQL tests. Official Waydroid advanced quest 20002 from the saved Tunnel clear and opened its next two objectives. |
| Regression | 158 automated tests including PostgreSQL and TCP, zero skips. Thirteen relevant Lua source files compiled in LuaJIT, launcher syntax and diff checks passed. |

The deployment adds `pets.development_json` with a non-null empty JSON default. The production backup was checksummed and restored to an isolated PostgreSQL cluster before deployment. The restore log identifies `6:2:minh` at Level 50. The backup, logs, protocol records, authoritative data snapshots and screenshots stay under `artifacts/arena-missions-20261127/`. Spending, training and Relation acceptance used Android user 12 and test character `848:834:QArichadventure` in `monster2_test_db`. Official Waydroid login showed `6:2:minh` at Level 50 and VIP 20 and displayed the existing outfit, Town and Arena lobby. The normal client claimed the already-earned quests 2005 and 20002, added two small EXP potions and opened quests 2006 and 30004. The map flag advanced from 9 to 11 with the existing Tunnel crown mask still 15. Wallet, Pet rows, previous inventory and quest records, Adventure clears and purchases matched their pre-deploy fingerprints after accounting for the new award and child quest.

The next steps are ordered in the [implementation backlog](IMPLEMENTATION_BACKLOG.md). [Launcher parity](LAUNCHER_PARITY_REPORT.md) records the connection and catalog evidence.


## 2026-11-27 · Chest, Market and Adventure economy

The official launcher started clean source revision `4d088379d84067b4a06deb420273059e0a708ef7` from `/home/quagmihn/Project/monster2_rebuild`. HTTP PID 3602 and TCP PID 3603 both authenticated to `monster2_db` as `monster2`. The installed APK is `com.petalliance2.sea` version code 7, SHA256 `dafb7f8c1dd5a877d6c6d07e440f5c504cb5bb125aa2389f0bd6a9cb24f4f2e3`. The owner identity is `6:2:minh`, Level 50 and VIP 20. The installed APK and previous APK share the same signing certificate and either can be installed with data preservation.

| Area | Verified evidence |
| --- | --- |
| Chest rewards | 236/251 Bag chest plans resolve correctly. Actual Taurus and Cancer chest results on Waydroid match the configured templates and database UIDs. The final build writes a replay-safe receipt. |
| Market | 90/90 offers passed protocol and real PostgreSQL purchase tests. Waydroid bought Dye twice with zero stored silver and retained the items after cold login. |
| Sweep | Waydroid x1 and x10 on three-crown Puzzle recorded 11 runs, +792 EXP and −110 stamina, with crowns and rewards persisted. The loader validates 270 stages. |
| Movement | Town walk and subsequent position reports returned 45 → 35/code 0. Unsupported chat remains explicit. |
| Adventure interactions | Tree skill and run-scoped flute validated by PostgreSQL and protocol; Android obstacle acceptance remains pending. Capture is transaction-tested, with no authored Adventure cell linked to a positive-attempt encounter in the audited target data. |
| Skills and assets | 3235/3730 skill descriptions exist in English, including 360/420 top-grade. The client uses configured tags as a fallback. No alternate resource records were promoted. |
| Regression | 150 tests passed with PostgreSQL integration and zero skips. Changed Lua passed syntax validation. Signed installed APK hash matches the manifest. |

Evidence, the SHA-verified production dump and isolated restore logs are in `artifacts/adventure-economy-20261126/`. Restore contained `minh` at Level 50, 150 Pets and 184 inventory rows overall. This release includes no schema migration and uses existing transaction tables and character JSON fields. The QA character was `848:834:QArichadventure`. Destructive and purchasing scenarios during development used `monster2_test_db`.

Resume with [the independent work queue](IMPLEMENTATION_BACKLOG.md), [launcher evidence](LAUNCHER_PARITY_REPORT.md), and [the content delta](NEW_CONTENT_COVERAGE.md).

## 2026-11-26 · Level 50 and private freedom

The official source is `/home/quagmihn/Project/monster2_rebuild`. The play database resolves to `monster2_db` as `monster2`; destructive QA ran against `monster2_test_db` as `quagmihn`. The deployed gameplay revision is `822403b93b73b337e49dff208a56222dfe426287`, which adds the profile appearance correction to `4768edb6afe0e1e6ae9ed7ac155a1496a649c3d6`. The current serving processes are HTTP 13990 and TCP 13991. The installed version-7 APK SHA256 is `e0c0fb48914610f158de5368cd45218534bdac77b9495bfe16032f74628cf10c`.

| Area | Checkpoint |
| --- | --- |
| Main character | The explicit named account 6 / char 2 `minh` moved from Level 6 / 630 EXP to Level 50 / 183,360 EXP. Existing VIP 20 and its points stayed intact. Existing Pet, inventory, quest, Adventure and transaction fingerprints matched after the update and after a first cold login. |
| Freedom | Admin-assigned private-local flag. Shared menu, Wardrobe and Pet tab gates read the server's Boolean. Home, profile and wardrobe opened on the main account. Existing gameplay prerequisites remain enforced. |
| Storage | Waydroid login and Pet list opened at 500 owned Pets and the Bag opened with 516 item IDs. QA acquired more Pets and cold-logged in. The lower bounded page size resolves the stress case that crashed the app with 100-row pages. |
| Rewards | 189 Pet templates, 384 linked books and 172 wearable vouchers in the expanded local draw. Real Supreme x10 displayed Thanamon. Bag chests validate weighted outcomes and selectable boxes use exact configured row selection. |
| Seven-Day | Day 1 gift and 800-diamond offer verified in Waydroid. 31 of 111 rows are implemented. All seven free gifts and offers and three objective families are tested on PostgreSQL. |
| Checkout | Real N7 purchase granted 4,800 diamonds, followed by two N13 purchases granting 3,300 each on QA. The official runtime retains first-versus-repeat gates, M-PASS and simulation-only orders. |
| Regression | 141 tests passed with PostgreSQL integration, no skips. Server start and live source identity were recorded with the official launcher. |

Evidence, the verified production dump and character rollback snapshot stay under `artifacts/freedom-level50-20261126/`. The dump was restored and checked before the character change. [Launcher parity](LAUNCHER_PARITY_REPORT.md) records the hash and [Level 50 acceptance](LEVEL50_VIP20_ACCEPTANCE.md) records the controlled transaction.

Continue from [the implementation backlog](IMPLEMENTATION_BACKLOG.md). Remaining independent paths include exact Bag effects, original equipment and furnishing, the unresolved Skill/Pet definitions, verified Rage combat, remaining Seven-Day objectives, and the untested recharge/adventure mode variants. Keep the local player separate from QA fixtures.

## 2026-11-26 · Pet stars, VIP and private economy

The requested `monster2_rebuild_opencode` path was absent. Active HTTP and
TCP both used `/home/quagmihn/Project/monster2_rebuild/server` from baseline
`1022e96170e5adccc3836f9b53ecb68113773d6a`. The installed baseline APK was
`cf5c1c63ad0725cf6b6658f51c77ed733a9eb7cac0bd8b043522b2b3e5d6b5d7`,
which retained four Adventure Lua differences from the older documented APK.
The update overlays four Pet/store Lua modules onto that installed baseline.

| Evidence | Result |
| --- | --- |
| Test suite | 133 passed with `monster2_test_db`, zero skips |
| Waydroid Pet | STATUS opened by default. Panda UID 1347 kept its template and formation while upgrading 0 → 5 stars. Each operation received 1650/code 0. Stage +25 was a QA prerequisite. HP 3,746 → 5,619 and power 3,168 → 4,750 persisted after restart. |
| Waydroid VIP | QA account 848 / char 834 displayed VIP 20. A claim granted Katty and three item stacks. The privilege screen still showed COMPLETED on cold login. |
| Waydroid VIP Shop | SKU 310 accepted purchases of 10 and 1 above its configured limit of 10. Wallet debits were 5,000 and 500 and PostgreSQL saved both transactions. |
| Waydroid recharge | N2 +160, N3 +80, M10001 +400 and M10002 +800. Each M-PASS added an entitlement and its eligible initial daily claim (+160 and +320). Both cards and the final balance 462,556 persisted after cold login. |
| Arena | Nine shop slots are loaded from type 1. Stock, pricing, refresh and committed purchase passed protocol and PostgreSQL tests. In the Android combat lobby, 277 had no response on the previous build. The release sends a rejection until a real Arena lobby is available. |

Gameplay source `3fb95618589b9a6bb7ab0fe2879def01a09c53b9` was deployed
with the default `server/run_all.sh` profile. Both listeners authenticated
to `monster2_db` as `monster2`. Schema deployment adds the VIP and Arena
purchase ledger tables. Owner account 6 / char 2 remained at VIP 15 with
its predeployment character fingerprint. The VIP 20 admin plan was dry-run
against that exact pair. A test-only fixture owns all recorded gameplay
purchases.

The signed APK SHA256 is
`d5b54e278c2ba8d6a86f9f2ea2924eede10e3e049cfc794c0e7fb363a9970dbd`.
The certificate SHA256 remains
`f6a9b74ac979b6f3c221eb0b21789619b1238c89ca813b9033a60425cf489a3a`.
The dump `artifacts/pet-economy-20261126/monster2_db-predeploy.dump` has
SHA256 `93367692c8ed72d7d758c70ca800367ff3bff83a108c0a56d41aae156a20ab2f`.
An isolated socket-only restore under a non-superuser validated 182 public
constraints and restored 5 characters, 53 Pets and 61 inventory rows.

[Launcher and rollback](LAUNCHER_PARITY_REPORT.md) · [Pet and skill scope](PET_CONTENT_COVERAGE.md) ·
[Photos and state evidence](../../artifacts/pet-economy-20261126/) ·
[Next acceptance](IMPLEMENTATION_BACKLOG.md)

## 2026-11-25 · Wise Arena, item rewards, Skill Gacha and launcher parity

The official launcher runs from this repository and its default private
profile uses `monster2_db` as role `monster2`. The service and ordinary
`./server/run_all.sh` invocation on gameplay commit `5f9a078` produced
identical startup identities and HTTP version payloads. Both listeners
independently checked the database pool, and both runs used
192.168.240.1:8080 and :5568 with simulated local checkout.
[Launcher parity evidence](LAUNCHER_PARITY_REPORT.md)

| Verification | What happened |
| --- | --- |
| Waydroid, Trainer | QA character 4 entered Wise Arena floor two. The authored Trainer stepped one tile toward the player, issued scene 96 battle, and the party won with the configured 21 Pet EXP. |
| Waydroid, wild battle | The reported request 136 uses type 2 with scene 111. The old server accepted just Trainer type 3 for Adventure. The new server resolved scene 111 through DisposableInfo 7 and let the client battle Bashful, gain 16 Pet EXP and exit with the configured 64 character EXP and two balls. One-time event 7 persisted. The QA map retained its clear and crown after cold login. |
| PostgreSQL and TCP, capture | Configured world-map wild encounters accept eligible balls. Tests exercise a miss, a catch, replay without another grant, and the same owned Pet UID. The Wise Arena Bashful encounter has zero capture attempts. An eligible UI capture remains open. |
| Waydroid, event rewards | QA character 4 claimed the first recharge mail and Seven-Day day 1. The first claim added 640 diamonds, Katty UID 37, ten original Thunderwrath books and a Silver Bag(M). The second claim set `seven1=1` and granted five Whittiger fragments, a potion and a cookie. |
| Waydroid, Silver Bag | Bag showed success, consumed item 188 and saved 500 silver in `currencies_json.goldCoin`. The old failing item 187 was the small Silver Bag. PostgreSQL tests cover it and configured chest 199. |
| Waydroid, Skill | QA character 4 paid 98 and 898 diamonds for x1 and x10. The x10 displayed real Jumpkick and passive books. Zupedo UID 6 learned Jumpkick 1711, then upgraded to 1712 after a restart for one book and 15 shards. A related reconnect loop was traced to untyped JSON parameters in request 632 and fixed. |
| Waydroid, Senior and Supreme | QA character 7 completed free, paid x1 and x10 on both machines through the ordinary launcher. All six ACKs 1561 succeeded. Senior awarded C/B/A Pets, balls, and materials and charged 105,000 gold. Supreme awarded S Pets, Master Balls, and two kinds of fashion vouchers and charged 2,876 diamonds. PostgreSQL recorded draws 58–63 and balances 95,010 gold and 1,124 diamonds. |
| PostgreSQL, fragments | Five fragments 38012 synthesize one template 26 Pet. Concurrent requests share one available stack and create one Pet. Android synthesis remains open. |

The APK SHA256 is
`b469bf2b35885edee69427600a31f41bb55c2b92bcae0bbb9f3c7236d00414b6`
and signing certificate SHA256 is
`f6a9b74ac979b6f3c221eb0b21789619b1238c89ca813b9033a60425cf489a3a`.
The installed package matched the signed file. The previous signed APK
is in the local rollback folder. Gacha catalog SHA256 is
`30e863eb46d64ff40f5d137cca98685a4993fd1e1495493249555afa74247900`.
The full suite passed 127 tests with `monster2_test_db`. No migration was
required. The predeployment dump SHA256 is
`a11959f8e349f8812cf60cad41d37b1d0cdbef750c9940f72c407f0f0f2bb375`.
The isolated socket-only restore exited 0, validated 182 constraints
and restored five characters, 35 Pets, 65 quests and 29 inventory rows.

Code milestones are `42b3e97`, `44a7e58`, `84b883c`, `895fa93`,
`21bde9b`, `5c879f3`, `049dde9` and `5f9a078`. The local evidence in
`artifacts/gameplay-runtime-20261124` contains the rollback APK,
database dump, PostgreSQL snapshots, launcher and TCP logs, and Waydroid
screenshots including `qa25-a-trainer-detection-one-step.png`,
`qa25-a-wild-accepted.png`, `qa25-a-wise-clear.png`,
`qa25-a-seven-day1-claimed.png`, `qa25-b-skill-x10.png` and
`qa25-final-a-jumpkick-lv2.png`. The Senior and Supreme x10 reward
screens are `qa25-final-b-senior-rewards.png` and
`qa25-final-b-supreme-x10.png`. [Remaining work](IMPLEMENTATION_BACKLOG.md)

## 2026-11-24 · Panda formation, Wise Arena and Town Market

The official launcher serves HTTP 8080 and TCP 5568 on the Waydroid bridge.
Both pools verified `monster2_db` as `monster2`. The catalog SHA256 is
`75ada34ad42be2bf79667c87a8e15f10ab3e5ee828b76653eea51f11e0bc5795`.
`LOCAL_PAYMENT_SANDBOX=1` and `PAYMENT_PROVIDER=local` are set for the
private test host.

| Area | Waydroid and PostgreSQL evidence |
| --- | --- |
| Sequential tutorial | Android user 11, account 74 and character 6 continued without a seeded quest or reward. Lost Forest and Secret Path retained three crowns each. The character completed the Slash introduction and the free Senior → Supreme sequence. Ledger rows granted item 33066 and Grade A Panda (template 45, UID 36), each at zero cost. |
| Formation | The guide had selected the first high-rarity Pet, Whittiger. The same-signer APK update now selects template 45. ACK 1756 saved Panda in fighting slot 1 beside Zupedo and moved Whittiger to reserve. Quest 10011 committed. The game restored team power 955 on cold login, fielded Panda in the Selena fight, and persisted its 24 EXP. |
| Story and map | The official server now recognizes authored finish markers in `story.txt` only after the prerequisite commits. Android received success for story 30000 after 10032. In Wise Arena, Panda cut three obstacles, the party crossed to the authored second floor, beat the configured trainer, and cleared with two crowns (mask 14), 64 character EXP and item 2 ×2. Panda's cumulative EXP was 45 after the second trainer. The gold/chest crown remains unverified. |
| Ordinary draws | Independent QA user 10 / character 4 completed ordinary Senior free, Skill x1 and Skill x10. Requests 1392 returned success via 1561, animations displayed and the menus remained responsive. Ledger rows 49–51 granted item 212 ×1 and eleven Skill rewards, with 98 and 898 diamond deductions. The resulting diamond balance was 1,938. |
| Town Market | The auction screen was waiting on missing ACKs 493 and 520. It now receives empty player-listing results and can open the configured Mall. Through the normal Android UI, QA character 4 bought SKU 188 (Normal Essence, item 35) for 20 diamonds. The client displayed Purchase success and 1,918 diamonds. PostgreSQL recorded 1,938 → 1,918 diamonds and 0 → 1 of item 35. The wire sent inventory 112, wallet 473 and success 563. |

After a cold login on character 4, the Bag still showed Normal Essence
and the ordinary draw items, with the committed 1,918-diamond balance.
The corresponding screen is `market-qa-bag-cold.png`.

The APK at `dist/monster2_local-guide-runtime.apk` has SHA256
`3958e0faabf3b7ada03aa913e1db94835d7c0756a898ff07c8660e92ebec12ac`.
Its signing certificate has SHA256
`f6a9b74ac979b6f3c221eb0b21789619b1238c89ca813b9033a60425cf489a3a`.
The archive change was limited to encrypted `GameGuideMgr1.lua` among
12,655 non-signature entries. Waydroid retained app data. The source
commits are `f53b47a` (formation), `a72b67e` (story), and `a997cb5`
(Town Market query responses).

The pre-deployment backup `artifacts/content-continuation-20261124/monster2_db-predeploy.dump`
has SHA256 `61a0398deee3fb9fce66f64d1e42e7cdd6e8d14d687c586245bce25c4b557561`.
The dump has 131 TOC entries. An isolated socket-only cluster restored it
in one transaction, validated 182 public constraints, and matched the COPY
data across all 18 tables. These changes required no schema migration.
The post-QA backup has SHA256
`062d37add773e8cd84c7fde604ee3fe520802c0f815b4db17cdb196392585f71`
and a readable 131-entry TOC.

The local evidence directory contains the before/after TSV snapshots,
`sequence-panda.png`, `sequence-panda-correct-selection.png`,
`sequence-wise-arena-clear-final.png`, ordinary draw screenshots, and
the machine-readable content registry. Earlier signed APKs referenced in
this document are stored under `artifacts/dist-cleanup-20261124/archive/`.
The previous guide APK with a reused filename is
`monster2_local-guide-runtime-20261122.apk` in that archive.

The post-cleanup suite passed all **119 tests** on `monster2_test_db`.
`dist` is 719 MiB and contains the active APK, build-base APK, local
signing keystore, and fresh-install OBB. The cleanup moved 16 historical
APKs and the overlay directory to the local archive and removed 41
generated files totaling 9,150,425,194 bytes. The manifest and per-file
actions are in `artifacts/dist-cleanup-20261124/result.json`. The installed
APK signature, ZIP alignment, package ID, and SHA256 were verified again.

## 2026-11-22 · Sequential tutorial, inventory and Adventure recovery

The official launcher serves the project source on HTTP 8080 and TCP 5568.
Each pool independently verified `monster2_db` as `monster2`. Local checkout
remained enabled with `LOCAL_PAYMENT_SANDBOX=1` and `PAYMENT_PROVIDER=local`.
The Gacha catalog SHA256 is
`75ada34ad42be2bf79667c87a8e15f10ab3e5ee828b76653eea51f11e0bc5795`.
The installed `com.petalliance2.sea` matched
`dist/monster2_local-guide-runtime.apk`, SHA256
`60a285d19f6a819cbed7e6a415e28337c181c96ee8190e2338b7d3c241e28a27`,
with certificate SHA256
`f6a9b74ac979b6f3c221eb0b21789619b1238c89ca813b9033a60425cf489a3a`.
Only the encrypted `GameGuideMgr1.lua` changed among 12,655 non-signature
entries. The in-place same-signer upgrade preserved app data.

| Area | Evidence |
| --- | --- |
| Sequential character | User 11, account 74 and character 6 were created through Waydroid in the November 19 run. This pass resumed the same unseeded character. PostgreSQL recorded Lost Forest mask 15, level 2 and cumulative EXP 60. The map displayed 1/10, one cleared map with three crowns. The player claimed quest 2 through the Quest panel after cold login. |
| Adventure quest refresh | PostgreSQL had quest 2 at `[1]` while the open client still showed `0/1`. The clear now returns the committed quest rows through 404 after 2995, with existing 473 and 1749. Framed TCP tests verify the exact objective vector and that a retry grants no second reward. |
| Feed and Enhance | Lost Forest awarded one Exp Potion(S). The player used it through Bag → Pet → Feed and raised Zupedo UID 15 from accumulated EXP 16 to 109, level 2, and displayed power 383 → 412. Cold login restored the new result. The guide now identifies that starter instead of looking for UID 1. The player then used the Enhance button, consuming three cookies and 100 gold. PostgreSQL recorded Stage 1 and the live Pet panel displayed power 439. The transaction now publishes the updated wallet and Bag before ACK 1032. |
| Prior scripted draw | Independent tutorial checkpoint, user 12, completed both guided free draws, displayed Grade A Panda (template 45, owned UID 18), and finished formation. Its snapshot matched after a cold login. The separate paid x1 and x10 trials used ordinary configured rewards. |
| Appearance and store | Prior controlled Waydroid profile redeemed item 31049, equipped appearance 1049, changed scene and cold-logged into Town wearing the saved Silver Helmet. Market links for all 90 enabled offers resolve. The latest VIP cap and transaction changes have PostgreSQL/TCP evidence. |
| Map identity | Lost Forest and Secret Path use different authored `SceneInfo.number` cells with the same environment and dimensions. Prior Android screenshots show both corrected floors and portal clears. The current pass reconfirmed all Lost Forest objectives on the sequential account. The regressed reverse join was also repaired in the machine-readable export. |

The grade and item names come from the target APK. Two local guided supply
rules fill specific missing progression grants. `AdventureInfo[1]` lists
item 154 in the preview and Lua dialogue 19 says the enhancement material
was already acquired. The shipped clear gives only the potion. After
Lost Forest and a leveled starter, quest 10005 supplies the shortfall up to
the configured Stage 1 cost (three Milchick Cookies). A saved character in
10006 can receive the same one-time grant on its next Bag load. The route
capture guide highlights `BattleCCSB.ballOrder[1]` (ball item 2) and its
three authored encounters each specify three capture attempts. The
one-time supply uses those IDs and counts and retains the configured catch
rate. These are local supply rules, with original grant timing unverified.

The latest suite ran **118 tests** using `monster2_test_db`. No schema
migration was required for the current fixes. The pre-deployment dump
`artifacts/content-continuation-20261122/monster2_db-predeploy.dump` has
SHA256 `e2093a54e344ab8f7853491d1d6e67eef9f9050ae290012f6b9c3d81e97912b7`.
It restored in one transaction to a separate socket-only cluster under a
non-superuser role. All 182 public constraints validated and all 18 tables
matched the dump's COPY data. The local evidence directory contains the
screenshots, state snapshots and compiled registries. The owner profile
was excluded from fixture writes.

Source commits `b7d2c83` (Adventure quest refresh and export), `f55e8ca`
(starter UID), `768ae54` (training material), `33c4997` (Enhance
notifications), and `e921f3d` (capture supply).
[Content catalog and exports](CONTENT_REFERENCE_MATRIX.md)

## 2026-11-20 · Battle Pet EXP, authored Adventure IDs and Senior rarity

- Battle create ACK 210 already supplied a configured EXP amount from
  MonsterGroupManInfo or MonstrosityInfo. Lua rendered it for the fighting
  cards. The previous handler for 263 marked the battle and quests without
  updating Pet EXP. The new transaction uses the issued snapshot of
  fighting UIDs and validates the UID/HP result vector. Support and reserve
  slots do not receive this reward. The roster and reward come from the
  database and server configuration. Pet levels and caps share the EXP
  table semantics used for feeding. Updates 3141 follow the transaction
  commit and precede ACK 186. Replay against a closed encounter grants
  nothing. The legacy client protocol carries no global battle nonce.
- **Waydroid Pet EXP PASS** on QA account 75 / char 7, session
  `3b4aebcf4067`. The trainer used group 1 and advertised +16.
  PostgreSQL changed Panda UID 18 and Zupedo UID 17 from Lv1 EXP 0 to
  Lv1 EXP 16. Both 3141 packets arrived before 186, and Panda's Status
  tab showed 16/50 before login was restarted. After an official server
  restart and Android cold login (session `f5c13f74ec88`), the same tab
  still showed 16/50. The PostgreSQL integration test independently
  confirms a 44 → 60 crossing to Lv2, reserve/support exclusion,
  a formation edit after battle issue, and concurrent duplicate rejection.
- The additive `tutorial_battle_sessions.fighter_uids` column stores the
  issuance roster. Existing entries keep their historical values. In-flight
  entries issued before the migration can finish without retroactive EXP
  when they lack an issuance snapshot. For rollback, use the previous
  server commit and retain the nullable column and existing player EXP.
- The Adventure join formerly used a field type from AdventureInfo.
  The wire cell layout now uses SceneInfo.number, which is the authored
  Adventure ID. Coverage is 275 of 290 exact grids (previous join 22).
  Fifteen placeholder maps return 3080/code 1 before persisting a run.
  The PostgreSQL framed integration passes Adventure 1 → 2 → 3 with
  synthetic clear masks, distinct wire rewards and independent stars.
  [Map analysis](MAP_GENERATION_ANALYSIS.md)
- The production Senior cap is tier 4 in every ordinary draw mode.
  Its remaining entries are two items at relative weights 1,500 and
  4,300. The three enabled ordinary pools have eight total rows.
  Supreme validates configured Pet references through tier 6, while
  the target pool still only supplies items. The scripted Panda guarantee
  stays separate. [Rarity and gaps](GACHA_RARITY_MATRIX.md)
- Independent Pet audit found 191 valid Fight, 3 Material and 58 Fight
  entries missing basic attack configuration. The 58 resolve only to 0
  in all three available snapshots. The reference audit still reports
  426 missing item IDs, 33 Pet IDs, 291 reward IDs and one quest parent.
  The alternate market offers SKU 203 for item 9986 at one diamond,
  with incompatible pricing for adjacent products. Target SKU 203
  stays disabled. [Pet audit](PET_TEMPLATE_MATRIX.md) · [Shop audit](SHOP_CONTENT_COVERAGE.md)
- **117 tests PASS** on `monster2_test_db`. Code commits are `1a73b04`
  (EXP), `35864b0` (Senior), `605084d` (Adventure) and `9dfcb4e`
  (Pet audit). The official launcher runs `9dfcb4e86dd17d8fa49639bf8879ad5458ea8818`
  using HTTP PID 54044 and TCP PID 54045, both verified as
  `monster2_db` / `monster2`. Local-only payment remains active.
- Pre-migration dump SHA256
  `dc474d5700dea52e496a902f92f81267527a8bfe08a8f542a8604fc711e7d1c5`.
  The isolated single-transaction restore as a non-superuser role
  recovered five characters and 33 Pets. The official game data and the
  owned account were excluded from fixture writes. Installed APK remains
  SHA256 `5e4360f91bc2d88a9aa3a978c4da357f115b4f6f8ceba85e9a9ed98d541b83a6`.
  Evidence and backup are under `artifacts/battle-exp-20261120/`.

## 2026-11-20 · Saved formation, trainer progress and content validation

- The owner trace showed 1755 saved Panda UID 27 in place of Catepii UID 3,
  then group 2003 launched successfully. The Lua success callback updated the
  editor's UID lists. BattleScene still read the previous active-object list.
  The repaired callback applies the saved main, support and reserve state
  together. New Adventure entries replace the previous expedition slots.
  [Formation trace](FORMATION_BATTLE_TRACE.md)
- An independent Waydroid replay on QA account 75 / character 7 used
  UID 17 / template 7 and UID 18 / template 45. The first run revealed a
  missing battle-end callback specific to this guide. The final APK
  replayed group 2003, switched to Panda, and won using real combat input.
  In session `6eedfc1f8c74`, requests 136, 263 and 400 received ACKs
  210, 186 and 726 with code 0 and quest notification 404. PostgreSQL
  recorded battle 24 as won and quest 10032 as completed at progress
  `[1]`. Selina's post-battle dialogue appeared. The client summary showed
  +24 Pet EXP, while both persisted Pet EXP values stayed at 0. Battle
  EXP persistence is a separate outstanding case from the battle result.
- In the same Waydroid session, the editor saved Panda in slot 0 and Zupedo
  in slot 1. After ACK 1756, Panda became the follower and the Secret Path
  preview put it first. The normal trainer encounter used the saved UID
  order 18/17 and finished via 263/186. The portal cleared Adventure 2
  via 3082/2995 with mask 12. PostgreSQL stored 62 character EXP and
  item 2 ×1. See `qa-after-editor-save.tsv`, `qa-secret-path-cleared.tsv`
  and the Secret Path screenshots. No costume or checkout mutation was
  needed for this test.
- Cold Waydroid login in session `be3b0ee3fad9` returned the saved
  formation `[18,17]` through 1774 and Adventure 2 / mask 12 through 1749.
  The preview showed Panda first and the earned star. PostgreSQL output
  in `qa-after-cold-relogin.tsv` matched the snapshot from immediately
  after the clear. A second Secret Path trainer battle after relogin
  used order `[18,17]` and finished with another 186/code 0.
- The creation, Gacha, capture and reward paths share the Pet skill
  initializer. Its reference validation identifies 194 of 252 templates
  with usable starting skills. The other 58 lack a configured basic
  attack. The rarity audit found that the current Senior pool's sole Pet
  is tier 5 (orange), above the requested Gold tier 4 cap. Supreme's
  ordinary pool has no Pet. The active catalog is still the target-normal
  catalog with its previous weights and SHA256
  `75ada34ad42be2bf79667c87a8e15f10ab3e5ee828b76653eea51f11e0bc5795`.
  [Content registry](COMPLETE_CONTENT_REGISTRY.md)
- Map pickup and clear transactions now check their Adventure ID against
  the locked active run. An integration test enters Adventure 1, switches
  to Adventure 2 from another connection, then verifies the stale
  requests cannot award a cell pickup or close Adventure 2.
  [Map generation and identity](MAP_GENERATION_ANALYSIS.md)
- **114 tests PASS** with the separate `monster2_test_db`. Source commits
  are `64c215b` (formation), `7bc70f7` (acquisition validation), `003a8b7`
  (map identity guards) and `5435176` (guided result). The official service
  launched with `5435176b06689c0aeceb5d906c6f6e79a5a5cbdb`, HTTP PID
  38215 and TCP PID 38216. Both connections verified `monster2_db` as
  role `monster2`. Existing local-only checkout settings remain active.
- The backup `artifacts/formation-content-20261120/monster2_db-predeploy.dump`
  has SHA256 `cea50a295928074facdba7e8baae332fccbbe5c9a2df665c7fe2a1da58df2406`.
  A private socket-only PostgreSQL restore ran in one transaction using
  a non-superuser and returned five characters and 33 Pets. The changes
  require no schema migration. The owner character was read-only during QA.
- Installed APK `dist/monster2_local-formation-runtime.apk` verified
  SHA256 `5e4360f91bc2d88a9aa3a978c4da357f115b4f6f8ceba85e9a9ed98d541b83a6`.
  The in-place install retained app data and the baseline signing
  certificate. Seven Lua entries changed. The earlier verified
  `dist/monster2_local-gacha-runtime.apk` is the APK rollback candidate.
  Local evidence includes `official.log`, `replay-android.log`,
  `qa-before-replay.tsv`, `qa-after-replay.tsv` and the battle screenshots.

## 2026-11-20 · Tutorial progression integrity and Market preflight

- Adventure trainer victories previously incremented every active objective
  marked event type 2. The client uses the same marker for quests 10010
  and 10011, so a battle could make the Gacha quest look complete before
  the award and could bypass the formation check. The Gacha commit now
  requires a matching committed draw receipt. A pending guide with stale
  progress still has its remaining free draw. The formation commit checks
  that the required Pet is in fighting slots 0–2.
- The target Lua opens Senior free x1, then Supreme free x1. Dialogue 29/30
  identifies Grade A Panda, and `GameGuideMgr3.firstSkillPromote` checks
  template 45. The packaged Supreme first pool references item 34066.
  The existing one-time Pet award is a local compatibility rule for the
  scripted guide, with the draw cost, Pet and quest progress committed
  together. For normal draws, the backend uses the active catalog.
  [Gacha evidence](GACHA_CONTENT_MATRIX.md)
- The Market startup check validates that each of the 90 enabled offers
  has a known item and a positive price. The purchase handler uses the same
  validated offers. This milestone required zero schema migrations.
- Source commit `d26c4819b73abe8cffdfb316ce81e877d7eae3a6` is live from
  `server/run_all.sh production`. HTTP PID 10461 on 8080 and TCP PID 10462
  on 5568 verified `monster2_db` as role `monster2`.
  `LOCAL_PAYMENT_SANDBOX=1` and `PAYMENT_PROVIDER=local` retain their prior
  values. The active catalog is `server/config/target_draw.json`, SHA256
  `75ada34ad42be2bf79667c87a8e15f10ab3e5ee828b76653eea51f11e0bc5795`,
  with three machines and nine enabled normal awards. The existing
  `local_draw.json` is an older replacement catalog.
- The pre-deployment dump `artifacts/content-integrity-20261120/monster2_db-predeploy.dump`
  has SHA256 `8ba1c1675acbc2149a7ae5f147303aae4789fef11935239187bd7f282e2a5938`.
  It restored in one transaction in an isolated, socket-only cluster.
  The restore log records the non-superuser restore identity, five
  characters and 25 public tables. The owner account was excluded from QA
  actions. Rollback of this code uses the previous commit `95b2b48`.
- **POSTGRESQL + TCP PASS**. 111 tests passed with `monster2_test_db`,
  including a real Adventure battle, rejection of forged guide progress,
  one grant under concurrent requests, cold framed login, formation
  validation, and invalid Market catalog references.
- **WAYDROID PASS for cold relogin** on Android user 12 and QA account 75 /
  character 7. TCP session `07ae25773cc9` returned QueryPets `3140 → 3139`
  and QuestList `785 → 26/404`. Waydroid opened the Town guide for the next
  step. A read-only PostgreSQL snapshot matched the earlier guide capture:
  Pet UID 18 / template 45 in fighting slot 1, two committed guide draws
  and completed quests 10010/10011. The installed
  `com.petalliance2.sea` SHA256 was
  `a205db8689de4ccd370c69cac12843192af3e3e25b30d62303b72cccd9153017`.
  Evidence is in `artifacts/content-integrity-20261120/`, including
  `official.log`, `tests.log`, `qa-relogin-state.tsv` and
  `waydroid-qa-town-cold-login.png`.
- Prior Android captures in `artifacts/content-restoration-20261119/`
  show the staged tutorial result and formation, ordinary free/x1/x10 and
  outfit equip/relogin. The separate fresh character reached quest 10002
  active after 10001. A fresh sequential run through 10010, equipment
  ownership and full Lost Forest/Secret Path clears remain open.
  [Next acceptance tasks](IMPLEMENTATION_BACKLOG.md)
- The current APK passed signature verification. A second Waydroid cold
  login as the independent account 64 / character 4 rendered the equipped
  helmet in Town. STORE reopened and its VIP tab displayed the configured
  level restriction. The selected offer required VIP 12, while the profile
  was VIP 0. The click left the wallet at 2,454 diamonds and sent no 577.
  The eligible Market purchase on this deployment remains pending. See
  `waydroid-qa-outfit-cold-login.png` and `waydroid-vip-eligibility.png`.
- Static shop dependency check found that
  `OrderManUIMgr:buyOrderItems` dereferences Market SKU 203 for item 9986
  while 203 is absent from the target MarketInfo. The password product
  purchase is blocked by the missing SKU and price. Market SKU 202 for a
  separate caller exists and has a valid item reference.

## 2026-11-19 · Official Gacha Waydroid acceptance

**WAYDROID_VERIFIED** for all eight local draw actions exposed by the client.
The official launcher runs `monster2_db` as PostgreSQL role `monster2`.

### Runtime mismatch and repairs

- The earlier `no_local_catalog` came from a test-only feature gate and a
  machine-2 fixture. The installed client schema in `Proto_Pet.lua` decodes
  `0100010001000000` as four little-endian WORDs: `optType=1` (Senior),
  `choice=1` (one draw), `bFree=1`, `choiceEx=0`. Newer APKs append a local
  idempotency key. The server accepts the original eight-byte body.
- No official listeners were running at the start of this session. The
  retrieved TCP trace from the previous official session showed successful
  draw ACKs followed by unanswered request `1519` and a client disconnect.
  This request reads the original wish/dream state. The server now answers
  `1396/code 1`, which the installed client parses and uses to release the
  blocking callback. A separate cold-login trace found the bulletin request
  `324` timing out. It now receives `320/code 0` with a full `Proto.Code`
  header and an empty bulletin vector.
- Result popups now display the item and Pet awards from ACK `1561`. The
  client hides the original guaranteed-rarity banner and the ungranted bonus
  EXP and wish-coin icons. Retry checks the current wallet and restores the
  machine controls on rejection or timeout. The existing guide cancellation
  and reconnect cleanup remain exercised by the Lua tests.
- Source commit `f42e1d55d9512bd294ba9ab808f615587c5ea0b1` completed Gacha
  response handling, diagnostics, and result rendering. Live source commit
  `7ceebb116f69b7a2e61b63ac9e85d43a4508e106` corrects the bulletin wire
  structure. After restart, `server/run_all.sh` logged `dirty=no`. HTTP PID
  17036 and TCP PID 17037 both ran from the project's `server/` directory
  and their pools independently verified `monster2_db` / `monster2`.
  HTTP advertised `192.168.240.1:5568` through port 8080. Both processes
  had `GAME_ENV=production`, `MONSTER2_DRAW_CATALOG=config/local_draw.json`,
  `LOCAL_PAYMENT_SANDBOX=1`, and `PAYMENT_PROVIDER=local`.
  `MONSTER2_TEST_DRAW_CATALOG` was absent from both.

### Catalog and backup

- The official catalog is [server/config/local_draw.json](../../server/config/local_draw.json).
  The launcher resolves it against `server/` and validates references and
  normalized weights before opening either port. The TCP process logs the
  loaded catalog. The test and official launcher logs matched SHA256
  `c43e24de424c90e99443dcf360a9fe906e8cd583c6347d07aec2c41a2b2c3b45`,
  with three machines, three local pools, eight reward entries, zero missing
  references, and the modes below. The APK's original data contains three
  machines, 17 linked pools, and 27 award entries. The local pools use explicit
  weights totaling 10,000 per pool and original price and cooldown metadata.
  Original rarity artwork is still present on the machine selection screen.
  First-draw, guarantee, wish, dream and VIP rules remain unsupported.
- The untouched pre-deployment backup is
  `artifacts/gacha-runtime-20261119/monster2_db-before-gacha-runtime.dump`.
  SHA256 `b4bbb27fb6e850288da96e53523ee50a6d21d17d5dd76916fa12d744012fcde2`.
  It restored in one transaction into `monster2_restore_gacha_b4bbb27f`.
  The restore exited successfully. Data digests matched for all 17 tables,
  including characters, Pets, quests, inventory, and the Gacha ledger.
  All 182 constraints were validated. The existing production draw ledger
  was reused. The owner account's wallet, inventory, Pet slots and draw
  count matched the pre-deployment snapshot.

### Real client results and persistence

- Waydroid reached Android boot completion and ADB was online after restarting
  the desktop session and unfreezing its container. The authorized agreement
  and the draws used Android user 10, a separate device login, and controlled
  account 64 / character 4. The fixture set level 15, map unlock 5, and a
  bounded test wallet. It skipped the sequential tutorial, which is a separate
  acceptance case.
- Installed package `com.petalliance2.sea` matched the signed release
  `dist/monster2_local-gacha-runtime.apk`, SHA256
  `a205db8689de4ccd370c69cac12843192af3e3e25b30d62303b72cccd9153017`.
  APK certificate SHA256
  `f6a9b74ac979b6f3c221eb0b21789619b1238c89ca813b9033a60425cf489a3a`.
  Of 12,655 non-signature archive entries, only the packed
  `GachaViewMgr.lua` changed from the prior installed APK. The in-place update
  preserved application data. The encrypted module matches tracked source
  after decoding.

| Machine | Free | Paid x1 | Paid x10 |
| --- | --- | --- | --- |
| Senior (1) | WAYDROID_VERIFIED, five daily chances and 300-second cooldown | WAYDROID_VERIFIED, 10,000 gold | WAYDROID_VERIFIED, 95,000 gold |
| Supreme (2) | WAYDROID_VERIFIED, 48-hour cooldown | WAYDROID_VERIFIED, 288 diamonds | WAYDROID_VERIFIED, 2,588 diamonds |
| Skill (3) | — | WAYDROID_VERIFIED, 98 diamonds | WAYDROID_VERIFIED, 898 diamonds |

- The rebuilt APK recorded eight successful `1392 → 1561/code 0` callbacks
  and displayed the draw results. Supreme's extra `1519 → 1396/code 1`
  resolved without a callback timeout. During a Senior retry, the QA wallet
  was temporarily set below the price to simulate a stale client balance.
  `1561/code 1` displayed the failure, the ledger count remained five,
  and the next draw worked from the same machine after restoring the test wallet.
- After both passes, the QA ledger held 11 successful transactions. The ledger
  totals matched the Bag (item 1 ×39 and item 2 ×45) and the collection (four
  new Catepii, template 26). The final wallet was 85,000 gold and 540 diamonds
  from a 200,000 gold and 7,000 diamond test budget. Closing Gacha opened the
  Bag immediately. After an official server restart and app force-stop, a
  new login showed the same wallet, Bag counts and five Pets. The PostgreSQL
  snapshots matched before and after. The final cold login resolved
  `324 → 320/code 0` and stayed connected during the Bag and Pet checks.
- **TCP_TESTED** on both `monster2_test_db` and `monster2_db` through the
  official launcher with the same catalog. A disposable character in each
  environment exercised free, x1 and x10, checked notification and ACK order,
  replayed a request key, and verified the rewards on a cold TCP relogin.
  **UNIT_TESTED / PostgreSQL integration**: all 108 tests passed. Coverage
  includes startup failure with an incomplete catalog, source/hash/mode
  parity, original request bytes, cooldown rejection, replay protection,
  Lua guide cleanup, and the bulletin and Gacha follow-up ACKs.
- Local evidence under `artifacts/gacha-runtime-20261119/`:
  `waydroid-final-supreme-paid-x10.png`, `waydroid-final-rejected-retry.png`,
  `waydroid-final-relogin-bag.png`, `waydroid-final-relogin-pets.png`,
  `waydroid-final-net.log`, `waydroid-final-relogin.log`, `official.log`,
  `tests.log`, `restore.txt` and the PostgreSQL snapshots.

### STORE and M-PASS follow-up

- The same QA profile opened STORE and used the already deployed local
  payment path. Package 2 credited 160 diamonds, and M-PASS package 10001
  credited 400 diamonds and created a 30-day entitlement. Both sent
  `90 → 473, 89/code 0` and recorded `simulated=true`. Cold login requested
  the eligible daily claim using `3102 → 473, 3103/code 0`, credited 160
  diamonds, and persisted claim day 20776. The wallet moved from 540 to
  700 to 1,100 to 1,260 diamonds.
- The daily wallet notification exposed a VIP representation mismatch:
  PostgreSQL rank 0 was sent as client table ID 0. The login packet uses ID
  1 for rank 0. Commit `cae7a80f752686d9b2a6af87183c729b96c83bf3` now uses
  the same mapping for login, character values and wallet notifications.
  STORE reopened after relogin. A renewal credited 400 diamonds and extended
  the entitlement by 30 days to 2027-01-18 17:58:06 UTC+07. The claim-day
  row retained 20776. The VIP progress display and legacy M-PASS perk text
  still require separate verification against the configured rewards.
- Evidence: `waydroid-next-local-purchase.png`,
  `waydroid-next-mpass-purchase.png`, `waydroid-next-mpass-store-reopened.png`,
  `waydroid-next-mpass-renewal.png` and the purchase snapshots in the same
  artifact directory. No external checkout was used.

The next runtime cases are an in-game item purchase with gold and consecutive
Adventure map clears. The original Gacha tutorial sequence is tracked
separately from the isolated draw fixture.

## Official local draw deployment

Historical checkpoint for the previous APK and launcher session.

- The reported bytes `0100010001000000` are four little-endian WORDs in the
  shipped writer, `optType=1, choice=1, bFree=1, choiceEx=0`. Machine 1 exists.
  The code that emitted `no_local_catalog` used a test-only environment gate
  and a partial machine-2 JSON. The request did not select a bad mode.
  Before deployment the production unit was failed with status 137 and had
  no listeners. The prior logged launcher ran code `58c07a0`, HTTP PID 120794
  and TCP PID 120795 from `server/` against `monster2_db`.
- Backup `artifacts/gacha-runtime/monster2_db-before-gacha.dump` SHA256
  `e1e45b1cb2855b5bd2ca13fe0501cc0db2a5ae7e296d46f29f00c4e77eb0dc18`.
  Restored in one transaction into a private PostgreSQL cluster as a
  non-superuser restore role.
- Release `2cbe0bbf311b26259e301f620deafd1ea8c239a6` booted using the official
  unit, HTTP 140117 and TCP 140118, both in the repository `server/` directory.
  Both pools verified `monster2_db` / `monster2`.
  `GAME_ENV=production`, `MONSTER2_DRAW_CATALOG=config/local_draw.json`.
  Payment settings remain `LOCAL_PAYMENT_SANDBOX=1`, `PAYMENT_PROVIDER=local`.
- Active test and official TCP log hashes matched
  `c43e24de424c90e99443dcf360a9fe906e8cd583c6347d07aec2c41a2b2c3b45`,
  with 3 machines, 3 normalized local pools, 8 reward entries and 0 missing
  references. Machines 1 and 2 accept free, x1 and x10 for eligible requests.
  Machine 3 accepts paid x1 and x10. The pool weights are local design choices.
  Original guarantee, wish, dream and VIP interactions remain unsupported.
- 108 automated tests passed on `monster2_test_db`. An invalid catalog was
  rejected before listeners started. Live test and live production both
  accepted free, x1 and x10, rejected the replayed key and returned the earned
  12 items after cold TCP login. The production smoke used disposable account
  61 / character 3 and removed it afterward. The before and after snapshot
  of real account 6 / character 2 gold, diamonds, item stacks and Pet count
  matched. PostgreSQL tests verified a Pet grant and persistent retry rejection.
  The Lua regression suite verified guide cleanup on rejection, timeout and
  reconnect along with ignoring a result after the draw callback is cancelled.
- ADB was online, Waydroid was RUNNING and Android reported boot complete.
  The staged update preserved Android user 0 app data. Installed
  `com.petalliance2.sea` APK SHA256
  `89eb276aa803c1ddbe1c02e48d6ce2f59399d3e7e98be23d7474142200291d7e`
  (`dist/monster2_local-gacha-labeled.apk`). The client labels the menus
  as local pools and removes the legacy prize preview.
- Waydroid owner account connected to the official server, reached MainScene
  and opened the Gacha menu with cooldown read `1573 → 1526/code 0`.
- **Android Gacha acceptance remains open.** The separate Android QA user
  needs to complete its agreement prompt before it can be used for payoff,
  animation, close and relogin checks. Draws were not attempted on the real
  account. Runtime TCP proof does not cover Android result rendering.

The previous APK is `dist/monster2_local-recharge.apk` with SHA256
`364d275f98101e548758bc7b46ce775b7c9d0f13f830a574d24d2a2df5134e76`.
The database change is additive. Preserve later player progress when rolling
back the server or APK.

## Opt-in draw and independent fixture follow-up

- Code commit `f7da34d673f3a0b1cc3ec17649d166de7b72e0bc` passed 105 tests with
  real PostgreSQL. The official test launcher used that clean commit on
  `monster2_test_db` at HTTP 18080 and TCP 15568.
- Smoke verification from a disposable independent fixture read its seeded
  quest and Adventure state, drew free, x1 and x10, and read 24 items after a cold
  TCP relogin. PostgreSQL held 124 diamonds from an initial 3,000 and ledger
  costs 0, 288 and 2,588. The fixture and its ledger rows were then removed
  through the fixture rollback.
- The local QA APK is `dist/local-draw-qa.apk`, SHA256
  `26de18810b4e95c5c4619597a66eb3e194354abbf054bc8d36742cc100bf13b0`.
  This APK uses only the alternate ports configured for the test launcher.
- The first streamed Android installation stalled in dexopt and Android's
  Package Manager became unavailable. A Waydroid session restart and a staged
  APK install restored Package Manager. Waydroid launched the signed QA APK in
  profile 10 and reached the agreement screen. Evidence is
  `artifacts/local-draw-qa/waydroid.png`. No Android draw was performed.
- The test service was stopped and Android returned to the owner profile on
  its original APK SHA256
  `364d275f98101e548758bc7b46ce775b7c9d0f13f830a574d24d2a2df5134e76`.
- For the next independent scenario, seed its active quest and Adventure
  prerequisites using [PLAY.md](../../server/PLAY.md). Verify the distinct UI
  paths by tapping their actual controls in the authorized QA profile.

## Source and runtime

- Official launcher from clean commit `58c07a01b389d5fde0c8e1c2c021e8733595dd37`. Verified HTTP PID 120794 and TCP PID 120795 on `monster2_db` as `monster2`, with `LOCAL_PAYMENT_SANDBOX=1` and `PAYMENT_PROVIDER=local`.
- Client repair commit `9449da9` and isolated QA fixture commit `99dde99`. The official test launcher verified clean `99dde996084838eb46cdcfeb7fabc581f791dbbb` on `monster2_test_db`, using HTTP 18080 and TCP 15568. The test listener was stopped at the end of verification.
- Restored Android owner user 0 and the prior installed APK after the test. Installed SHA256 `364d275f98101e548758bc7b46ce775b7c9d0f13f830a574d24d2a2df5134e76`.
- Local signed QA APK `dist/monster2_gacha-recovery-qa.apk` SHA256 `9abd5a15bb94282802814d6fb1f4ccdd301bef8a430a3f157b693610a5bdd471`. The QA-only build connects to the alternate test ports and has the same signer as the prior APK. Its three repair modules came from the tracked source.
- Local evidence under `artifacts/gacha-input-20261118/` includes the suite log, test launcher log and Waydroid screenshot at the agreement screen. Production database and application preferences were not used for fixture creation.

## Verified and remaining

1. The 103-test suite passed with PostgreSQL enabled. Real framed TCP verified the existing draw rejection and unchanged persistent state. Lua verified guide callback cleanup and preservation of quest status.
2. The separate Android QA profile, user 10, has reached the app's agreement screen. An authorized profile operator needs to handle that prompt to continue the isolated in-app tests. The QA service can be relaunched with `./server/run_all.sh test`, `DATABASE_URL` pointing at `monster2_test_db`, `HTTP_PORT=18080`, `GAME_PORT=15568`, and the same local payment flags.
3. Use the documented fixture in [server/PLAY.md](../../server/PLAY.md) after a QA device binding exists. Capture the reject-and-close sequence, then check store and map input. Record the sequential tutorial independently from any fixture.
4. Verify actual PURCHASE and M-PASS claim with wallet and entitlement state. Then verify consecutive map clears and cold relogin. Existing tests cover local payment transactions. Successful draw rewards, counters and result animations remain outside the maintenance checkpoint.

## 2026-11-29 · Official private Super Evolution and sequential Adventure QA

The authoritative runtime uses `server/run_all.sh local` under the transient user unit `monster2-local-20261129.service`. The server release is `d6642433fed0882a04bef997b0ee8cab0ee36bb4`, with `monster2_db`, role `monster2` and official APK `com.petalliance2.sea` version 7, SHA256 `174dbd6b96e5f98ac9951c0105f1898e6837ebc60b45e1417f049eb3e11f7ddd`. The pre-restart production archive was restored and compared in `monster2_restore_verify`. The preserved previous APK is `dist/monster2_local-adventure-economy.apk`.

Katty 208→20003 and Pisces 223→20017 completed through 729/728 on both QA databases. Live character 7 was a controlled test account. A cold device login showed both forms in their original slots. The optional Relation policy is scoped to the explicit private launcher. The primary character `minh` 6:2 already had X·Katty at UID 51 before this cycle.

Jungle Normal 6 completed on both launchers with actual Waydroid movement, cut and stone obstacles, trainer battles, floor changes, Sword in Stone, coin, chest and exit. Live char 7 kept mask 15 after cold login and verified Sweep x1 and x10. Quest 20004 committed after the result screen and activated Route 11. Route 11 trainer group 2011 completed quest 2010 and unlocked Puzzle Normal 7.

The Route 10 world gift exposed a missing notification. The isolated replay of the patched 3133/3132/767 path immediately sent 400/726 and granted the configured rewards. The official Route 13 gift then exercised the same code and quest 2012 received its configured reward once.

Official Waydroid then cleared Normal Puzzle 7, Trap 8, Broken Road 9, Hive 10, Death Valley 11 and Stonehenge 12. Their stored crown masks are 15. The loader repaired four self-referencing quest prerequisites with a unique incoming edge, including 2013. The next shared fix defers early invisible guide projections until their actual parent is committed. Official cold login recovered quest 2015 and then guide 10051 using the completed Route 16 trainer objective. The Broken Road clear committed 20007 and opened Hive. Hive quest 20008 granted Pygon and opened Desert. Desert quests 2016 and 2017 advanced from actual World captures, including missed throws followed by success. Stonehenge quest 20022 committed, opening the route to Watchtower.

The official Watchtower replay exercised the NPC award fix. Selena cell 1282 returned 3079 code 0 after the configured trainer goal. The saved reward, clear mask 15 and quest 20023 persisted after relogin. The observed later Observatory clear has mask 9. Tomb is the active QA run, with trainer 1925 won and quest 20026 active at `map_lock=40-0`. Map expansion stopped on request.

The Adventure graph records 290 definitions, 275 authored geometries, 267 without a known structural reference error and the last checkpoint per map. The final isolated run executed 173 tests. The 172 passing tests include PostgreSQL TCP, Evolution, Adventure and Lua coverage. The pre-existing seven-day expiry expectation remains the only failure.

[Super Evolution acceptance](SUPER_EVOLUTION_ACCEPTANCE.md)

[Adventure progression and resume state](ADVENTURE_AUTOPLAY_PROGRESS.json)

[Official launcher parity](LAUNCHER_PARITY_REPORT.md)
