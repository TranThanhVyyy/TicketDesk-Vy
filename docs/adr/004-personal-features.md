# ADR 004 — Ba tính năng cá nhân trong kiến trúc hiện có

Ngày: 21/12/2026. Trạng thái: quyết định triển khai của phiên làm việc, chờ mentor review.

Bối cảnh: source đã có CRUD, email và HTMX; cần reopen có lý do, lịch sử hoạt động và saved filters mà không chuyển framework hoặc ghi đè dữ liệu.

Quyết định: reuse visibility policy của upstream; nghiệp vụ mutate đặt trong transaction/service; event readonly theo ứng dụng; PostgreSQL constraints bảo vệ filter default. Web và API dùng chung service. Email queue bằng on_commit đã có. Thu thập actor ở boundary request, không nhận actor từ payload. Không reset created_at khi reopen để giữ tuổi yêu cầu.

Hệ quả: thêm bảng/migration, test quyền và regression; thao tác tạo/cập nhật sẽ ghi thêm event nên phải đo query count và prefetch actor khi đọc timeline. Việc lưu event không phải cơ chế bảo mật chống DBA thay đổi dữ liệu. Những bản ghi trước thời điểm triển khai không được giả tạo actor/thời gian; nếu backfill sẽ ghi rõ là snapshot hồi cứu.
