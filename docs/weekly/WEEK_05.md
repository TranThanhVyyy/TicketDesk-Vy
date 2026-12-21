# Tuần 05 — ORM, PostgreSQL và hiệu năng

Thực hiện ngày 21/12/2026 trên `feat/week-05`. Index, select_related/prefetch và thống kê aggregate là mã kế thừa; không nhận là tối ưu mới. Đóng góp mới là phép đo hồi quy trên 10.000 ticket trong database pytest riêng, bao gồm form/bảng của phiên bản cá nhân.

Source/test: `source/backend/apps/tickets/tests/test_week05_benchmark.py`. Lệnh từ backend: `python -m pytest apps/tickets/tests/test_week05_benchmark.py -s -o addopts='--reuse-db' -q --no-cov`. Bulk insert cố ý bỏ signals chỉ để tạo tải kiểm thử; không tạo lịch sử vận hành hoặc thay database ứng dụng. Pytest rollback dữ liệu sau test.

Kết quả thực: 1 test PASS; trang 20 và 100 dòng đều 5 query; đọc danh mục kiểu N+1 là 21 query so với 1 query select_related. PostgreSQL EXPLAIN ANALYZE sử dụng `ticket_status_created_idx`, execution 8,373ms. [Số liệu](../testing/WEEK05_BENCHMARK.json).

Giới hạn: lần render 20 dòng đầu 1.037,43ms; lần 100 dòng sau 122,78ms. Chưa thể coi mọi request dưới 500ms; thời gian chịu ảnh hưởng khởi tạo template, Docker Desktop và máy Windows. Không thay đổi index chỉ để ép planner hoặc vô hiệu hóa sequential scan. Cần đo warm/cold nhiều lần và tải đồng thời trước cam kết production.

Kiến thức đạt được: đếm query tách khỏi số dòng, đọc execution plan và phân biệt kiểm thử hồi quy với benchmark tải. Phương án backup/restore đã ghi trong DATABASE_SAFETY trước các migration cá nhân. Tuần 6 kiểm tra hợp đồng API mới và tài liệu chạy lại. Review độc lập chưa có; không nâng tiêu chí review sang PASS.
