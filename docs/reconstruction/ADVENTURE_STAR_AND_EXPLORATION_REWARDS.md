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

## Bản vá hiển thị

`tools/build_runtime_client.py --adventure-crown-overlay` đổi đúng module World Map trong APK đầu vào. Mỗi node dùng khung ba sao và hiện số vương miện cao nhất trong các độ khó đã cấu hình của node. Không cộng dồn nhiều độ khó lên cùng biểu tượng. Các hàm đếm clear theo độ khó mà phần nhiệm vụ, phần thưởng riêng trên node và Team sử dụng vẫn dùng quy tắc hiện tại.

Đã build APK unsigned từ APK tham chiếu. Kiểm tra ZIP xác nhận chỉ một module nội dung thay đổi. Lua harness chạy module đã build với mask một, hai và ba vương miện, nhiều độ khó và refresh về không. `bash -n server/run_all.sh`, `doctor` và `git diff --check` qua. APK đã build chưa ký hoặc cài. Ảnh Waydroid baseline `temple-cold-relogin.png` từ phiên trước có tại `~/.local/state/monster2/adventure-20261204/`.

## Exploration và lịch sử

- World Map Exploration gọi `TeamInfo.getLockInfo`, tính số độ khó clear trong world hiện tại. World 2 từng hiển thị `6/9` sau khi clear Temple. Overlay hiển thị node chưa đổi bộ đếm Exploration, nên chưa có số đo sau triển khai.
- Đã đọc 30 mốc `MapStarAward.dat` thuộc 10 world. World 2 dùng ID `4/5/6` cho ngưỡng `9/18/27`, mỗi mốc có vector ID phần thưởng và số lượng riêng.
- Claim dùng `378/377`. World Map đọc trạng thái đã claim qua key `msa_<ID>` trong `770/747`. Client cũng định nghĩa `383/381` cho danh sách đã nhận. Backend hiện chưa có handler riêng cho `378` hoặc `383`. Phiên này chưa có claim qua APK.
- Audit PostgreSQL chỉ đọc thấy 27 bản ghi clear thuộc 16 Adventure ID. Temple lưu đúng mask. Chưa đối chiếu đủ receipt để xác định số bản ghi lịch sử cần sửa. **0 bản ghi được sửa**, chưa chạy dry-run repair hoặc migration.

## Tiếp tục

Ký bản overlay bằng signer cục bộ đã được phê duyệt, giữ APK rollback và nghiệm thu Temple trên Waydroid QA. Sau đó chốt quy tắc tổng Exploration, dùng cùng phép tính ở client và server, xác minh mapping reward và triển khai claim atomic theo ID mốc. Chỉ kiểm tra hoặc hiệu chỉnh dữ liệu production sau khi QA và sao lưu/restore thử thành công.
