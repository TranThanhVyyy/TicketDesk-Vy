# Tuần 10 — Docker, CI và hồ sơ đánh giá

Ngày thực hiện bổ sung: 21/12/2026. Compose dùng PostgreSQL 16, Redis, Mailpit, web, worker và beat; CI dùng Python 3.12, PostgreSQL service, Ruff, mypy, Django checks, pytest/coverage và compose health check. PRs #1–#12 có commit/CI links trên GitHub; branch không bị xóa.

Đóng góp tuần này: CI upload JUnit/XML/JSON kể cả khi test fail, bổ sung evaluation guide, evidence index, JSON evaluation, verifier, review checklist và screenshot manifest. Các file không chứa secret; training password chỉ truyền qua environment. Main được đồng bộ bằng fetch sau mỗi merge, không force-push.

Kiểm tra: `python scripts/verify_evidence.py`, `docker compose config --quiet`, xem run Actions của PR head, đối chiếu merge commit trên GitHub. Kết quả local hiện tại 299 passed, 3 xfailed, coverage 94%, Ruff/mypy PASS; CI phải được đọc từ run thực tế tương ứng.

Giới hạn và điều kiện dừng: không có approval mentor/peer độc lập, nên GIT-01/W7-REVIEW không PASS. Không nâng RTM lên 13/13. Không tự tạo branch protection hoặc reviewer. Handover giữ link PR, merge SHA, test artifacts và các mục còn PARTIAL/BLOCKED.
