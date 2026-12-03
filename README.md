# Pet Alliance 2 — Local Server Reconstruction

## 1. Giới thiệu

Monster2 là dự án phục dựng server cục bộ cho Pet Alliance 2. Server Python dùng dữ liệu cấu hình trích xuất và giao thức mà client Android sử dụng để phục vụ đăng nhập, lưu tiến trình và các vòng chơi đã được triển khai. Phạm vi được xác minh theo từng tính năng và từng môi trường. Đây là dự án độc lập dành cho môi trường riêng.

## 2. Kiến trúc

```mermaid
flowchart LR
    A[APK Android · Cocos2d-x / Lua · Waydroid]
    A -->|HTTP 8080| H[HTTP Gateway]
    A -->|TCP 5568| G[TCP Game Server]
    H --> P[(PostgreSQL)]
    G --> P
    C[Catalog JSON · cấu hình và Lua đã trích xuất] --> G
```

`server/run_all.sh` kiểm tra cấu hình rồi quản lý hai process Python `asyncio`. HTTP Gateway cung cấp thông tin phiên bản, danh sách world và nhân vật. TCP Game Server giữ session, điều phối handler và gửi ACK hoặc thông báo cập nhật. PostgreSQL lưu tài khoản, liên kết thiết bị, tài sản và tiến trình. Waydroid chạy client thật để kiểm tra các luồng UI.

## 3. Cấu trúc thư mục

| Thư mục | Nội dung |
| --- | --- |
| [`server/`](server/) | Launcher, preflight, gateway, gameplay handlers, catalog JSON, schema, công cụ QA và test. |
| [`tools/`](tools/) | Kiểm kê dữ liệu, đối chiếu tài nguyên, kiểm tra catalog và công cụ chuẩn bị client cục bộ. |
| [`apk_raw/`](apk_raw/) | Bản trích xuất tham chiếu của APK cùng Lua, asset và cấu trúc Android. |
| [`apk_extracted/`](apk_extracted/) | Nguồn cấu hình runtime hiện tại, gồm `assets/res/Config` và tệp phiên bản. |
| [`decoded_lua/`](decoded_lua/) | Lua dùng để xác định cấu trúc dữ liệu, giao thức và hành vi client. |
| [`docs/`](docs/) | Kiến trúc, protocol registry, phạm vi gameplay, checklist và quyết định triển khai. |
| [`artifacts/`](artifacts/) | Bằng chứng nghiệm thu và dữ liệu đối chiếu. Một số bằng chứng chỉ lưu riêng trên máy kiểm thử. |
| `dist/` | APK đã chuẩn bị, dữ liệu cài đặt cục bộ và đầu ra build. Thư mục này được Git bỏ qua. |

## 4. Các hệ thống gameplay

- **Tiến trình** — Pet, Pet Evolution, Super Evolution, Train, Relation, trang bị, thời trang và Inventory.
- **Chiến đấu** — PvE thường, trainer, wild, Adventure, Quest, Arena và Team Battle ở các mức hỗ trợ khác nhau.
- **Kinh tế và hoạt động** — Gacha, Market, VIP, Recharge, M-PASS, Seven-day và các nhóm phần thưởng Events.
- **Các chế độ còn thiếu** — Team Battle và Laboratory được theo dõi riêng. Arena đã có lobby và shop, còn thiếu nghiệm thu đầy đủ cho trận đấu và lịch sử.

## 5. Ma trận nghiệm thu

**Waydroid production** là ca đã chạy qua launcher chính thức với `monster2_db`. **Waydroid QA** là ca chạy bằng client thật trên `monster2_test_db`. **Backend** chỉ xác nhận cấu hình, giao thức hoặc giao dịch trong phạm vi test đã ghi. **Đang phát triển** hoặc **Chưa hỗ trợ** cho biết luồng tương ứng chưa đủ nghiệm thu. Các trạng thái áp dụng cho ca được nêu trong bảng.

| Hệ thống | Mức xác minh và phạm vi |
| --- | --- |
| Pet | **Waydroid production và QA** cho các ca đọc/lưu đội hình, cấp Pet, cho ăn và kiểm tra trạng thái sau đăng nhập. [Đội hình](docs/reconstruction/FORMATION_BATTLE_TRACE.md) · [EXP và cấp độ](docs/reconstruction/PET_EVOLUTION_LEVEL70.md) |
| Gacha | **Waydroid QA** cho các lượt quay đã ghi nhận trên ba pool cục bộ và lượt có hướng dẫn. Bảng trọng số cục bộ được quản lý riêng. [Phạm vi Gacha](docs/reconstruction/PET_GACHA_CONTENT_COVERAGE.md) |
| Battle | **Waydroid production và QA** cho các ca PvE, trainer, wild và bắt Pet đã ghi nhận. [Thiết lập trận và nhóm đối thủ](docs/reconstruction/BATTLE_GROUP_MATRIX.md) · [Bắt Pet](docs/reconstruction/WILD_CAPTURE_ACCEPTANCE.md) |
| Adventure | **Waydroid production** cho chuỗi Normal Jungle–Stonehenge và các ca pickup/Sweep đã chạy. Các stage khác có mức bao phủ riêng theo biến thể. [Phạm vi cấu hình](docs/reconstruction/ADVENTURE_BATCH_COVERAGE.md) · [Checkpoint gameplay](opencode_report.md) |
| Quest | **Waydroid production và QA** cho một số tuyến tutorial, quest bản đồ và nhận thưởng. Các nhóm `objective` và `reward` khác có phạm vi riêng. [Quest graph](docs/reconstruction/QUEST_GRAPH.md) |
| Market | **Waydroid production và QA** cho các giao dịch đại diện. Catalog Market, Mall và VIP Shop được cấu hình riêng. [Market catalog](docs/reconstruction/MARKET_CATALOG_COMPLETE.md) |
| Inventory | **Waydroid QA** cho các ca mở túi, dùng potion, bạc và voucher. **Backend** cho các loại hộp/phần thưởng đã liệt kê trong audit. [Item actions](docs/reconstruction/ITEM_ACTION_AUDIT.md) · [Giới hạn lưu trữ](docs/reconstruction/UNLIMITED_STORAGE_VALIDATION.md) |
| VIP | **Waydroid QA** cho hiển thị VIP 20, nhận thưởng và kiểm tra sau đăng nhập. Chính sách bỏ giới hạn VIP Shop áp dụng cho profile riêng đã cấu hình. [VIP 20](docs/reconstruction/VIP20_ACCEPTANCE.md) · [VIP Shop](docs/reconstruction/VIP_SHOP_UNLIMITED.md) |
| Recharge và M-PASS | **Waydroid QA** cho các gói kim cương và thẻ đã ghi nhận. Sổ giao dịch và trạng thái thẻ được lưu trong PostgreSQL. [Phạm vi gói](docs/reconstruction/RECHARGE_ALL_PACKAGES.md) |
| Events và Seven-day | **Waydroid QA** cho quà và gói ngày 1. **Backend** cho quà miễn phí và gói kim cương của cả bảy ngày, thời hạn và chống cấp trùng. **Waydroid production** riêng cho trạng thái hết hạn. [Seven-day](docs/reconstruction/SEVEN_DAY_COMPLETE_ACCEPTANCE.md) · [Events](docs/reconstruction/EVENT_COVERAGE.md) |
| Team Battle | **Chưa hỗ trợ đầy đủ**. Đã nhận diện luồng riêng trong Lua. Chưa có nghiệm thu ghép đội, chiến đấu và nhận thưởng. [Team Battle](docs/reconstruction/TEAM_BATTLE_ACCEPTANCE.md) |
| Arena và Arena Shop | **Waydroid** có bằng chứng trước đây cho lobby và mua một số mặt hàng. **Đang phát triển** với combat, quyết toán có thẩm quyền và replay/lịch sử. [Arena](docs/reconstruction/ARENA_FULL_RUNTIME.md) · [Arena Shop](docs/reconstruction/ARENA_SHOP_ACCEPTANCE.md) |
| Laboratory | **Chưa hỗ trợ**. Chưa có mapping handler đã xác minh hoặc nghiệm thu trên client. [Laboratory](docs/reconstruction/LABORATORY_ACCEPTANCE.md) |
| Equipment | **Backend một phần**. Đã lập danh mục, một số thao tác có handler. Quyền sở hữu, slot và vòng đời trang bị chưa được nghiệm thu đầy đủ. [Phạm vi dữ liệu](docs/reconstruction/CONTENT_COVERAGE.md) |
| Fashion | **Waydroid** cho ca đại diện đổi voucher, mặc và kiểm tra lại sau đăng nhập. [Fashion](docs/reconstruction/FASHION_ACCEPTANCE.md) |
| Pet Evolution / Super Evolution | **Backend** cho Evolution thường và các ràng buộc đã kiểm thử. **Waydroid production và QA** cho Super Evolution Katty và Pisces theo profile cục bộ. [Evolution](docs/reconstruction/PET_EVOLUTION_LEVEL70.md) · [Super Evolution](docs/reconstruction/SUPER_EVOLUTION_ACCEPTANCE.md) |
| Train / Relation | **Waydroid QA** cho ca Train HP, gắn helper và kiểm tra Relation sau đăng nhập. Reset, overflow và hiệu ứng chiến đấu có phạm vi kiểm thử riêng. [Train](docs/reconstruction/PET_TRAIN_SYSTEM.md) · [Relation](docs/reconstruction/PET_RELATION_SYSTEM.md) |

## 6. Giao thức và kết nối

- HTTP mặc định `8080`. `/mxmevoListWorld?channel=android` trả danh sách world và địa chỉ game. `/patch/version.xml` phục vụ thông tin patch. Các endpoint phụ có thể chỉ trả dữ liệu tương thích cục bộ. [HTTP Gateway](server/http_gateway.py)
- TCP mặc định `5568`. Frame có độ dài tổng `u16` little-endian, mã thông điệp `u16` và payload. Request được giải XOR trong lớp đọc frame. Payload dùng số nguyên, chuỗi UTF-8 kết thúc bằng NUL, vector và một số chuỗi JSON. XOR chỉ phục vụ tương thích giao thức. [Protocol Python](server/protocol.py)
- Serializer và bộ đọc ACK phía client nằm trong `decoded_lua/assets/src/Net/Proto/` và `Net/Send/`. Server ánh xạ mã qua `CMD` và `dispatch()` rồi gọi handler tương ứng. Khi thêm kiểm thử, đối chiếu cấu trúc payload và thứ tự ACK/notification. [TCP dispatch](server/game_socket.py) · [Handlers](server/handlers/) · [Protocol registry](docs/reconstruction/PROTOCOL_REGISTRY.md)

## 7. Yêu cầu hệ thống

- Môi trường đã kiểm tra dùng Arch Linux, Python 3.14, PostgreSQL 18 và Waydroid chạy trên Wayland. Phiên bản trên là môi trường đã kiểm tra, chưa phải ma trận tương thích cho các hệ điều hành khác.
- Server cần Python, Git, Bash, `ip` và `ss` từ `iproute2`. Dependency Python của server là `asyncpg>=0.29,<1`. [requirements.txt](server/requirements.txt)
- Kiểm thử đầy đủ cần PostgreSQL, lệnh `lua`, công cụ kiểm tra APK `aapt` và các APK fixture tương ứng trong `dist/`. Kiểm tra client dùng `adb` và `apksigner` từ Android SDK.

## 8. Cài đặt

Từ thư mục gốc dự án, tạo môi trường Python riêng.

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -r server/requirements.txt
```

Cài PostgreSQL và khởi tạo cluster theo cách quản trị của máy nếu đây là máy mới. `setup_db.sh` tạo database nếu chưa tồn tại và thiết lập mật khẩu cho role được chỉ định. Chỉ dùng các lệnh thiết lập này khi cần tạo môi trường mới hoặc chủ động đổi mật khẩu role.

```bash
sudo systemctl enable --now postgresql
DB_ROLE=monster2 DB_NAME=monster2_db ./server/db/setup_db.sh
DB_ROLE=monster2_test DB_NAME=monster2_test_db ./server/db/setup_db.sh
```

Launcher mặc định dùng Unix socket `/run/postgresql` và role `monster2`. Để đổi kết nối của profile chính, tạo `server/.env.production` với quyền `0600`, ví dụ `DATABASE_URL='postgresql://monster2@127.0.0.1/monster2_db'`. Cung cấp mật khẩu ngoài Git bằng cơ chế xác thực cục bộ hoặc `.pgpass` quyền `0600`. Profile `local` đọc preset trước rồi đọc file này. Biến `PYTHON_BIN` cho phép chỉ định Python khác khi không dùng shell đã kích hoạt virtualenv.

Trên máy đã thiết lập Waydroid, khởi động `waydroid-container`, mở session Wayland và kiểm tra bằng `waydroid status`, `adb devices`. Chuẩn bị bản APK tương thích mà bạn được quyền sử dụng, với cả địa chỉ HTTP và TCP trỏ về host của Waydroid. Bridge tham chiếu dùng `192.168.240.1`. Chọn bản theo [manifest APK runtime](server/config/runtime_client.json), kiểm tra chữ ký và SHA256 trước khi cài. Nếu cập nhật cùng chữ ký, `adb install -r` giữ dữ liệu ứng dụng. Cấu hình OBB hoặc các fixture riêng theo [hướng dẫn vận hành](server/PLAY.md).

## 9. Chạy server

```bash
./server/run_all.sh doctor
./server/run_all.sh
```

| Profile | Lệnh | Database |
| --- | --- | --- |
| `local` | `./server/run_all.sh` | `monster2_db`, preset riêng và checkout mô phỏng. |
| `test` | `DATABASE_URL=postgresql://monster2_test@127.0.0.1/monster2_test_db ./server/run_all.sh test` | `monster2_test_db`, cần DSN tường minh. Khi chạy song song, chọn cổng riêng và cấu hình client QA tương ứng. |
| `production` | `./server/run_all.sh production` | `monster2_db`, tắt checkout mô phỏng. |
| `play` | `./server/run_all.sh play` | `monster2_play_db` cho môi trường cũ, đọc `server/.env.play`. |

Thêm `doctor` trước tên profile để kiểm tra source, database/role, bind, catalog và APK tham chiếu mà không mở cổng. Kiểm tra bind và địa chỉ được quảng bá nếu client không kết nối. Profile `local` về loopback khi bridge Waydroid chưa có. Lệnh chạy từ chối khi cổng đã bị chiếm. `Ctrl+C` dừng cả HTTP và TCP do launcher khởi động. [Launcher parity](docs/reconstruction/LAUNCHER_PARITY_REPORT.md)

## 10. Kiểm thử

```bash
bash -n server/run_all.sh
# Dùng một role QA đã được cấp quyền trên monster2_test_db
export TEST_DATABASE_URL='postgresql://monster2_test@127.0.0.1/monster2_test_db'
(cd server && python -B -m unittest discover -s tests -v)
```

Unit test kiểm tra parser, catalog, schema gói tin và quy tắc tính năng. Cùng bộ test chạy PostgreSQL integration, TCP có framing, Lua harness và kiểm tra APK. Integration test cần `TEST_DATABASE_URL`, QA có thể dùng ví dụ `postgresql:///monster2_test_db` nếu đã cấu hình peer auth cho role của mình. Test APK cần `dist/monster2_patched.apk` và `dist/monster2_local-guide-runtime.apk` làm fixture cục bộ, tách biệt với APK runtime chính thức. [Bộ test](server/tests/)

Đối với Waydroid, dùng tài khoản QA riêng, chạy launcher đúng profile, thực hiện thao tác trong UI rồi đối chiếu ACK, trạng thái PostgreSQL và kết quả sau cold relogin. Ghi lại commit đang chạy, database/role và SHA256 APK cài trên thiết bị. Lần nghiệm thu gần nhất ghi 173 test qua và phân biệt rõ các ca QA với production. [Checkpoint](docs/reconstruction/EXECUTION_CHECKPOINT.md)

## 11. Quản lý dữ liệu

- [`server/db/schema.sql`](server/db/schema.sql) định nghĩa tài khoản, thiết bị, nhân vật, Pets, kho đồ, quest, Adventure và các sổ giao dịch. Lúc khởi động, hai process dùng khóa giao dịch PostgreSQL khi áp dụng schema có thể chạy lại. Thử migration trên database QA và đối chiếu dữ liệu cần giữ trước khi khởi động production.
- Sao lưu bằng `pg_dump --format=custom --file=<archive> <database>` vào nơi riêng. Khôi phục bằng `pg_restore --exit-on-error --single-transaction --dbname=<database_cô_lập> <archive>`, rồi đối chiếu số dòng và trạng thái quan trọng. Ưu tiên database đích trống trong cluster thử nghiệm. [Bằng chứng phục hồi](docs/reconstruction/LAUNCHER_PARITY_REPORT.md)
- Tạo tài khoản QA bằng `server/admin/copy_legacy_character_test.py`. Công cụ nhận `TEST_DATABASE_URL`, chạy dry run mặc định và hỗ trợ khôi phục liên kết thiết bị QA. Manifest có thể chứa token, nên lưu ngoài Git. [Hướng dẫn fixture](server/PLAY.md#independent-qa-accounts)

## 12. Khôi phục dữ liệu game

Server nạp catalog từ JSON và dữ liệu trích xuất của đúng phiên bản APK. Parser đọc các bảng `.dat` XDat theo khai báo Lua, SQLite như `lang_en.db` cung cấp localization, còn asset và script giúp đối chiếu template với hành vi client. Mỗi nguồn bổ sung cần kiểm tra schema, ID liên kết, phiên bản, hash và ca sử dụng trong client. Chỉ số mục đã đọc và số mục đã chạy có ý nghĩa khác nhau. [Parser và catalog](server/client_config.py) · [Lập danh mục dữ liệu](docs/reconstruction/COMPLETE_CONTENT_REGISTRY.md) · [Tương thích asset](docs/reconstruction/ASSET_COMPATIBILITY.md)

## 13. Thanh toán giả lập

Profile `local` có chế độ recharge mô phỏng trên loopback hoặc bridge Waydroid được preflight chấp nhận. Quyền nhận gói và M-PASS dùng catalog và sổ giao dịch riêng. VIP, ưu đãi mua lặp và các đặc quyền của profile riêng chịu giới hạn đã được cấu hình và kiểm thử. Profile `production` tắt mô phỏng. Server không thực hiện thanh toán thật hoặc gọi hệ thống thanh toán bên ngoài. [Luồng mua](docs/reconstruction/PURCHASE_FLOW_MATRIX.md) · [Ma trận gói](docs/reconstruction/RECHARGE_PACKAGE_MATRIX.md)

## 14. Giới hạn hiện tại

- **Team Battle và Laboratory** còn thiếu các luồng gameplay hoàn chỉnh. **Arena** có lobby và shop. Luồng đấu đầy đủ gồm replay, quyết toán, lịch sử và thưởng cần được xác minh.
- **Seven-day** hỗ trợ 31/111 cấu hình. Cửa sổ tính từ `characters.created_at` và đóng khi đủ bảy ngày. Nghiệm thu production hiện xác nhận trường hợp hết hạn. Ca mua hoặc nhận thành công đã chạy qua Waydroid QA.
- Nhiều quest, nhóm địch, Adventure, hiệu ứng vật phẩm, Equipment và sự kiện mới chỉ được kiểm kê hoặc hỗ trợ một phần. Một số giả lập cục bộ như bảng quay và ưu đãi cửa hàng có quy tắc riêng. [Coverage và giới hạn](docs/reconstruction/CONTENT_COVERAGE.md)

## 15. Tiếp tục phát triển với Codex hoặc OpenCode

Đọc `AGENTS.md`, checkpoint và backlog trước khi chỉnh sửa. Đối chiếu checkout với process đang chạy, xác định handler và dữ liệu liên quan, dùng `monster2_test_db` cho QA và ghi lại căn cứ của từng thay đổi. Với các thao tác giao dịch, kiểm tra trường hợp thiếu điều kiện, yêu cầu lặp, cập nhật UI và trạng thái sau đăng nhập lại. Cập nhật báo cáo với lệnh test và bằng chứng thực tế của đúng phiên bản. [AGENTS.md](AGENTS.md) · [Checkpoint](docs/reconstruction/EXECUTION_CHECKPOINT.md) · [Backlog](docs/reconstruction/IMPLEMENTATION_BACKLOG.md)

## 16. Bảo mật và bản quyền

Chạy trên interface riêng. Bảo vệ DSN có mật khẩu, file `.env`, `.pgpass`, token, fixture QA, dump và khóa ký bằng quyền file phù hợp và lưu ngoài Git. Kiểm tra dữ liệu nhạy cảm trước khi chia sẻ log, ảnh chụp hoặc dữ liệu người chơi. Thông tin từng xuất hiện trong lịch sử Git cần được coi là đã lộ cho người có quyền đọc repository tại thời điểm đó.

Pet Alliance 2, APK, hình ảnh, âm thanh và các tài nguyên trò chơi thuộc các chủ sở hữu tương ứng. Chỉ sử dụng hoặc phân phối tài nguyên khi có quyền phù hợp. Các liên kết trong tài liệu trỏ đến mã và báo cáo kỹ thuật của dự án.

## 17. Roadmap

1. Nghiệm thu lượt nhận và mua Seven-day trên nhân vật QA đủ điều kiện ở production, sau đó phân loại các objective còn thiếu.
2. Xác minh tính toàn vẹn của kết quả Arena, khả năng phát lại và vòng mua hàng bằng điểm kiếm được qua trận đấu.
3. Xác định phạm vi khả thi của Team Battle và Laboratory, ghi rõ điều kiện và tiêu chí nghiệm thu cho từng luồng.
4. Hoàn thiện vòng đời Equipment, các thao tác Inventory còn thiếu và tăng phạm vi kiểm tra Fashion, Quest và Adventure theo backlog.

## 18. Tài liệu kỹ thuật

- [Kiến trúc server](docs/reconstruction/MASTER_ARCHITECTURE.md), [Client system inventory](docs/reconstruction/CLIENT_SYSTEM_INVENTORY.md) và [Protocol registry](docs/reconstruction/PROTOCOL_REGISTRY.md).
- [Launcher parity](docs/reconstruction/LAUNCHER_PARITY_REPORT.md), [nghiệm thu runtime](docs/reconstruction/FINAL_RUNTIME_ACCEPTANCE.md) và [Seven-day acceptance](docs/reconstruction/SEVEN_DAY_COMPLETE_ACCEPTANCE.md).
- [Coverage](docs/reconstruction/CONTENT_COVERAGE.md), [bản đồ Adventure](docs/reconstruction/MAP_GRAPH.md), [checkpoint](docs/reconstruction/EXECUTION_CHECKPOINT.md) và [backlog](docs/reconstruction/IMPLEMENTATION_BACKLOG.md).
- [Báo cáo bàn giao và rà soát repository](docs/reconstruction/REPOSITORY_CLEANUP_REPORT.md).
