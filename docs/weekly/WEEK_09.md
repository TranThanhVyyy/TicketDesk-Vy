# Tuần 09 — Django Template + HTMX và responsive UI

Ngày thực hiện: 21/12/2026, trên `feat/week-09`. Nội dung giáo trình yêu cầu Template, HTMX/fetch, responsive và kiểm thử trình duyệt; kiến trúc giữ nguyên, không dùng React.

Đã hoàn thiện giao diện shell theo design system: sidebar #111827 rộng 248px trên desktop, primary #2563EB, nền #F6F8FC, surface trắng, spacing 4px/8px, focus/skip link, nút tối thiểu 40px và breakpoint mobile 640px. Menu chỉ sinh từ route thật và role hiện tại. Login không hiển thị tài khoản/mật khẩu mẫu. Ticket list dùng filter HTMX, pagination giữ query, activity/comment trả vùng OOB; dashboard lấy số liệu aggregate thật và fetch cập nhật.

Minh chứng trình duyệt được tạo bằng `scripts/capture_ui_evidence.py` sau khi chạy Docker và đăng nhập tài khoản training trong môi trường cục bộ. Script nhận username/password qua environment, không ghi secret. Thư mục ảnh sau khi chụp phải có hash trong evidence manifest; ảnh upstream trong `docs/week-10/minh-chung` không được dùng lại.

Kiểm thử liên quan: `test_week04_personal.py`, `test_saved_filters_personal.py`, `test_week06_personal.py`; full regression hiện 299 passed, 3 xfailed, 94% coverage. Các XFAIL và giới hạn SLA/CSAT được ghi rõ, không chuyển thành PASS. Cần reviewer kiểm tra mobile 375px, keyboard, contrast, server-side permissions và không có dead links.
