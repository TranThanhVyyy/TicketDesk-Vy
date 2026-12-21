# Thiết kế phần mở rộng TicketDesk-Vy

Đề xuất ngày 21/12/2026, trước triển khai tính năng. Kiến trúc giữ nguyên monolith Django chia app; web Template/HTMX dùng session, API dùng DRF/JWT và session. PostgreSQL lưu nghiệp vụ, Redis làm broker/cache, worker email/Excel, Beat nhắc việc.

## ERD bổ sung

```mermaid
erDiagram
    User ||--o{ Ticket : creates
    Ticket ||--o{ TicketActivity : records
    User o|--o{ TicketActivity : acts
    User ||--o{ SavedFilter : owns
    Ticket ||--o{ Comment : receives
    Ticket ||--o{ Attachment : contains
    TicketActivity {
        bigint id PK
        bigint ticket_id FK
        bigint actor_id FK
        string action
        json before
        json after
        text reason
        datetime created_at
    }
    SavedFilter {
        bigint id PK
        bigint owner_id FK
        string name
        json params
        boolean is_default
    }
```

TicketActivity là append-only qua ứng dụng; không có route cập nhật/xóa event riêng. Người có quyền database vẫn có thể sửa trực tiếp, vì vậy không mô tả là sổ cái chống giả mạo. FK actor SET_NULL giữ event khi xóa tài khoản; FK ticket CASCADE theo chính sách xóa ticket hiện có, cần mentor xác nhận nếu muốn lưu audit lâu hơn ticket.

SavedFilter: unique(owner, name), partial unique(owner) WHERE is_default, JSON chỉ nhận tham số whitelist. Lock owner trước thao tác đổi default để các request đồng thời không tạo hai default. Lưu dữ liệu, không lưu query SQL hoặc URL do client cung cấp.

## Sequence mở lại

```mermaid
sequenceDiagram
    actor U as Creator / Manager
    participant V as Web / API
    participant S as Reopen service
    participant D as PostgreSQL
    participant Q as Redis / Celery
    U->>V: POST reopen + reason + CSRF/token
    V->>S: authenticated actor + visible ticket id
    S->>D: transaction + SELECT FOR UPDATE
    S->>S: validate CLOSED, actor, reason
    S->>D: update status + append event
    S->>Q: queue notification after commit
    V-->>U: refreshed detail / JSON
```

Gửi trùng sau lần đầu trả conflict, không tạo thêm reopen event hoặc queue email lần nữa. Reopen không reset created_at. Quy tắc quá hạn kế thừa được giữ; báo cáo phải giải thích rằng urgent rule không phải hợp đồng SLA theo giờ.

## Ma trận quyền mở rộng

| Tác vụ | Requester | Assigned agent | Manager/Admin |
|---|---|---|---|
| Đọc timeline | Ticket mình tạo | Ticket được giao | Tất cả |
| Reopen | Ticket mình tạo | Không, trừ khi chính họ là creator | Tất cả |
| Quản lý saved filters | Của mình | Của mình | Của mình, không mặc định sửa của người khác |
| Đặt default | Một cho tài khoản mình | Một cho tài khoản mình | Một cho tài khoản mình |

Mọi hành động phải xác thực và kiểm tra is_active. Foreign ticket/filter id bị loại từ queryset trước khi render. Lý do và tên bộ lọc được template escape.

## API dự kiến

| Method | URL | Kết quả |
|---|---|---|
| POST | /api/tickets/{id}/reopen/ | 200, 400 reason, 403 role, 404 visibility, 409 status |
| GET | /api/tickets/{id}/activity/ | 200 danh sách readonly, 404 visibility |
| GET/POST | /api/saved-filters/ | 200 danh sách owner, 201 tạo |
| GET/PATCH/DELETE | /api/saved-filters/{id}/ | 200/204 owner, 404 foreign |

Các endpoint nền kế thừa được đặc tả trong `docs/week-03/03_API_SPECIFICATION.md` và OpenAPI runtime. Web tương ứng dùng POST mutate, GET read; HTMX trả partial và giữ progressive enhancement.

## Năm wireframe chức năng

| Màn hình | Cấu trúc và hành động |
|---|---|
| Login | Nhận diện bên trái; form username/password bên phải; toggle password, lỗi và loading; không có mật khẩu mẫu |
| List | Sidebar 248px; breadcrumb và tên hàng đợi; filter toolbar; bảng kết quả; saved filters; pagination |
| Detail | Header mã/trạng thái; cột chính nội dung/comment/timeline; cột phụ metadata/assignment/reopen |
| Create/edit | Cùng shell; form có labels/error; vùng thao tác lưu/quay lại; không đặt thông tin người tạo phía client |
| Dashboard | KPI từ DB; trạng thái/priority có số thực; workload table; link lọc thực thi; không dùng biểu đồ số giả |

375/768px: sidebar thành drawer có focus/escape; detail xếp dọc; bảng thành cards với data-label; form controls không nhỏ hơn 16px. Desktop 1024/1366/1440/1920px: shell fluid, nội dung tối đa 1600px.

## Migration và kiểm thử

Migration chỉ thêm bảng/index/constraints; không reset hoặc sửa migration cũ. Backup/restore database đã có schema trước khi migrate phần mở rộng. Các lớp test: service/constraint, API/web ownership + CSRF, concurrency/duplicate reopen, default filter uniqueness, HTMX partial, XSS escaping và browser responsive.

Phê duyệt thiết kế độc lập: chưa có.
