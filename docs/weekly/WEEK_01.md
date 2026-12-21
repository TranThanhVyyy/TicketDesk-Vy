# Tuần 01 — Công cụ, Git và môi trường

Ngày bổ sung thực tế: 21/12/2026. Đây là đối chiếu hồi cứu giáo trình và công việc cá nhân hiện tại, không phải nhật ký thực hiện từ tháng 11 của sinh viên.

Mục tiêu: môi trường tái lập, Git có lịch sử rõ ràng, repository cá nhân và kiểm tra tự động. Phần kế thừa: toàn bộ lịch sử upstream và môi trường Django/Docker. Phần cải tiến: khôi phục workflow bị thiếu khi copy, mẫu biến Django/PostgreSQL, Python 3.12 cho container/CI, các cổng cấu hình được để cách ly dữ liệu.

Source: `.env.example`, `docker-compose.yml`, `.github/workflows/ci.yml`, `source/backend/Dockerfile`, `source/backend/config/settings/{base,prod}.py`. Thông tin nguồn gốc: [UPSTREAM](../../UPSTREAM.md).

Kiểm chứng: `git log --all`, `git check-ignore .env .env.docker .ruff_cache/`, Gitleaks trên lịch sử và staged, `docker compose --env-file .env.example -p ticketdesk-vy config --quiet`. Docker runtime 6 service healthy, Django check/migration check và healthz PASS. CLI CSV `scripts/ticket_csv_report.py` có 3 test unittest PASS; kiểm tra CSV thiếu cột, dòng trùng, trạng thái sai, tổng hợp thực tế và không đưa mô tả vào báo cáo. Pytest/coverage toàn dự án đang chạy, chưa ghi số liệu.

Nhánh: `feat/week-01`. Baseline nguồn: `b066d9b`. Commit cá nhân/PR/CI/merge sẽ được bổ sung sau khi có kết quả thực tế. Review độc lập chưa có.
