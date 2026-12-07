# Gameplay fixes · 2026-12-07

## Bản sửa tiếp theo · Tách aggro đỏ/xanh

- `Proto_Adventure_Types.lua` giải mã `autoAttack` và `disappear` riêng. `AdvCharMgr.setTrainerVision` lấy cờ `disappear == 1` để chọn hiệu ứng xanh. Audit có 173 nhóm Adventure mang cả hai cờ. Một số ca đã mở nằm ở Secret Path 2 Scene 44 và Gym 22 Scene 2960.
- `AdvCharMgr.lua` dùng một điều kiện cho vẽ tầm phát hiện, chặn khởi tạo truy đuổi, bộ kiểm tra và lịch theo dõi. Callback chủ động `clickEvent → battle_` giữ nguyên quyền thách đấu của nhóm xanh. Bộ kiểm tra không ghi DB. Luồng trận `136/210` giữ nguyên.
- `trainer_tiles_harness.lua` tái hiện lỗi xanh liền kề trước bản sửa. Sau sửa qua ca xanh liền kề/cách một ô, thao tác bấm xanh, đỏ liền kề/hai ô, đường bị chặn/bị chiếm, đã hạ và overlap. Tổng 187 test, 128 qua và 59 skip.
- APK ứng viên `e2c7f6dc9f5e61d4c77f21b6091aee23a169d06d03f29454ab696acbaadc5e3b` ký cùng chứng thư với bản trước, giải mã đúng source Lua mới, giữ CRC các entry khác và offset tài nguyên gốc. QA đăng nhập qua launcher bằng `2156/2183`, nhận `770/747`, nhưng World thiếu texture và nền đen. Đã quay lại APK và manifest trước `f06b440f15f5def7171e2418871429674456e3dfeb73ac68dd9d71ace724b2fd`. Doctor khớp hash thiết bị và `monster2_db` / `monster2`, HTTP/TCP PID `215333/215334`.
- Trạng thái `MANUAL_RETEST_REQUIRED`. APK rollback hiển thị World và các giá trị ví/stamina đã lưu trên cùng QA sau cold login. Giữ APK ứng viên trong `dist/monster2-npc-hostility-local.apk` và ảnh so sánh riêng trong `~/.local/state/monster2/npc-hostility-20261207/`. Lượt này sửa hai file source/test ở trên cùng năm tài liệu bàn giao, không có thay đổi gameplay trên DB, map mới hoặc thay đổi staged.
- Quota App Server lúc bàn giao 5 giờ 78%, tuần 9%. Hoãn Science, Inherit, Auto Looting và Maze. Lượt tiếp theo thử tạo APK từ bản rollback bằng cách thay đúng một entry `AdvCharMgr.lua`, so render trước khi nghiệm thu Secret Path 2 và Wise Arena 3.

## Bằng chứng từ mốc gameplay trước

Gameplay chạy từ canonical checkout qua `server/run_all.sh` trên `monster2_db`, role `monster2`. Phần dưới ghi kết quả trên nhân vật QA có sẵn. Các giao dịch thử không dùng nhân vật chơi chính.

| Hệ thống | Trạng thái | Bằng chứng và phần còn mở |
| --- | --- | --- |
| Buy Gold | WAYDROID_VERIFIED | `463/449`. UI cũ hiển thị **lượt còn lại**. Handler cũ luôn từ chối. Giá đầu 15 kim cương và 20.000 vàng. Lượt 2–31 trả 2.240.000 vàng và trừ 4.440 kim cương. |
| Buy Stamina | WAYDROID_VERIFIED | `1242/991`. Mua 20 lượt với VIP 20 có giới hạn gốc 19, giá tổng 10.450 kim cương. Stamina tăng 549 → 2.949 với giới hạn hồi tự nhiên 150. |
| Daily Sign In | WAYDROID_VERIFIED | `806/676` trả JSON thật thay cho chuỗi rỗng. Ngày 7 qua `715/716` hiển thị vật phẩm 9987 ×1 và bộ đếm 0 → 1, giữ sau cold relogin. Sau đó Late Sign In ngày 1 qua `827/698` trừ 200 kim cương, nhận thêm 9987 ×1 và hiện hai dấu tích. Đã kiểm tra claim trùng bằng giao dịch rollback. |
| Achievement | WAYDROID_VERIFIED | Trophy `268/837`, claim `328/485`. USER STRENGTH I dùng trường `zldj1` trước đó chưa được backend hỗ trợ. Claim 1135 tăng 10 Medal và 10 kim cương, giao diện chuyển sang USER STRENGTH II. Collection `72/74`, `73/67` dùng đường dẫn hiện có, còn thiếu ca nhận thưởng UI mới. |
| Potential | WAYDROID_VERIFIED | `69/70` đọc node đã mua. `68/71` mua 101, 201 và 301 với tổng 60 Medal. `321/323` reset hoàn 60 Medal, trừ 4.000 kim cương theo GlobalConfig 73. Hiệu ứng lấy từ catalog và client battle/stat code. Còn thiếu đối chiếu chỉ số trận cho từng hiệu ứng. |
| Science Laboratory | WAYDROID_VERIFIED | `659/651` thay danh sách rỗng bằng ba đơn vật liệu. Đơn 61 qua `660/661` trừ sáu Fruit Cake, 99 → 93, và thêm 96 Science Point. `654/656` chi 40 điểm, HP Main Lv.1 → Lv.2 và +10 → +20. Refresh `652/646`, Sub và star-up `653/650` có backend, cần thêm ca Waydroid. |
| Laboratory movement | WAYDROID_VERIFIED | `TownMapMgr.sendSelfPosition` gửi `45/35` với `Map/TownMap/lab_01.csb`; allowlist cũ chỉ nhận `town_NN.csb`. Walk thực tế ghi x=320, 511, 702 và 624 trong log. Town thường vẫn nhận vị trí qua cùng handler. |
| Pet Inherit | BLOCKED | `PetEatPetViewMgr` gửi hai owned UID qua `371/374`. Donor phải là Pet dự bị cùng template, skin khác 0, khác skin đích và thỏa ràng buộc Relation. Cost lấy từ `PokemonInfo.eatCost`. Thiếu hợp đồng thay kỹ năng và quyền sở hữu sau consume. Xử lý từ chối đúng ACK và sửa callback dùng biến `code` chưa khai báo. |
| Search Auto Looting | BLOCKED | `ExploreViewMgr` mở `PetExploreMgr`. Query `1074/1109`, start `1138/1136`, collect `1041/1066`, mở rộng túi `1945/1951`. Có timer, VIP reduction và `ExploreRandomAwardInfo`, còn thiếu quy tắc nhóm, lựa chọn reward và settle khi đổi vùng. |
| Search Maze | BLOCKED | Đây là Lost Tower. `LostTowerMgr.sendCreateReq` đợi `855/883`, rồi phục hồi bước `18/17`. Còn thiếu một `CharacterLostTowerData` hợp lệ, sinh floor/event và xử lý bước, loot, boss. |
| Trainer auto-aggro | IN_PROGRESS | Waydroid Dark Eye 29 Normal. Bước vào ô đỏ ngay cạnh Krakken mở đoạn thoại rồi trận `136/210` tự động, không bấm vào NPC. PostgreSQL ghi group 173, battle type ID 4981, `won`; tile mất màu đỏ sau trận. Lua harness qua ca cách một ô, ngoài vùng, ô chặn/bị chiếm, đã hạ, trận đang chạy và overlap. Còn thiếu ca cách một ô trên Adventure thứ hai và kiểm tra defeated sau reconnect. |

## Quy tắc và file chính

- `server/stamina.py` dùng `GoldPointInfo` và `BuyPowerInfo`. Hai cờ `LOCAL_UNLIMITED_GOLD_PURCHASES` và `LOCAL_UNLIMITED_STAMINA_PURCHASES` chỉ có hiệu lực trong private-local. Sau dòng giá cuối, dùng lại dòng đó. Mỗi request từ overlay mang bộ đếm đã báo giá. Khóa hàng PostgreSQL kiểm tra đếm, giá, số dư và giới hạn serialize. Client cũ không có bộ đếm trong request cần mở lại popup để lấy quote mới.
- `server/handlers/progression.py` giữ tháng, `days` và `repairTimes` trong `game_values`. Reset 06:00 UTC+7, phần thưởng từ `SigninInfo` và `AwardElementInfo`, bù ngày cũ theo `SigninRepairCostInfo`. Điểm sức mạnh Trophy kiểm tra các Pet ở slot 0–2, cùng phạm vi với `PokemonInfo.getPetArmy()`. Reconciliation đọc ra 110.899 và 68.088, khớp case báo lỗi và QA. Các nhóm achievement còn thiếu counter được giữ ở trạng thái từ chối.
- `server/handlers/science.py` dùng 88 định nghĩa material và 15 định nghĩa Science. Quy tắc xoay đơn private-local chọn một đơn từ mỗi nhóm 1/2/3 theo trọng số catalog, cố định theo nhân vật, ngày và lượt refresh. Server lưu node, số lượng đã nộp và điểm trong `game_values`. Refresh giá 100/200/300 kim cương, điểm và vật phẩm upgrade đọc từ bảng gốc. Gói nộp một phần của APK cũ thiếu idempotency key. Các lần gửi giống hệt nhau vẫn hợp lệ nếu còn đủ vật phẩm và quota đơn.
- `AdvCharMgr.lua` và `SearchingMgr.lua` giữ điều kiện `autoAttack`, floor, fog, active state, tile phía trước, chặn và trận đang mở. Sau bước đi hoàn tất, vùng chồng chọn Trainer có tile index nhỏ hơn. Adjacent mở trận tại chỗ, khoảng cách hai dùng luồng bước NPC đã có. Không đổi dữ liệu map.
- `tools/build_runtime_client.py --gameplay-fixes-overlay` dựa trên APK Exploration đang chạy tốt. Bản đóng gói lại toàn bộ ZIP làm texture không hiện. Build hiện chỉ thay sáu entry Lua, đã kiểm tra offset và CRC của phần còn lại. Chứng thư ký khớp bản cài trước. APK rollback `dist/monster2-exploration-local.apk` còn tại chỗ.

## Kiểm thử và bàn giao

- 187 ca Python, 128 qua và 59 skip do guard của bộ integration cũ. Lua Trainer harness và cú pháp sáu module APK qua. Probe handler trên `monster2_db` kiểm tra replay mua vàng cả khi kết nối lại, replay mua stamina, claim trùng, Potential thiếu node cha, Science vượt quota đơn và thiếu vật phẩm/điểm. Giao dịch ngoài đã rollback và snapshot ví bằng trước probe.
- Các lần mua, claim và nộp vật phẩm qua Waydroid ghi dữ liệu của QA. Không có migration, reset, cấp đồ bằng SQL hoặc database/server gameplay phụ. Ảnh và bằng chứng riêng ở `~/.local/state/monster2/gameplay-fixes-20261207/`.
- Git base `f331c42d9a525ea0d4cc50909c20b1797d14828f`. Official HTTP/TCP PID `183961/183962`, cổng `8080/5568`. APK cài SHA256 `f06b440f15f5def7171e2418871429674456e3dfeb73ac68dd9d71ace724b2fd` khớp manifest. Cold login trên bản này giữ ví, stamina, claim ngày 7 và điểm chiến đấu tăng 68.088 → 68.094 sau Science HP. Các thay đổi nằm ngoài index, gồm 162 lượt xóa artifact đã có từ đầu.
- Quota App Server còn 10% khi bàn giao. Bước kế tiếp là dùng một Trainer có hai ô đỏ trên Adventure đã mở. Ưu tiên Wise Arena 3 floor 2 nếu tài khoản QA còn quyền vào. Kiểm tra NPC bước một ô rồi mở trận, sau đó cold relogin giữa lượt để xác minh Trainer đã hạ.

## Working tree

- Client và build thay đổi `decoded_lua/assets/src/GameMgr/Searching/AdvCharMgr.lua`, `decoded_lua/assets/src/GameMgr/Searching/SearchingMgr.lua`, `tools/build_client_patch.py` và `tools/build_runtime_client.py`. Thêm `.gitattributes` cho hai Lua dùng CRLF.
- Server thay đổi `server/character_values.py`, `server/config/local-play.env`, `server/config/runtime_client.json`, `server/db/database.py`, `server/game_socket.py`, `server/handlers/chat.py`, `server/handlers/economy.py`, `server/handlers/map.py`, `server/handlers/pet_development.py`, `server/handlers/player.py`, `server/handlers/progression.py`, `server/launcher_preflight.py`, `server/run_all.sh` và `server/stamina.py`. Thêm `server/handlers/science.py`.
- Test thay đổi `server/tests/fixtures/trainer_tiles_harness.lua` và `server/tests/test_runtime_contracts.py`.
- Bàn giao thay đổi `AGENTS.md`, `opencode_report.md`, `EXECUTION_CHECKPOINT.md` và `IMPLEMENTATION_BACKLOG.md`. Thêm báo cáo này. Tổng cộng 24 file tracked sửa và 3 file mới. Giữ nguyên 162 file artifact đã bị đánh dấu xóa từ trước.
