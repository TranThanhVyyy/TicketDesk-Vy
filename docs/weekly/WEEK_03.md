# Tuần 03 — Thiết kế hệ thống

Ngày bổ sung thực tế: 21/12/2026. Nhánh `feat/week-03` phụ thuộc phần yêu cầu tuần 2, chưa coi là đã merge hoặc được duyệt.

Mục tiêu: thiết kế dữ liệu, API, kiến trúc/ADR và wireframe trước code. Kế thừa ERD/đặc tả nền trong `docs/week-03/`. Mới: [PERSONAL_DESIGN](../architecture/PERSONAL_DESIGN.md), ERD hai bảng bổ sung, sequence reopen, ma trận quyền, API mở rộng và năm wireframe chức năng; [ADR 004](../adr/004-personal-features.md).

Kiểm chứng: đối chiếu `Ticket`, `User`, visibility helper, service và enqueue(on_commit) hiện có; `python scripts/verify_project.py` không thay đổi trạng thái yêu cầu. Chưa áp dụng migration hoặc tạo bảng mới trong nhánh thiết kế này.

Hạn chế: review thiết kế/approval độc lập chưa có. Trạng thái: PARTIAL. Bản thiết kế quy định thêm feature trên branch riêng; ảnh upstream không phải minh chứng giao diện cá nhân.
