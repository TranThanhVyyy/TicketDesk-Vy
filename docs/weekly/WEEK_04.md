# Tuần 04 — Django, xác thực và CRUD

Ngày bổ sung: 21/12/2026. Nhánh `feat/week-04`, dựa trên ba feature cá nhân đang lần lượt qua CI. Không coi thời gian của source upstream là công việc của sinh viên.

Kiến thức áp dụng: CBV, LoginRequiredMixin, queryset phân quyền, form/serializer validation, transaction và session CSRF. CRUD, bốn vai trò và admin là phần kế thừa. Phần mới liên quan: timeline, reopen, saved filters; xem đặc tả trong `docs/features/` và contribution ledger.

Phát hiện và sửa: bình luận HTMX cập nhật bình luận nhưng timeline không đổi ngay. Response nay gửi thêm vùng timeline bằng HTMX out-of-band, dùng actor phía server. Ba regression test mới kiểm tra cập nhật tức thì, không giả actor, 404 khi truy cập ticket người khác, chuyển hướng/khước từ anonymous. Không thêm API sửa lịch sử.

Quy trình: đọc quyền nhìn thấy → bổ sung response → chạy test trên PostgreSQL riêng → lint/typecheck → PR và CI. Source `source/backend/apps/tickets/views.py`; test `tests/test_week04_personal.py`. Kết quả chính thức xem log CI gắn đúng commit, không sử dụng số 22 test của repository cũ.

Khó khăn: các feature dùng chung views nên cần tích hợp theo thứ tự. Kỹ năng: đọc mã kế thừa, phân biệt UI và quyền phía server, kiểm tra response partial. Tuần 5 đo query trước/sau với dữ liệu kiểm thử tách biệt. Chưa có review độc lập; trạng thái nghiệm thu giáo trình vẫn PARTIAL.
