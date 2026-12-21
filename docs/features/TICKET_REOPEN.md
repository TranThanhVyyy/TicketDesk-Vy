# Mở lại yêu cầu

Đóng góp NEW trên nhánh `feature/ticket-reopen`, ngày 21/12/2026; yêu cầu VY-US05/06. Phụ thuộc activity timeline (PR #4).

Web POST `/tickets/{id}/reopen/` và API POST `/api/tickets/{id}/reopen/` dùng cùng service `reopen_ticket`. Actor đang hoạt động phải là creator hoặc manager/admin, ticket phải CLOSED, reason sau trim dài 5–1000 ký tự. Request trùng sau lần đầu trả conflict. Generic status/update không cho bỏ qua reason để mở lại.

Transaction khóa ticket bằng SELECT FOR UPDATE. Nếu assignee vẫn là agent hoạt động thì trở lại IN_PROGRESS; nếu không, bỏ assignment và về NEW. created_at không đổi để không làm trẻ lại yêu cầu trong logic SLA hiện có. Event lưu actor/reason/before/after; email trạng thái được queue sau commit bằng cơ chế kế thừa.

13 test reopen PASS trên PostgreSQL riêng: ownership, inactive account, role, reason boundaries, status guard, CSRF, API/web, XSS, queue sau commit và hai thread gửi đồng thời chỉ tạo một event. Các test activity/web/API liên quan cũng đã chạy PASS trước khi thêm hai case concurrency/XSS. Ruff/mypy/migration check đã kiểm tra trong phạm vi thay đổi; regression cuối chờ bộ tính năng tích hợp.

Không thêm migration trong nhánh reopen. Không gọi urgent metric của upstream là một hợp đồng SLA theo giờ. Independent approval và minh chứng browser phiên bản mới vẫn chưa có.
