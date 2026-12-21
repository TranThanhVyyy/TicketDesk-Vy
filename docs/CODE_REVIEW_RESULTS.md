# Code review và approval

Người thực hiện rà soát nội bộ: AI hỗ trợ sinh viên, 21/12/2026. Đây không phải người review độc lập, không phải approval của mentor. Không tạo tài khoản hoặc dùng tên người khác. Chưa có tài khoản mentor được xác nhận để gửi yêu cầu review. Tiêu chí hai PR peer review tuần 7: BLOCKED.

## Các phát hiện có sửa và kiểm chứng

| Phát hiện | Cách xử lý | Regression |
|---|---|---|
| CLOSED đổi trạng thái trực tiếp né lý do reopen | Chặn generic status/web/API; reopen service riêng với lock/actor/reason | test_reopen_personal.py, acceptance AC06.2 |
| Audit event lỗi có thể để dữ liệu đổi mà thiếu event | Ticket/Comment save trong transaction | test_activity_personal.py |
| HTMX comment không refresh timeline | Response thêm OOB timeline | test_week04_personal.py |
| Export chỉ lấy ba tham số cũ; đầu vào sai xuất rộng hơn | Whitelist/form validation, truyền toàn bộ bộ lọc hỗ trợ, trả 400 khi sai | test_saved_filters_personal.py |
| Khoảng ngày cực đại và ID quá dài có thể 500 | Kiểm tra biên trước tính toán/truy vấn | test_week06_personal.py |
| Test query budget cũ 4 không còn phản ánh UI mới | Đếm lại 8 query cố định (thêm default/saved/categories/agents), kiểm tra cả trước/sau thêm dòng | test_web_views.py; benchmark 10.000 dòng |
| CI thiếu JUnit và mất artifact khi test lỗi | Upload always JUnit/XML/JSON; giữ đủ các bước kiểm thử | ci.yml |

## Checklist cho reviewer độc lập

- [ ] Kiểm tra UPSTREAM và bằng chứng cho phép công bố (bản xác nhận bằng văn bản đang chờ sinh viên cung cấp).
- [ ] Kiến trúc Django Template + HTMX, không SPA; form/serializer/service cùng business rules.
- [ ] Bốn vai trò, authentication/session/JWT, queryset visibility và owner saved filter.
- [ ] Reopen lý do, row lock, gửi trùng, SLA giữ created_at, audit actor và tính nguyên tử.
- [ ] PostgreSQL index, migration 0006/0007 và kế hoạch backup/restore.
- [ ] Celery Worker/Beat, SMTP retry/idempotence, Excel và Redis fallback.
- [ ] CI đúng revision, coverage thực, không bỏ test hoặc che xfail.
- [ ] Responsive, XSS/CSRF, điều hướng bàn phím và dữ liệu UI từ database.
- [ ] Nội dung tuần 1–10 đối chiếu giáo trình; không nhận báo cáo/ảnh kế thừa là việc cá nhân.

## Các điểm chưa nghiệm thu

Ba xfail kế thừa: policy bình luận trên CLOSED cần mentor chốt; thống kê chưa hỗ trợ khoảng ngày và validation khoảng ngày. Không giả PASS cho các test này. Chưa có production TLS, kiểm thử tải đồng thời quy mô lớn, và audit bảo mật độc lập. Self-review không thay thế điều kiện giáo trình GIT/W7. Link PR và review thực tế được lưu trong evaluation GitHub snapshot khi hoàn tất.
