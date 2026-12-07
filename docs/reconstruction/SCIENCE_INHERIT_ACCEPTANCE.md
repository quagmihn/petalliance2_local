# Science và Pet Inherit · 2026-12-07

## Technology point exchange

| ID | Nguồn | Hành vi |
| --- | --- | --- |
| 12000 | `ItemInfo.dat`, tên EN `Technology point exchange`, loại 18, `bUse=1` | `DropInfo` 1062 → `RewardInfo` 5075 → `AwardElementInfo` 244, enum 18. Mỗi hộp trừ một đơn vị trong Bag và cộng đúng 100 Science Point. APK có nút mở 1 và 10. Chỉ phát hiện một hộp dùng được dẫn tới loại thưởng này. |
| 9988 | `ItemInfo.dat`, tên EN `Science Point`, loại 3, `bUse=0` | ID hiển thị số dư từ `ScienceInfo.ITEM_ID`. Không tạo stack thưởng 9988. `ConsumeElementInfo` không có mục nào trỏ tới ID hiển thị này. |

Lỗi cũ phát sinh khi resolver từ chối `AwardElementInfo.elementType=18`. Sửa trong `server/reward_config.py` và `server/reward_service.py`. Dùng cùng giao dịch mở hộp và receipt sẵn có để trừ stack và tăng `characters.game_values.sciencepoint`, giới hạn UINT32. Không đổi schema. APK chính luôn gửi token mở hộp trong `targetStr`. Gửi lại cùng token không cộng hoặc trừ lần hai khi kết nối lại, trong thời hạn receipt hiện có. Legacy request không có token không có bảo đảm dedupe.

Bag `516` → thông báo stack `112` → ví `473` có `sciencepoint` → ACK `526` có số lượng còn lại và phần thưởng hiển thị theo ID 9988. `ItemProcess.onGC_UseItem_Ack` dùng `TreeInfoView.showAwards` và `CharInfo` gọi `ScienceInfo.changeSciencePoint` khi nhận ví. Sửa serializer ở `server/handlers/inventory.py` và `server/handlers/economy.py`, không cần sửa APK.

## Các nhánh Laboratory đang có

| Luồng | Nguồn và hợp đồng | Nghiệm thu |
| --- | --- | --- |
| Orders | `659/651` danh sách, `660/661` nộp. Một đơn mỗi nhóm 1–3 từ `ScienceConsumeInfo` theo quy tắc xoay local đã ghi nhận. Ngày đổi lúc 06:00 UTC+7 theo GlobalConfig 6900. | Material hand-in đã qua Waydroid ở mốc trước. |
| Refresh | `652/646`, giá 100/200/300 kim cương theo 61004. Hết lượt hoặc thiếu tiền trả lỗi. DB lưu ngày và số lượt. | `BACKEND_VERIFIED` trên `monster2_db` với rollback. Qua ba giá, chặn lượt thứ tư, reset đúng 06:00, nhận lượt đầu sau đổi ngày và từ chối khi thiếu tiền. Còn kiểm tra nút refresh và danh sách mới trên Waydroid. |
| Main/Sub | `654/656`, 6 node Main 1–6 và 9 node Sub 7–15. `ScienceInfo.openLevel` mở từng node ở level 30–55, không có field node cha. Điểm đọc `levelUpSciencePoints`. Client cập nhật chỉ số qua `ScienceInfo.refreshSkillInfo` và `PokemonInfo.refreshSciencePower`. | Main HP Lv.2 có bằng chứng Waydroid trước. Sub node 7 lên Lv.2 và trừ đúng điểm trong probe rollback. Hiệu ứng Sub trong trận và cold relogin cần nghiệm thu. |
| Science Star-up | `653/650`, chỉ tại level 10, tối đa 10 sao. Công thức mở sao lấy cấu hình vật liệu `starUpConsumes` và điểm `starUpSciencePoints`, trả level về 1. Đây là Research Star-up. | `BACKEND_VERIFIED` cho Main 1 từ Lv.10 sao 0 sang Lv.1 sao 1, có vật liệu từ hàng cấu hình. Chưa nghiệm thu giao diện và bonus sau relogin. |

## Pet Inherit

`PetEatPetViewMgr` gửi `371` với hai UID. Cost đọc `PokemonInfo.eatCost`. Donor phải là Pet dự bị cùng template, khác skin và skin khác 0, có kiểm tra Relation. Client cảnh báo thay kỹ năng SLASH/STRENGTH, nhưng chưa xác minh quy tắc chuyển kỹ năng và số phận donor đủ để ghi giao dịch không thể đảo ngược. `server/handlers/pet_development.py` vẫn trả `374/code 1` và probe yêu cầu sai đã qua. Trạng thái `BLOCKED`. Không tạo hoặc tiêu Pet trong lượt này.

## Deployment và kiểm thử

- 188 ca Python, 129 qua, 59 skip theo integration guard. Mở rộng regression `server/tests/test_adventure_economy.py`. Probe trên DB chính rollback sau khi kiểm tra mở 1 và 10, payload hiển thị, từ chối stack thiếu, từ chối item 9988, retry qua session mới và wallet tràn.
- Launcher chính đã restart với HEAD `f331c42d9a525ea0d4cc50909c20b1797d14828f` và working tree chưa commit. HTTP/TCP PID `223723/223724`, `monster2_db` / `monster2`. APK và manifest `f06b440f15f5def7171e2418871429674456e3dfeb73ac68dd9d71ace724b2fd`. `bash -n`, `doctor` và `git diff --check` qua.
- Doctor xác nhận 237 hộp được hỗ trợ, còn 14 hộp bị chặn và 12000 đã ra khỏi danh sách chặn. SHA256 catalog đang dùng gồm `ItemInfo.dat` = `39c4d53e26dfd0b87e6a4372d1f80552406b970105c5c7e410d232ec848d452d`, `ScienceInfo.dat` = `e15c1b683dacb02bd6b829fad0283adfff71d73734792b118f2d85c7b8904cce` và `ScienceConsumeInfo.dat` = `b6da9f195b3a24b86f7e1cc7df67667da2f4574279a8d1c9ea756df902693bcd`.
- QA đã được chuẩn bị 11 hộp 12000 để kiểm tra Android. Tài khoản chính không được cấp hoặc trừ vật phẩm. Các thay đổi vẫn ngoài index, gồm 162 lượt xóa artifact có sẵn.
- `WAYDROID_VERIFIED` cho USE và USE 10 TIMES. Popup hiển thị 100 và 1.000 Science Point. DB ghi ví 56 → 156 → 1.156 và hộp 11 → 10 → 0. TCP ghi đủ `112`, `473` và `526` cho cả hai lần. Sau cold login, mở Laboratory thấy 1.156 điểm và DB giữ 0 hộp. Ảnh và log riêng ở `~/.local/state/monster2/science-inherit-20261207/`.
- File kỹ thuật sửa trong lượt này gồm `server/reward_config.py`, `server/reward_service.py`, `server/handlers/inventory.py`, `server/handlers/economy.py` và `server/tests/test_adventure_economy.py`. File mới là báo cáo này. Bốn tài liệu bàn giao được cập nhật.
- Quota App Server lúc bàn giao 5 giờ 52%, tuần 5%. Bước tiếp theo là chuẩn bị QA kiểm tra refresh và Sub 7 qua Waydroid, giữ nguyên nguyên tắc backup và Pet disposable cho Inherit.
