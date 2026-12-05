# Sao Adventure và thưởng Exploration

## Temple và định dạng mask

PostgreSQL ghi `star_mask=15` và `completion_star=15` cho Temple Normal 17 của nhân vật QA. Trong Lua của APK đang dùng, `AdvStarMgr.getStarNumByID(17)` trả 3 còn `getWorldMapStarNum(17)` trả 1 nếu chỉ Normal đã clear. Đã tái hiện cả hai kết quả bằng chính module trong APK.

| Bit | Giá trị | Nghĩa |
| --- | ---: | --- |
| 0 | 1 | Mục tiêu cấu hình thứ nhất |
| 1 | 2 | Mục tiêu cấu hình thứ hai |
| 2 | 4 | Mục tiêu cấu hình thứ ba |
| 3 | 8 | Adventure đã clear |

Client gửi mask theo WORD trong `3082`. Notification `1749` mang mask trong trường JSON `star` theo từng `advID`. Các độ khó dùng cùng mask và ID cách nhau `10000`. Temple yêu cầu thu vàng, thắng Trainer và thu rương theo cấu hình của nó. Bit clear không tính vào số vương miện. DB hiện giữ hợp các bit đã kiếm trên những lượt clear.

## Quy tắc local

- Một node Adventure hiển thị nhiều nhất ba sao, theo số bit mục tiêu cao nhất trong các độ khó cấu hình của node. Quest, Team và phần thưởng riêng theo độ khó vẫn dùng cách tính clear cũ.
- Exploration cộng số bit mục tiêu đã lưu theo từng Adventure ID thuộc các node stage loại 2 trong world. Normal, Elite và Hero tính riêng khi có trong cấu hình. Bit clear `8` xác nhận clear, đóng góp 0 sao. Các lần chơi lại hoặc sweep dùng cùng bản ghi nên chỉ đóng góp số bit đã kiếm. Server tính tổng từ PostgreSQL, gửi `exploration_stars_<world>` qua `770/747` và `473` sau clear. APK dùng tổng do server gửi.
- Catalog trong APK tham chiếu và catalog server khớp SHA256 `29c47a80cf345f222d2b3dfa05fa770ceb10bb2fd87e35d0a44c01dbfaa0677c`. Có **27 mốc trên 9 world**. Đính chính con số 30 trước đây. Route config có 10 world, World 10 không có dòng thưởng mốc. World 2 dùng ID `4/5/6` với ngưỡng `9/18/27`.
- `378/377` nhận ID mốc, dùng world và phần thưởng từ `MapStarAward.dat` và `AwardElementInfo`. Giao dịch khóa bản ghi nhân vật, kiểm tra tổng sao, cấp quà và lưu `msa_<ID>` cùng lúc. `383/381` đọc các ID đã nhận. APK đọc marker qua `770/747` và cập nhật qua `473`. Server gửi thông báo Bag và ví trước ACK thưởng. Marker lịch sử dạng `true`, `1` hoặc `"1"` chặn nhận lại.

## QA, audit và triển khai

- Trên alias QA trỏ `monster2_test_db`, fixture có đúng 27 sao World 2. Waydroid bấm và nhận đủ cả ba mốc. PostgreSQL ghi `msa_4/5/6=1`, kim cương `740 → 775`, vật phẩm `2 +5, 154 +10, 9987 +5, 10001 +60, 10002 +20, 38049 +10`. Đã mở Bag. Cold relogin giữ số dư và ba rương ở trạng thái đã nhận. Fixture sau đó phân phối lại sao để nghiệm thu Watchtower một sao và Observatory hai sao với tổng giữ 27.
- Chạy 180 Python test với `monster2_test_db`, gồm kiểm tra 27 mốc, từ chối sai world/thiếu sao/ID lạ, race hai claim, hồi phục trạng thái và sweep. Hai Lua harness chạy trên module trích từ APK đã ký.
- `tools/audit_exploration_progress.py` chỉ đọc. Báo mask hiện tại, quan hệ world, tổng cách cũ/mới, claim và mục tiêu có receipt thuộc cùng thời gian của lượt clear lưu gần nhất. Audit bốn nhân vật production thấy 27 bản ghi trên 16 Adventure ID. Ba bản ghi còn receipt đối chiếu theo đúng lượt. Không có đề xuất thay mask và không sửa lịch sử. Test với fixture chứng minh công cụ đề xuất bổ sung đúng bit có receipt và giữ nguyên database.
- Sao lưu `monster2_db` và restore thành công vào PostgreSQL cô lập, xác minh 5 nhân vật, 27 clear và 173 quest. APK cũ SHA256 `174dbd6b96e5f98ac9951c0105f1898e6837ebc60b45e1417f049eb3e11f7ddd` được lưu để rollback. APK mới SHA256 `35475aff376475240daffd175fdc09496cb6e32bf950f7a26d221ba0e9f9a707` có cùng chứng thư và cài bằng `adb install -r`. Kiểm tra ZIP xác nhận hai module Lua đổi.
- Production được khởi động qua launcher chính ở `f341cbc`, database `monster2_db`, role `monster2`, HTTP/TCP PID `45757/45758`. `doctor` xác nhận hash APK. Ảnh, backup, log QA và bản ký để ngoài Git tại `~/.local/state/monster2/adventure-stars-20261205/`.

## Acceptance trên server chính

| Bước | Bằng chứng cùng phiên |
| --- | --- |
| Temple 17 | World Map hiện ba sao từ mask `15`. Menu Adventure hiện ba vương miện. |
| Observatory 14 | Bắt đầu từ mask `9`. Lượt chơi lại qua hai tầng, hạ hai Trainer, dùng kỹ năng dọn bụi, mở đường bằng công tắc, nhặt đủ bốn vàng và qua cổng. `3082/2995` code 0, lưu mask `15` và cấp 90 EXP, 10 vàng, item `10003` và `154` mỗi loại một. |
| Tổng Exploration | World 2 hiện `16/18` và `16/27` khi login bản mới. Sau clear hiện `18/18` và `18/27` trong cùng phiên. |
| Claim thật | ID 4 và 5 trả `377` code 0. Kim cương `20609 → 20624`. Sau hai claim, Bag hiển thị 3 Gacha Ticket, 24 Exp Potion(S) và 10 Pet Ball. PostgreSQL khớp số lượng, cộng thêm 10 Milchick Cookie. Mốc 27 còn thiếu 9 sao trên nhân vật QA production. |
| Sweep lặp | Hai lần sweep Observatory trả `1741` code 0. Tổng giữ 18, mask giữ 15, ID 4 và 5 đã nhận. |
| Cold relogin | World 2 giữ 18 sao, hai rương đã nhận vẫn xám, Observatory và Temple vẫn hiện ba sao. Ví giữ 20624 kim cương. Mốc 27 được kiểm chứng nhận quà trên QA test, còn khóa trên production ở 18 sao. |

Catalog Adventure có 290 dòng và 289 Adventure/độ khó liên kết tới các node đủ điều kiện. Thành phần chính ở [adventure_exploration.py](../../server/adventure_exploration.py), [database.py](../../server/db/database.py), [map.py](../../server/handlers/map.py), [player.py](../../server/handlers/player.py), [game_socket.py](../../server/game_socket.py) và [launcher_preflight.py](../../server/launcher_preflight.py). Build dùng [build_runtime_client.py](../../tools/build_runtime_client.py) và [build_client_patch.py](../../tools/build_client_patch.py). Bản ghi tài nguyên nằm trong [runtime_client.json](../../server/config/runtime_client.json).

Khi nghiệm thu trên máy khác, build bằng `tools/build_runtime_client.py --adventure-exploration-overlay` từ APK baseline có quyền sử dụng. Ký với signer cục bộ phù hợp rồi chạy `./server/run_all.sh doctor` để đối chiếu bản dành cho launcher. Bản APK, dữ liệu production và khóa ký lưu ngoài Git.
