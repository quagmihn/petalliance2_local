# Mobile asset compatibility

## 2026-12-03 · Supreme và hai ứng viên 20018/20019

| Kiểm kê theo `PokemonInfo.rarePoint=6` | Số ID | Kết quả |
| --- | ---: | --- |
| `apk_extracted/assets` (registry canonical) | 46 | 44 có cấu hình khởi tạo kỹ năng, portrait và bộ Spine qua bộ lọc tĩnh. |
| `apk_raw/unpacked/assets` (nguồn đối chiếu) | 52 | 46 ID chung, cộng `176` và `20018–20022`. ID `176` có rarity `3` trong registry canonical. |
| Có trong Supreme canonical | 43 | `183, 198, 201, 207–209, 211–225, 227–231, 20001–20014, 20016–20017, 50000`. |
| Canonical ngoài Supreme | 3 | `184` qua kiểm tra tĩnh nhưng bị lọc tên EN. `10020` và `20000` có `useType=1`, ngoài luồng khởi tạo Pet chiến đấu. |

Rarity được đọc từ `rarePoint`. Nhãn rank S/SS/SSS không tham gia phép đếm. Supreme tải từ `server/config/expanded_play_draw.json`, SHA256 `278f1382dddeb712331110c943532f4482fd8b2a6c94c7250fc7d570ce3d7f37`.

- `20018` và `20019` đều chưa kích hoạt. Có chỉ số trong nguồn đối chiếu, các ID dependency kỹ năng hiện diện và asset trùng với APK tham chiếu. Cả hai thiếu dòng template trong bảng đích của client và server. Chính sách cho phép tên tiếng Trung loại bỏ yêu cầu có bản dịch EN, nhưng không giải quyết phần template đích còn thiếu.
- `184` là ứng viên duy nhất ngoài Supreme đạt kiểm tra tĩnh. `lang_tw.db` có tên và giá trị trong `lang_en.db` trống. `server/draw_expansion.py` và `server/local_draw.py` vẫn dùng bộ lọc EN. Chưa xác minh APK đang chạy hiển thị tên TW trong locale chơi hiện tại.
- Kết quả lượt này là 0 kích hoạt, 0 thêm vào Supreme và 0 nghiệm thu Waydroid. ADB không liệt kê thiết bị, container báo `FROZEN`. Các kiểm tra khởi tạo ở đây chỉ đọc registry và metadata kỹ năng. Collection, formation, combat và relogin chưa được thực hiện cho các ứng viên.

## 2026-12-03 · Kiểm kê Pet và đối chiếu APK

`apk_extracted/assets` báo phiên bản tài nguyên `1.0.128745` và khớp các bảng Pet đã kiểm tra trong APK tham chiếu `dist/monster2-super-evolution-local.apk`. `apk_raw/unpacked/assets` báo `1.0.107843`. Do đó, năm ID chỉ có ở bộ 257 dòng là ứng viên từ bộ đối chiếu, chưa có trong 252 template canonical của client đích. Trong 252 ID chung, 37 bản ghi giống nhau và 215 bản ghi khác. Các số dưới đây là template ID, không phải UID Pet sở hữu.

| ID và key tên | Rarity, element ID | Stats | Nhóm xác suất / kỹ năng thiếu trong client đích | Evolution có trong nguồn đối chiếu | Portrait và battle/animation | Kết luận |
| --- | --- | --- | --- | --- | --- | --- |
| `20018` / `petname20018` | `6`, `16/18` | Đọc được 6 trường chỉ số từ nguồn đối chiếu | `0 / 0` | Từ `225` | Trùng byte với APK tham chiếu | Thiếu template và tên EN đích |
| `20019` / `petname20019` | `6`, `18/16` | Đọc được 6 trường chỉ số từ nguồn đối chiếu | `0 / 0` | Từ `224` | Trùng byte với APK tham chiếu | Thiếu template và tên EN đích |
| `20020` / `petname20020` | `6`, `3/16` | Đọc được 6 trường chỉ số từ nguồn đối chiếu | `5 / 3` | Từ `176` | Trùng byte với APK tham chiếu | Thiếu template, tên EN và dependency |
| `20021` / `petname20021` | `6`, `5/16` | Đọc được 6 trường chỉ số từ nguồn đối chiếu | `9 / 4` | Từ `198` | Trùng byte với APK tham chiếu | Thiếu template, tên EN và dependency |
| `20022` / `petname20022` | `6`, `11/18` | Đọc được 6 trường chỉ số từ nguồn đối chiếu | `8 / 4` | Từ `222` | Trùng byte với APK tham chiếu | Thiếu template, tên EN và dependency |

Nguồn của stats, rarity và element là `PokemonInfo.dat`. Gene và skill được đối chiếu qua `GeneInfo.dat`, `GeneProbabilityInfo.dat` và `PetSkillInfo.dat`. Quan hệ Evolution đến từ `PetEvoInfo.dat` của nguồn đối chiếu. Các ID kỹ năng thiếu lần lượt là `6101, 6111, 6121` (`20020`), `6135, 6145, 6155, 6165` (`20021`) và `6185, 6195, 6205, 6215` (`20022`). “0 / 0” xác nhận sự hiện diện của ID dependency, chưa xác nhận tương đương nội dung hoặc trận đấu.

Audit đọc file APK và phân biệt asset vắng mặt với asset khác byte, theo format `%d` cho icon và `%03d` cho Spine. Hình ảnh có sẵn cho cả năm ứng viên gồm 5 portrait và 5 cặp bundle trước/sau. Không có template đích thì `PokemonInfo.getPokemonIconByID()` dùng icon mặc định dù file PNG đã có. Không có ảnh thiếu nào trong nhóm năm ứng viên để sửa bằng mapping đơn thuần. Trong registry hiện tại, `157` và `10000` có cấu hình kỹ năng nhưng vẫn thiếu bộ asset theo bộ lọc Gacha.

Pool đang cấu hình (`expanded_play_draw.json`) giữ 78 Pet Senior (rarity 1–3) và 147 Pet Supreme (rarity 3–6), tổng 187 template duy nhất. Với lượt thường trước pity, trọng số hiệu dụng cho Pet là `2550/6150` (41,46341%) ở Senior và `2675/2675` (100%) ở Supreme. Tutorial vẫn cấp template `45`. Có 0 Pet mới được kích hoạt hoặc đưa vào Gacha. Có 0 Pet mới được kiểm thử Waydroid vì chưa có nội dung được kích hoạt, và ADB hiện báo `No route to host`.

Bộ regression chạy 174 test trên `monster2_test_db`, bao gồm ca tổng hợp để phân biệt asset khác byte và asset vắng mặt. `server/run_all.sh doctor` xác nhận DB `monster2_db` và APK tham chiếu khớp manifest. Phiên này chỉ thay đổi tool audit và tài liệu, không có migration hoặc triển khai gameplay.

## Historical provenance comparison

The target APK's canonical data equals the checked-in `apk_extracted` and `unpacked` assets for the eleven audited tables. The available comparison source `apk_raw/unpacked` is a different resource set. No independent phone export or second attached Android device was located. The comparison classifies records by ID and hash without installing native libraries or overwriting target files.

The nearby `apk_raw/petalliance2.apk` declares package `com.petalliance2.sea`, version code 7 and version name 1.0.0, SHA256 `e38982cb531a986eff0d3143f82f17cedca0c9a70253f585db4e2c724314e1d5`. Its Pokemon, Skill, PetSkill, Drop, Reward and Market tables hash to the target files, while the identically named files in `apk_raw/unpacked` differ. The alternate directory's APK provenance is therefore unresolved.

| Record type | Target | Alternate | Alternate-only | Changed shared IDs |
| --- | ---: | ---: | ---: | ---: |
| PokemonInfo | 252 | 257 | 5 | 215 |
| SkillInfo | 3730 | 3795 | 65 | 65 |
| PetSkillInfo | 3730 | 3795 | 65 | 0 |
| SkillTagInfo | 619 | 634 | 15 | 1 |
| GeneInfo | 269 | 296 | 27 | 5 |
| GeneProbabilityInfo | 1006 | 1062 | 56 | 6 |
| ItemInfo | 1776 | 1790 | 18 | 2 |
| FashionItemInfo | 300 | 300 | 0 | 20 |
| DropInfo | 1192 | 1234 | 46 | 56 |
| RewardInfo | 3211 | 3241 | 102 | 1207 |
| MarketInfo | 90 | 73 | 19 | 49 |

Alternate Pet IDs 20018–20022 have the expected candidate icons and both animation resource sets. Their alternate gene, probability and skill references resolve within that directory. The target has the underlying skill and probability IDs for 20018 and 20019, so they are the first overlay candidates. Target templates 20020, 20021 and 20022 require 5, 9 and 8 additional probability rows respectively, as well as 3, 4 and 4 additional starting skill IDs. All five lack an English name and description in the candidate locale. The source Chinese catalog contains their names, and the descriptions for 20018 and 20019 contain the placeholder `XXXX`.

The alternate skill set adds 65 records across 13 skill families. The alternate item set removes four target IDs. The alternate Market omits 36 target entries. Importing whole tables would change existing player-facing behavior. See the machine-readable audit for individual IDs, hashes and dependency paths.
