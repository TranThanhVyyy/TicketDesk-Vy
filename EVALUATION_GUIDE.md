# Evaluation Guide — TicketDesk-Vy

Sinh viên: Trần Thanh Vỹ (RS183137). Repository: [TicketDesk-Vy](https://github.com/TranThanhVyyy/TicketDesk-Vy). Upstream: [TicketDesk](https://github.com/TranDuongHuuXuan/TicketDesk). Phạm vi đánh giá là revision trên `main`; không dùng dữ liệu hoặc ảnh ngoài Git history làm minh chứng cá nhân.

## Chạy kiểm tra

```powershell
docker compose --env-file .env.example -p ticketdesk-vy up -d --build --wait
cd source/backend
python manage.py check --settings=config.settings.test
python manage.py makemigrations --check --dry-run --settings=config.settings.test
pytest --cov --cov-report=term-missing
ruff check .
ruff format --check .
mypy .
```

CI chạy các lệnh tương đương trên Ubuntu Python 3.12 và PostgreSQL service. Artifact JUnit/XML/JSON nằm trong run Actions tương ứng. `docs/evidence/screenshots/MANIFEST.json` chỉ mô tả ảnh đã chụp thật từ Docker cục bộ.

## Traceability

Mỗi requirement được truy từ source, test, command, evidence, commit và PR trong [RTM](docs/REQUIREMENTS_TRACEABILITY.csv). Trạng thái được phép: PASS, PARTIAL, FAIL, BLOCKED, NOT_VERIFIED. `W7-REVIEW` và yêu cầu review độc lập vẫn BLOCKED/PARTIAL khi chưa có reviewer thật. Self-review trong [CODE_REVIEW_RESULTS](docs/CODE_REVIEW_RESULTS.md) không phải approval.

## Review walkthrough

1. Xác nhận `git rev-parse HEAD`, `git branch --show-current`, `git log --graph` và PR merge SHA trên GitHub.
2. Chạy check/migration/lint/mypy/test; đối chiếu artifact CI, coverage và ba XFAIL kế thừa.
3. Đăng nhập bằng tài khoản được cấp riêng; kiểm tra role visibility, tạo/sửa/comment/reopen ticket, timeline immutable, saved filter owner/default, export và HTMX pagination.
4. Kiểm tra Docker healthz, Worker/Beat, Mailpit sandbox, backup/restore evidence và screenshot hashes.
5. Đối chiếu tuần 1–10 với [CURRICULUM_MAPPING](docs/CURRICULUM_MAPPING.md), [CONTRIBUTIONS](CONTRIBUTIONS.md), giới hạn và các mục chưa nghiệm thu.

Không có tài khoản/mật khẩu mẫu trong UI. Lệnh training seed cần `TRAINING_PASSWORD` và refuses production settings; dữ liệu có prefix `vy_training_`, hư cấu và không được coi là lịch sử thực tập.
