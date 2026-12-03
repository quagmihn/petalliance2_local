# Bàn giao repository

## Phạm vi

- README tiếng Việt có 18 mục và liên kết tới các báo cáo theo hệ thống. Lần bàn giao này công bố tài liệu và các milestone đã kiểm tra theo yêu cầu cập nhật. Phạm vi nghiệm thu gameplay giữ theo [checkpoint](EXECUTION_CHECKPOINT.md).
- Báo cáo [Super Evolution](SUPER_EVOLUTION_ACCEPTANCE.md) còn dùng ảnh của các ca chính thức, test và cold relogin. Đã khôi phục các ảnh bị đánh dấu xóa từ bản được Git theo dõi. Cả 10 ảnh trong nhóm Super Evolution đều có mặt khi kiểm tra lại.
- Hai manifest QA cũ có token được gỡ khỏi snapshot Git hiện tại. Các token tài khoản và thiết bị trong hai manifest không khớp bản ghi ở `monster2_test_db` hiện tại. Token cũ vẫn nằm trong lịch sử đã công bố. Nếu một môi trường khác từng dùng lại chúng, cần thu hồi hoặc thay token ở môi trường đó.
- 162 lượt xóa cục bộ khác còn chờ phân loại tại thời điểm kiểm tra cuối. Chúng được giữ nguyên trong working tree và nằm ngoài commit này. Các cây Lua, `.dat`, SQLite và asset tham chiếu vẫn được giữ. `.gitignore` chỉ bổ sung các mẫu tạo tác build, cache, cấu hình riêng, fixture và backup.

## Kiểm tra

- 173 test qua trên `monster2_test_db`, gồm PostgreSQL, TCP, Lua và APK fixture.
- `./server/run_all.sh doctor` xác minh `monster2_db` với role `monster2`, APK v7 đúng SHA256 trong manifest và địa chỉ HTTP 8080/TCP 5568 trên bridge Waydroid. Tài liệu dẫn kết quả Waydroid từ lần nghiệm thu gần nhất.
- Đã kiểm tra 18 tiêu đề và các liên kết tương đối trong README. `git diff --check` và kiểm tra cú pháp Bash qua.
