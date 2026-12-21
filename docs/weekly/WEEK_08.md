# Tuần 08 — Celery, email, Excel và cache

Ngày thực hiện bổ sung: 21/12/2026. Nền Celery Worker/Beat, SMTP Mailpit, export Excel, Redis cache và retry là mã kế thừa đã đối chiếu. Tôi không nhận các ảnh upstream là minh chứng cá nhân.

Thay đổi tuần này: compose không còn tự tạo tài khoản mẫu có mật khẩu công khai. Lệnh `seed_training_data` tạo 1 admin, 2 manager, 5 agent, 15 requester, 10 category và 100–200 ticket hư cấu theo prefix riêng; yêu cầu `TRAINING_PASSWORD` từ môi trường, chỉ chạy DEBUG/test, idempotent và không xóa dữ liệu hiện có. Dữ liệu ghi rõ là training, không phải lịch sử thực tập.

Chạy an toàn trong database riêng: `TRAINING_PASSWORD=<secret-local> python manage.py seed_training_data --tickets 140`; sau đó xóa database runtime hoặc giữ lại tùy mục đích demo, không dùng nó làm hồ sơ quá khứ. Trước migration/seed phải dump và restore audit theo `docs/testing/DATABASE_SAFETY.md`. Mailpit/worker vẫn kiểm thử bằng health endpoint và test locmem; chưa ghi nhận một log SMTP production.

Kết quả: code command được Ruff kiểm tra và CI chạy migration/test. Không tự tuyên bố e2e SMTP nếu chưa có log từ Mailpit. Giới hạn: chưa có CSAT/notification inbox; SLA hiện là quy tắc overdue, chưa phải cam kết thời gian. Tuần 9 tập trung UI thật và ảnh trình duyệt mới.
