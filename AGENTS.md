## Production-First Reconstruction Policy

- Phát triển trong `/home/quagmihn/Project/monster2_rebuild`. Dùng duy nhất `./server/run_all.sh` và `monster2_db` với role `monster2` để chạy và kiểm tra gameplay. `./server/run_all.sh doctor` dùng cùng cấu hình.
- Dùng tài khoản hiện có. Chỉ tạo QA mới khi ca kiểm thử không thể tái hiện bằng dữ liệu hiện có. Quy trình này dùng Human Playtest. Người chơi điều khiển Adventure, agent kiểm log, sửa source chính và kiểm tra lại qua Waydroid.
- Giữ unit test và integration test hữu ích. Chạy test thuần với `TEST_DATABASE_URL` bỏ trống. Các fixture cũ yêu cầu database dùng một lần được giữ làm regression tham chiếu. Kiểm tra ghi trên database chính phải có rollback hoặc dữ liệu có thể dọn an toàn.
- Người dùng cho phép reset dữ liệu game cục bộ khi thực sự cần và đã sao lưu có thể phục hồi. Ưu tiên sửa hẹp để bảo toàn dữ liệu không liên quan.
- Mỗi bản sửa cần kiểm tra launcher, runtime, database và Waydroid trước khi ghi PASS. Cập nhật checkpoint và Git. Áp dụng ngưỡng quota bên dưới để chốt và bàn giao.

## Production Verification Requirements

- The canonical project workspace is `/home/quagmihn/Project/monster2_rebuild/`.
- The canonical server launcher is `server/run_all.sh`.
- The intended production database is `monster2_db`.
- Develop and validate in the canonical checkout with the official launcher and database.
- Verify that the production launcher starts the intended updated implementation.
- Verify the actual running process, source revision, and database connection.
- Perform relevant end-to-end gameplay checks through Waydroid whenever available.
- Verify persistence after logout, login, and server restart where applicable.
- Back up production data before risky migrations.
- Report unit test evidence and Waydroid runtime results separately.
- If production verification is blocked, report the task as partially completed rather than fully passed.

## Gameplay handoff

- Start with the [project README](README.md), then resume from [Execution checkpoint](docs/reconstruction/EXECUTION_CHECKPOINT.md) and [Implementation backlog](docs/reconstruction/IMPLEMENTATION_BACKLOG.md).
- Seven-day claims and diamond offers share the time window based on `characters.created_at`. The installed APK closes the event after seven elapsed days. Use a controlled clock in standalone tests and an eligible existing character for runtime checks.

## Monster2 Orchestrator

- Trong Codex chạy từ root repository, gọi `$monster2-orchestrator <yêu cầu phát triển Monster2>`. Skill nằm tại [.agents/skills/monster2-orchestrator/SKILL.md](.agents/skills/monster2-orchestrator/SKILL.md). Nếu session chưa hiện skill mới, mở lại Codex từ root. Khi CLI không có skill picker, có thể đọc `SKILL.md` trực tiếp.
- Master chọn workflow và dùng skill phụ theo phạm vi. Tác vụ chỉ đọc dừng ở bằng chứng trong source. Tác vụ triển khai xác minh và tích hợp thay đổi đã kiểm thử vào canonical checkout. Kiểm tra production, restart hoặc push theo quyền đã cấp cho tác vụ. [Skill registry](.agents/skills/monster2-orchestrator/references/skill-registry.md) · [Workflow routing](.agents/skills/monster2-orchestrator/references/workflows.md)

## Quản lý quota Codex

| Quota còn lại | Cách làm |
| --- | --- |
| Trên 20% | Làm từng milestone gameplay độc lập. |
| Trên 10% đến 20% | Giới hạn phạm vi ở milestone nhỏ có thể nghiệm thu riêng. |
| Trên 5% đến 10% | Hoàn tất bản sửa an toàn đang làm, chạy regression tập trung và ghi checkpoint. |
| 5% hoặc thấp hơn | `HANDOFF_ONLY`: bảo toàn thay đổi, kiểm tra launcher, ghi bàn giao và dừng. |

Kiểm tra hai quota ở ranh giới milestone bằng `account/rateLimits/read` của Codex App Server với cửa sổ 300 và 10.080 phút. Dùng tỷ lệ còn lại thấp hơn. Nếu thiếu giá trị có thẩm quyền, ghi `UNKNOWN` cho cửa sổ đó. Mọi thay đổi đợt này để ngoài index cho người dùng duyệt.

## Latest Development Handoff

- **HANDOFF_ONLY · 2026-12-07.** App Server báo còn 47% cửa sổ 5 giờ và 4% cửa sổ tuần. Cú pháp launcher, `doctor` và `git diff --check` qua. HTTP/TCP vẫn ở PID `223723/223724`, DB đúng `monster2_db` / `monster2`. QA còn 1.156 điểm và 0 hộp 12000. Khi quota cho phép, nghiệm thu nút Refresh và Sub node 7 trên Waydroid. [Checkpoint](docs/reconstruction/EXECUTION_CHECKPOINT.md)

### Science Point từ Bag · 2026-12-07

- Hộp `12000` mở nhận 100 Science Point từ Drop 1062 → Reward 5075 → Award 244/loại 18. Backend nay tăng ví `game_values.sciencepoint` cùng giao dịch trừ stack, gửi `112/473/526` và dùng 9988 làm biểu tượng thưởng. Bản APK chính có token mở hộp nên replay không cấp lại. Không đổi schema.
- Official launcher đã restart ở `f331c42` với source sửa chưa commit, `monster2_db` / role `monster2`, HTTP/TCP PID `223723/223724`. APK đã nghiệm thu trước đó vẫn khớp manifest. 188 test chạy, 129 qua và 59 skip, probe DB rollback qua.
- Refresh 06:00 UTC+7, Sub 7 và Main Research Star-up đã qua probe rollback. Pet Inherit `371/374` vẫn chờ xác minh chính xác quy tắc thay kỹ năng và donor. [Báo cáo Science/Inherit](docs/reconstruction/SCIENCE_INHERIT_ACCEPTANCE.md)
- Waydroid USE và USE 10 TIMES tăng ví QA 56 → 156 → 1.156 và trừ hộp 11 → 10 → 0. Laboratory hiển thị 1.156 sau cold login. Quota lúc bàn giao 5 giờ 52%, tuần 5%. Phiên sau nghiệm thu Refresh/Sub/Star-up qua UI khi còn quota.

### Phân loại Trainer đỏ và xanh · 2026-12-07

- `AdvCharMgr.lua` chỉ tự kích hoạt Trainer khi `autoAttack == 1` và `disappear ~= 1`. Cờ `disappear == 1` chọn hiệu ứng xanh trong client. Catalog có 173 nhóm mang cả hai cờ, nên kiểm tra `autoAttack` riêng từng để NPC xanh tự đánh. Tương tác chủ động vẫn dùng `clickEvent` và luồng battle cũ.
- Harness bắt được lỗi trước sửa, sau sửa qua ca NPC xanh ở cả hai khoảng cách, bấm xanh chủ động, đỏ tự đánh, blocked, defeated và overlap. Tổng 187 ca Python, 128 qua và 59 skip theo guard cũ.
- Official launcher đã restart tại Git base `f331c42`, source chưa commit, `monster2_db` / role `monster2`, HTTP/TCP PID `215333/215334`. APK mới `e2c7f6dc9f5e61d4c77f21b6091aee23a169d06d03f29454ab696acbaadc5e3b` đăng nhập được nhưng World hiển thị đen trên QA. APK và manifest rollback `f06b440f15f5def7171e2418871429674456e3dfeb73ac68dd9d71ace724b2fd` đã xác minh render đúng sau cold login. Bản sửa Lua vẫn ở working tree. Quota lúc bàn giao 5 giờ 78%, tuần 9%.
- Khi QA render bình thường với bản ứng viên, thử Secret Path 2 đã clear, nhóm xanh 2 ở Scene 44. Đi qua ô gần NPC rồi bấm chủ động, kiểm tra số lần tạo trận trước/sau. Sau đó xác minh đỏ hai ô ở Wise Arena 3 floor 2 và defeated sau reconnect. [Báo cáo gameplay](docs/reconstruction/GAMEPLAY_FIXES_20261207.md)

### Gameplay fixes · 2026-12-07

- Official launcher dùng `monster2_db` / role `monster2`, HTTP/TCP PID `183961/183962`, Git base `f331c42d9a525ea0d4cc50909c20b1797d14828f` và mã chưa commit trong canonical root. APK `com.petalliance2.sea` mới có SHA256 `f06b440f15f5def7171e2418871429674456e3dfeb73ac68dd9d71ace724b2fd`. Giữ APK Exploration trước để rollback.
- QA trên Waydroid đã mua Gold tới lượt 31 và stamina tới 20, điểm danh ngày 7, claim Trophy 1135, mua/reset ba nhánh Potential, đi trong Laboratory, nộp sáu Fruit Cake và nâng HP Main Lv.2. 187 ca Python, 128 qua và 59 skip. Probe ghi trên QA dùng giao dịch ngoài rollback. Không có migration hoặc reset.
- Waydroid Dark Eye 29 tự mở trận với Krakken khi bước lên ô đỏ liền kề. PostgreSQL lưu `won`. Ca cách một tile qua Lua harness, còn thiếu nghiệm thu Waydroid và defeated sau reconnect. Pet Inherit thiếu quy tắc chuyển kỹ năng khi tiêu donor. Search Auto Looting còn thiếu settle, Maze là Lost Tower riêng. Quota App Server 10% khi bàn giao.
- Phiên này người dùng yêu cầu review Git thủ công. Giữ mọi sửa đổi ngoài index, cùng 162 lượt xóa artifact có sẵn. [Báo cáo gameplay](docs/reconstruction/GAMEPLAY_FIXES_20261207.md)

### Production-first · 2026-12-07

- APK `com.petalliance2.sea` SHA256 `35475aff376475240daffd175fdc09496cb6e32bf950f7a26d221ba0e9f9a707` đã cold login và vào World Scene trên bản `9a968c8`. Launcher chính phục vụ `monster2_db` role `monster2`, HTTP/TCP PID `149160/149161`.
- Lần đầu kiểm tra HTTP từ chối kết nối. Log lần chạy cũ ghi HTTP bị kill, mã thoát 137. Waydroid chưa có IP. Khởi động launcher và restart session Waydroid để cấp lại IP đã khôi phục HTTP discovery, TCP và đăng nhập. Không chỉnh giao thức hoặc APK.
- Đã bỏ các profile launcher thay thế và sao lưu, dọn năm database cũ. `monster2_restore_verify_20261118` còn giữ vì chưa đủ quyền dump bảng. 124 test qua, 59 ca fixture cũ được bỏ qua. [Báo cáo launcher](docs/reconstruction/LAUNCHER_PARITY_REPORT.md)
- Từ đây dùng Human Playtest trên launcher chính. Điểm tiếp tục của tuyến QA là Depot 30 Normal sau Dark Eye 29. [Checkpoint](docs/reconstruction/EXECUTION_CHECKPOINT.md)

### Lô Adventure Normal 24–28 · 2026-12-06

- Waydroid production đã xác minh The Tower 24, Wastland 25, Cold Forest 26, Battlefield 27 và Congress 28. Cả năm có mask 15, thưởng đúng cấu hình, quest đã nộp và giữ tiến trình sau restart/cold relogin. Tổng bản ghi `PRODUCTION_WAYDROID_VERIFIED` trong đồ thị là 19. World 3 tăng 9 → 24 sao.
- Launcher chính nạp mã `f65f181` trên `monster2_db` role `monster2`, HTTP/TCP PID `90479/90480`. APK Waydroid SHA256 `35475aff376475240daffd175fdc09496cb6e32bf950f7a26d221ba0e9f9a707`. 182 test qua. Bản cập nhật gồm checkpoint và báo cáo nghiệm thu. Giữ 162 lượt xóa artifact ngoài commit.
- Dark Eye 29 Normal đã mở qua quest `2045`. Lô kế tiếp theo đồ thị là 29–33 Normal. [Checkpoint](docs/reconstruction/EXECUTION_CHECKPOINT.md)

### Adventure 18–23 · 2026-12-06

- Official launcher chạy commit `ad7b928`, HTTP/TCP PID `19611/19612`, `monster2_db` role `monster2`. APK Waydroid SHA256 `35475aff376475240daffd175fdc09496cb6e32bf950f7a26d221ba0e9f9a707`.
- Sửa `45/35`: xác thực gói vị trí World Map theo node trong catalog và lưu vào phiên. Route 31–37 dùng ACK code 0. Bộ test PostgreSQL 182 ca và hai Lua harness qua. Audit kiểm tra 318 portal trong 290 Adventure, không thấy portal ngoài lưới.
- QA đã clear Last Ditch 18 (hai sao), Horror Base 19, Reception 21, Gym 22 và Icy Square 23 (ba sao mỗi map). World 2 giữ claim 9/18 và tăng 18 → 23. World 3 đạt 9 sao. Cold relogin xác minh cả năm lượt clear. Quest `2036` đã mở The Tower 24. Quota 6% ở mốc nghiệm thu cuối. Phiên sau bắt đầu từ The Tower Normal. [Checkpoint](docs/reconstruction/EXECUTION_CHECKPOINT.md)

### Adventure stars và Exploration · 2026-12-05

- `f341cbc` chạy qua launcher chính tại canonical root, `monster2_db` role `monster2`, HTTP/TCP PID `45757/45758`. APK cài khớp manifest `35475aff376475240daffd175fdc09496cb6e32bf950f7a26d221ba0e9f9a707`. Giữ APK cũ, backup và ảnh ở thư mục state riêng. Backup restore thử thành công. Không có migration hoặc sửa lịch sử.
- Production Waydroid xác minh Temple ba sao và ba vương miện, replay Observatory từ mask `9 → 15`. World 2 tăng `16 → 18`, nhận mốc `9/18`, Bag và ví khớp DB. Sweep lặp và cold relogin giữ tổng 18 và trạng thái đã nhận. QA test xác minh cả `9/18/27` và ca một/hai/ba sao. 180 Python test và hai Lua harness qua. [Báo cáo](docs/reconstruction/ADVENTURE_STAR_AND_EXPLORATION_REWARDS.md)
- Mốc kế tiếp khi được giao là Last Ditch 18. Dùng QA, tiếp quest `20028` và ghi riêng bằng chứng mở Horror Base theo dữ liệu World 2. [Checkpoint](docs/reconstruction/EXECUTION_CHECKPOINT.md)

### Adventure crowns · 2026-12-04

- Temple QA lưu mask `15`. Lua gốc đếm 3 vương miện và 1 sao World Map vì hai màn hình lần lượt dùng bit mục tiêu và bit clear từng độ khó. Overlay mới đổi biểu tượng node sang tối đa ba vương miện theo độ khó tốt nhất. APK unsigned và Lua regression đã qua. Chưa cài Waydroid, triển khai hoặc sửa bản ghi.
- Quota App Server 13% đầu lượt và 5% tại mốc bàn giao. Phiên sau ký overlay và nghiệm thu Temple trên Waydroid QA trước khi mở rộng mô hình tổng Exploration và claim `378/377`. [Báo cáo](docs/reconstruction/ADVENTURE_STAR_AND_EXPLORATION_REWARDS.md)

### Adventure QA · 2026-12-04

- Khôi phục Waydroid và ADB. APK chính khớp SHA256 trong manifest. Launcher `test` đăng nhập được với alias Android QA trên `monster2_test_db`. Launcher chính dùng `monster2_db`, role `monster2`, revision runtime `9861aed`, HTTP/TCP PID `31943/31944`.
- APK chính chạy Route 25–26 bằng tài khoản QA, bắt Cottail và mở Temple 17 qua quest `2025`. Temple đạt `PRODUCTION_WAYDROID_VERIFIED` với ba vương miện, phần thưởng và quest `20027` giữ sau cold relogin. Qua Route 27–29, quest `2028` đã mở Last Ditch 18. [Checkpoint](docs/reconstruction/EXECUTION_CHECKPOINT.md)
- Quota App Server còn 15% ở mốc mở Last Ditch. Việc tiếp theo là vào Last Ditch bằng tài khoản QA hiện có và chơi quest `20028`. Thu snapshot chỉ đọc bằng [adventure_playtest.py](tools/adventure_playtest.py) và ghi vào [tiến độ từng map](docs/reconstruction/ADVENTURE_AUTOPLAY_PROGRESS.json).

### HANDOFF_ONLY · 2026-12-03 22:39 ICT

- Quota 5 giờ từ App Server còn 4%. `20018/20019` chưa kích hoạt và chưa nghiệm thu Waydroid. Bản kiểm kê ở `2bd1c6e`. Chỉ bàn giao Git và tài liệu. 162 lượt xóa artifact cục bộ nằm ngoài commit.
- Kiểm tra cú pháp launcher và `doctor` qua tại `2bd1c6e`. Doctor xác nhận `monster2_db`, role `monster2` và hash APK tham chiếu khớp manifest. Không restart, sửa APK hoặc ghi production.
- Phiên sau khôi phục ADB, lấy hash APK cài rồi kiểm tra tên và avatar `184` trên tài khoản QA qua `server/run_all.sh test` với `monster2_test_db`. [Checkpoint](docs/reconstruction/EXECUTION_CHECKPOINT.md)

### Pet đỏ · 2026-12-03 22:27 ICT

- Canonical `main`, baseline code `07d9825`. Kiểm kê 52 ID đỏ qua hai nguồn, 46 ở registry đích và 43 trong Supreme. `184` có tên TW và qua kiểm tra tĩnh kỹ năng/asset, nhưng bộ lọc EN hiện tại loại khỏi pool. `20018/20019` có asset và ID dependency kỹ năng, vẫn thiếu template đích. 0 kích hoạt, 0 thêm vào Gacha. [Đối chiếu ID](docs/reconstruction/MOBILE_ASSET_COMPATIBILITY.md)
- Bash syntax và `./server/run_all.sh doctor` qua, doctor xác nhận `monster2_db` với role `monster2`. Live HTTP/TCP vẫn ở PID `13404/13405`, revision gần nhất ghi nhận `4b22d25`. Không restart, đổi launcher hoặc sửa DB. ADB rỗng và Waydroid container `FROZEN`. APK cài và nghiệm thu gameplay chưa kiểm tra được trong lượt này.
- Quota 5 giờ từ App Server 7% đầu lượt, 5% trước bàn giao. Commit lượt này chỉ gồm tài liệu tại canonical root. Giữ 162 lượt xóa artifact có sẵn ngoài commit. Không push. Việc đầu tiên phiên sau là khôi phục ADB, lấy hash APK cài và kiểm tra avatar/tên `184` trên tài khoản QA với `server/run_all.sh test` và `monster2_test_db`. [Checkpoint](docs/reconstruction/EXECUTION_CHECKPOINT.md)

### Pet audit · 2026-12-03 22:17 ICT

- So sánh 252 template canonical với 257 template trong nguồn đối chiếu. Các ID `20018–20022` có portrait và bộ Spine trùng byte với APK tham chiếu nhưng thiếu template đích và tên EN. `20020–20022` còn thiếu dependency kỹ năng. Giữ nguyên Gacha và tutorial, 0 Pet mới được kích hoạt. [Bảng đối chiếu](docs/reconstruction/MOBILE_ASSET_COMPATIBILITY.md)
- Audit và regression đã vào source chính. 174 test qua với `monster2_test_db`. `doctor` xác minh `monster2_db`. Live vẫn ở `4b22d25`, chưa restart hoặc đổi dữ liệu. ADB báo `No route to host`, nên không có nghiệm thu Waydroid mới.
- `.opencode` đã được ignore ở root và thư mục lồng. Commit `ab36060` bỏ theo dõi 283 file và giữ nguyên nội dung trên ổ đĩa. `QUOTA_STATUS=12%` ở mốc kiểm thử. Bước kế tiếp của Pet là lấy APK hash và template ID của một ca avatar lỗi qua Waydroid QA, rồi đối chiếu lookup với APK đang cài.

### Runtime identity

- Kiểm tra ngày 2026-12-03 lúc 21:53 ICT tại `/home/quagmihn/Project/monster2_rebuild`. Nhánh `main`, HEAD mã đã kiểm thử `05bd3e2a8579990a1bc6483b749315d1b7ba8034` trước commit bàn giao. Working tree có 162 lượt xóa artifact cục bộ từ trước, nằm ngoài các commit này.
- Launcher `server/run_all.sh`. Profile production thực tế là `local`, phục vụ `monster2_db` với role `monster2` tại HTTP `192.168.240.1:8080` (PID 13404) và TCP `192.168.240.1:5568` (PID 13405). Cả hai process lấy mã từ `server/`, đang chạy revision `4b22d25913549bf16a35b1e9faad837588cfa847`.
- Doctor xác nhận APK tham chiếu `com.petalliance2.sea` v7 có SHA256 `174dbd6b96e5f98ac9951c0105f1898e6837ebc60b45e1417f049eb3e11f7ddd`. APK cài trên Waydroid khớp trong lần nghiệm thu trước. Phiên này ADB báo `No route to host` nên chưa đo lại APK trên thiết bị.

### Completed work

- **Chặn settlement Arena chưa xác minh** (`05bd3e2`). `server/handlers/arena.py` trước đó gọi `Reader.vector_strings()` không tồn tại ở request 699. Nhánh trả điểm cũng thiếu kết quả trận được server xác minh. Handler hiện từ chối 699 bằng ACK 683/code 1, và chỉ mở snapshot 517 trong profile `test` có cờ `LOCAL_ARENA_REPLAY_PROBE=1`. `server/game_socket.py` bỏ trạng thái trận tạm không còn được dùng. Lobby và Arena Shop giữ nguyên.
- **Kiểm thử:** `server/tests/test_system_milestone.py` tái hiện `AttributeError` trước bản sửa. Sau sửa, cả 173 test qua với `monster2_test_db`. TCP qua launcher `test` xác minh lobby, snapshot QA, hai lần từ chối 699, phiên vẫn dùng được và điểm giữ nguyên. Waydroid và production chưa nghiệm thu bản sửa này.

### Incomplete work

| Tính năng | Trạng thái, blocker và bước kế tiếp |
| --- | --- |
| Arena | Lobby và shop đã có. Thiếu kết quả trận có thẩm quyền và replay/history tương thích. Lỗi `AttributeError` của 699 đã có regression qua. Còn thiếu ca nhấn Challenge trên Waydroid QA. Xem `server/handlers/arena.py`, `server/arena_shop.py` và [Arena runtime](docs/reconstruction/ARENA_FULL_RUNTIME.md). |
| Team Battle | Đã nhận diện luồng `TeamCopyInfo`/`TeamSend`. Thiếu handler đã xác minh cho đội, trạng thái sẵn sàng, trận và phần thưởng. Chưa có test runtime mới. Sau Arena, kiểm kê hợp đồng đã biết và giữ riêng với PvE. Xem [Team Battle](docs/reconstruction/TEAM_BATTLE_ACCEPTANCE.md) và protocol registry. |
| Laboratory | Chưa có mapping handler được xác minh và chưa có test runtime. Chờ căn cứ về khởi tạo, hành động, tài nguyên và kết quả. Xem [Laboratory](docs/reconstruction/LABORATORY_ACCEPTANCE.md). |
| Seven-day | Quà và mua kim cương ngày 1 đã qua Waydroid QA, còn production mới xác minh hết hạn. Phiên này chưa có nhân vật QA production đủ điều kiện. Ca tiếp theo dùng nhân vật QA đủ hạn tự nhiên và kiểm tra lại sau cold relogin. Xem `server/handlers/events.py`, `server/db/database.py` và [Seven-day](docs/reconstruction/SEVEN_DAY_COMPLETE_ACCEPTANCE.md). |

### Quota, deployment và Git

- `QUOTA_STATUS=41%` lúc 21:53 ICT theo cửa sổ 5 giờ của App Server, giảm từ 46% lúc bắt đầu. Không vào `HANDOFF_ONLY`. Chốt sau một milestone. Hoãn nghiệm thu UI do ADB. Team Battle, Laboratory, Seven-day production và mở rộng Adventure nằm ngoài thay đổi phiên này.
- Bản sửa đã tích hợp vào canonical `main`. Launcher và `doctor` qua kiểm tra. Launcher `test` thực sự nạp bản sửa trên `monster2_test_db` và đã dừng sau smoke test. Production giữ revision trước, chưa restart hoặc đổi schema. Không có migration cần áp dụng cho bản vá này.
- Remote `origin/main` vẫn tại `62d2d7ffd319936202827cec26fa9eb79d338ee5`, đã xác minh qua GitHub Git. Commit guard và commit bàn giao được giữ cục bộ. Phiên này không thực hiện push. Không có xung đột Git hay lỗi xác thực mới.

### Next task

Tiếp nhận báo lỗi từ Human Playtest qua launcher chính. Lấy thời điểm, màn hình và thao tác để đối chiếu log của cùng phiên. Điểm tiếp tục của tuyến QA cũ là Depot 30 Normal.
