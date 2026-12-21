# Tiến độ TicketDesk-Vy

Ngày bắt đầu bổ sung: 21/12/2026. Root: C:/TranThanhVy/TicketDesk/TicketDesk.

Đã xác minh CLI/account/ADMIN/remotes, fetch upstream, đối chiếu 319 file và phục hồi baseline b066d9b cùng lịch sử gốc. Người dùng xác nhận đã có quyền công bố, sẽ cung cấp bằng chứng. Đã đọc toàn bộ đặc tả Giai đoạn 2 trong attachment 9381f46b.

Nhánh: feat/week-01. Baseline nguồn đã push lên origin/main b066d9b. CI baseline đang chạy tại https://github.com/TranThanhVyyy/TicketDesk-Vy/actions/runs/50783311164 (lint/test đã success, compose/publish chưa kết luận). Gitleaks history và staged đều không còn finding chưa xử lý; ngoại lệ chỉ một placeholder theo fingerprint.

Docker runtime 6 service đã healthy; Django check/migration check/healthz PASS. Đã dump và restore database mới trước migrate. CSV CLI có 3 test unittest PASS. Lint Ruff 0.17.6 PASS; format của CLI đã sửa. Pip Windows gặp checksum mismatch ở lần tải đầu; đang retry bằng tải mới, không tắt hash validation. Chưa có số pytest/coverage cá nhân.

Tiếp theo: sửa .env.example, CI/environment, đo baseline với PostgreSQL tách biệt; tạo PR tuần 1, rồi tuần 2–10 và ba tính năng mới theo CONTRIBUTION_PLAN. Không thao tác DB có sẵn trước backup/restore. Docker Desktop đã được yêu cầu khởi động từ đường dẫn trong LocalAppData.
