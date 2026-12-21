# Đối chiếu giáo trình chính thức

Nguồn: https://docs.google.com/document/d/1r-ToEhx-gu_r6Ivu-vRAUPw0HlWeSbRhz2mXIsRGXbk/edit
Đã đọc qua export văn bản ngày 21/12/2026. Tuần 11–12 (deploy/vận hành, bảo vệ) nằm ngoài phạm vi tuần 1–10 hiện tại.

| Tuần | Chủ đề chính thức | Phần kế thừa / công việc cá nhân |
|---|---|---|
| 1 | Công cụ/Git/Python, CLI CSV có test, PR | Lịch sử nguồn; mới: CSV CLI và test, mẫu môi trường/CI |
| 2 | Stakeholder, user story/GWT, MoSCoW, MVP | Docs nguồn; mới: 15 story và business rules cá nhân |
| 3 | ERD, API spec, architecture/ADR, 5 wireframe | ERD/API/ADR nguồn; bổ sung thiết kế ba tính năng mới |
| 4 | Django core, auth/admin/CRUD/role | Kế thừa, bổ sung quyền và validation cho phiên bản cá nhân |
| 5 | PostgreSQL/ORM/index/N+1/10k seed/benchmark | Kế thừa; đo lại query count với source và dữ liệu cá nhân |
| 6 | DRF/JWT/filter/pagination/Swagger/Bruno | Kế thừa; bổ sung API và security tests cho tính năng mới |
| 7 | pytest/factory/coverage >=70%/Ruff/mypy/2 PR review | Đo mới, regression; review độc lập còn thiếu |
| 8 | Redis/Celery/Beat/email/export/cache | Kế thừa; kiểm tra reopen email, seed riêng, SMTP thật tới sandbox |
| 9 | Template/HTMX/HTML/CSS/responsive/fetch | Nhận diện và layout cá nhân, ảnh browser mới |
| 10 | Docker/Compose/Actions/GHCR/tag/branch protection | Môi trường riêng, test Linux/PR, verify sau merge |

RTM chi tiết: [REQUIREMENTS_TRACEABILITY.csv](REQUIREMENTS_TRACEABILITY.csv). Không thay các chủ đề chính thức tuần 2/5/6/7 theo danh sách gợi ý trong prompt.
