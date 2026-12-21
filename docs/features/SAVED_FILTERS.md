# Bộ lọc cá nhân

Thực hiện ngày 21/12/2026 bởi Trần Thanh Vỹ với hỗ trợ AI; mã mới, không phải chức năng kế thừa.

`SavedFilter` lưu owner, tên, JSON tham số và cờ mặc định. Unique constraint ngăn tên trùng và nhiều default trong một tài khoản; service khóa user trong transaction trước khi đổi default. API `/api/saved-filters/` và web cùng dùng service. Người khác nhận 404; không được tự gửi owner hoặc SQL. Các tham số được whitelist, validate qua Django Form và chuẩn hóa trước lưu.

Danh sách áp bộ lọc mặc định khi không có query string; query tường minh luôn ưu tiên. `?all=1` bỏ default. Phân trang HTMX giữ tham số đã áp dụng. Bộ lọc chỉ thu hẹp queryset có sẵn theo vai trò, không cấp thêm quyền. Xuất Excel nhận cùng tham số, tìm kiếm chuyển thành `search`; tham số sai trả 400 thay vì xuất rộng hơn ý định.

Source: `source/backend/apps/tickets/{saved_filters,filtering,filter_views}.py`, API `api/saved_filter_views.py`, migration `0007_saved_filters.py`. Test: `tests/test_saved_filters_personal.py` (13 trường hợp chạy với PostgreSQL), gồm owner isolation, ràng buộc default, validation, web/API CRUD, CSRF, ngày và lỗi xuất.

Giới hạn: danh mục/agent bị xóa hoặc ngừng hoạt động có thể làm bộ lọc cũ không hợp lệ; giao diện hiển thị lỗi và cho sửa/xóa. Không có chia sẻ bộ lọc công khai. Chưa có review độc lập.
