# Tuần 07 — Kiểm thử và chất lượng mã nguồn

Ngày thực hiện bổ sung: 21/12/2026. Nhánh `feat/week-07`, PR #10. Giáo trình yêu cầu pytest/factory, coverage từ 70%, Ruff, mypy và hai review PR độc lập.

Đã chạy regression PostgreSQL: 299 passed, 3 xfailed, 3 subtests, coverage 94%. Ruff 0.17.6 và mypy PASS; CI Ubuntu Python 3.12 chạy lint/test/compose PASS trên PR. Ba XFAIL kế thừa giữ nguyên: chính sách comment CLOSED, thống kê date range và validation date range cần mentor chốt. JUnit/XML/JSON artifacts được upload kể cả khi test fail.

Đã rà soát nội bộ các vùng authentication/authorization, transaction audit, reopen, saved filters, export, Celery/SMTP, migration và responsive UI; phát hiện/khắc phục lỗi strict XPASS, query budget cũ, actor HTMX, boundary date/ID và export filter. Danh sách chi tiết ở [CODE_REVIEW_RESULTS](../CODE_REVIEW_RESULTS.md). Đây là self-review của AI hỗ trợ, không phải review độc lập.

W7-REVIEW vẫn BLOCKED: repository chưa có reviewer/approval thật. Mentor hoặc peer cần tạo review bằng tài khoản của họ, kiểm tra checklist, ghi nhận comments và approval thực tế. Không dùng số coverage hoặc CI xanh để thay điều kiện review.
