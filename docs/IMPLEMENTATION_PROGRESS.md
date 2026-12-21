# Tiến độ TicketDesk-Vy

Ngày bắt đầu bổ sung: 21/12/2026. Root: C:/TranThanhVy/TicketDesk/TicketDesk.

Đã xác minh CLI/account/ADMIN/remotes, fetch upstream, đối chiếu 319 file và phục hồi baseline b066d9b cùng lịch sử gốc. Người dùng xác nhận đã có quyền công bố, sẽ cung cấp bằng chứng. Đã đọc toàn bộ đặc tả Giai đoạn 2 trong attachment 9381f46b.

Nhánh: feat/week-01. Baseline nguồn đã push lên origin/main b066d9b. CI baseline đang chạy tại https://github.com/TranThanhVyyy/TicketDesk-Vy/actions/runs/50783311164 (lint/test đã success, compose/publish chưa kết luận). Gitleaks history và staged đều không còn finding chưa xử lý; ngoại lệ chỉ một placeholder theo fingerprint.

Docker runtime 6 service đã healthy; Django check/migration check/healthz PASS. Đã dump và restore database mới trước migrate. CSV CLI có 3 test unittest PASS. Lint Ruff 0.17.6 PASS; format của CLI đã sửa. Pip Windows gặp checksum mismatch ở lần tải đầu; đang retry bằng tải mới, không tắt hash validation. Chưa có số pytest/coverage cá nhân.

Tiếp theo: sửa .env.example, CI/environment, đo baseline với PostgreSQL tách biệt; tạo PR tuần 1, rồi tuần 2–10 và ba tính năng mới theo CONTRIBUTION_PLAN. Không thao tác DB có sẵn trước backup/restore. Docker Desktop đã được yêu cầu khởi động từ đường dẫn trong LocalAppData.

## Snapshot tiếp theo — 21/12/2026

PR #1 đã merge commit 86218ad; PR #2 đã merge 90755bc; PR #3 (thiết kế) đã CI xanh và đang tích hợp. Không có review độc lập/approval ở ba PR; việc merge theo rule repository hiện không yêu cầu review, không đồng nghĩa đạt tiêu chí giáo trình về review.

Local baseline đã đo: 258 passed, 4 xfailed, 0 skipped, coverage 95%, mypy PASS (Windows Python 3.12/PostgreSQL riêng). Không đổi xfail thành PASS.

Đang trên feature/activity-timeline: model/transaction/actor middleware/signals, readonly API và UI timeline, migration 0006; 38 test liên quan PASS, Ruff/mypy/migration check PASS. Chưa có CI của feature cho tới khi push. Backup schema baseline đã restore audit thành công; hash trong tài liệu feature.

Còn thiếu: reopen, saved filters, training seed, phần tuần 4–10 cá nhân, UI mới, ảnh mới, đánh giá có cấu trúc và full regression cuối. Năm ảnh docs/week-10 đang khác upstream từ lúc nhận workspace được giữ nguyên unstaged, không coi là ảnh cá nhân. coverage.xml là artifact local chưa commit.

## Snapshot — ba tính năng cá nhân, 21/12/2026

PR #3 đã merge 3b3a68d; PR #4 timeline đã merge 176c5b5 sau lint/test/compose SUCCESS. PR #5 reopen chưa merge: CI phát hiện strict XPASS ở test quy tắc trạng thái vừa sửa; đã bỏ riêng marker xfail, giữ nguyên assertion, push ff137ee để CI kiểm tra lại. Không có approval độc lập.

Nhánh feature/saved-filters dựa trên reopen, có migration 0007, service/API/web và 13 test mới. Chạy nhóm saved/reopen/acceptance thành công, còn 3 xfail kế thừa. Mypy PASS 72 file. Chuẩn bị PR saved filters; phải xác minh CI trước merge. Không thay .env/database cũ. Main local/origin đang cùng 176c5b5.

## Snapshot bàn giao — 21/12/2026

PR #10 (week 7) merge `16a637c`; PR #11 (week 8), #12 (week 9) và #13 (week 10) merge cùng commit chính thức `29b8a56` trên `main`. Các PR đều có lint/test/compose SUCCESS ở head `cd5010c`; publish SKIPPED đúng điều kiện PR. Không có review độc lập hoặc approval mentor.

Ba tính năng cá nhân đã có mã và test: activity timeline, reopen có lý do, private saved filters. UI Template + HTMX đã chụp thật tại Docker local ở ba viewport; manifest chứa SHA-256. Training seed tạo dữ liệu hư cấu prefix riêng, yêu cầu password môi trường, không xóa dữ liệu. Evaluation Guide, Evidence Index, RTM 15 dòng và verifier đã có trên main.

Regression cuối Windows/PostgreSQL: 299 passed, 3 xfailed, 3 subtests, 94% coverage; Ruff 0.17.6, mypy, Django check, migration check, compose config PASS. Còn tồn tại: W7/GIT review độc lập BLOCKED/PARTIAL; ba XFAIL kế thừa; chưa có CSAT/inbox notification; benchmark local chưa phải SLA production; Mailpit e2e log chưa được tuyên bố.
