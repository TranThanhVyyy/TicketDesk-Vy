# Activity timeline

Đóng góp NEW, triển khai ngày 21/12/2026, nhánh `feature/activity-timeline`. Thiết kế: ADR 004; yêu cầu VY-US07/08.

Ticket.save và Comment.save dùng transaction; signal ghi event cùng transaction. Cập nhật ticket khóa row trước snapshot và chỉ ghi những trường thực sự đã persist, bao gồm update_fields. Tạo/sửa/status/priority/assignee/comment đều có before/after tương ứng. Actor lấy từ HTTP request đã xác thực; tác vụ hệ thống ghi actor null, không đoán người thực hiện. Không tạo lịch sử giả cho những ticket có trước triển khai.

Web detail có timeline và prefetch actor. API GET `/api/tickets/{id}/activity/` dùng visibility policy hiện có; không có mutation endpoint cho event. Quyền database trực tiếp vẫn có thể thay đổi dữ liệu; xóa ticket theo nghiệp vụ kế thừa cũng xóa timeline, nên không gọi đây là audit ledger chống giả mạo.

Test: `pytest apps/tickets/tests/test_activity_personal.py apps/tickets/test_web_views.py apps/tickets/test_services_stats.py`. Đã chạy 38 test liên quan PASS, mypy/Ruff/migration check PASS. Bao gồm own/foreign read, read-only, partial save, no-op save, actor API/context cleanup và rollback khi audit write thất bại.

Migration: 0006_activity_timeline. Trước schema change, dump baseline schema và restore audit database thành công. SHA256 dump: `561E1903510BFA7B3C5125A0FEA90A38C148DA85F4D0DE7E54B70CED591E1F62`; file ở backup local, không publish dump.
