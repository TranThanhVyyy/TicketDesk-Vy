# Tuần 06 — Django REST Framework

Ngày thực hiện bổ sung 21/12/2026; nhánh `feat/week-06`. JWT, CRUD API, django-filter, phân trang, permission, Swagger và collection nền là phần upstream. API timeline/reopen/saved filters là phần mới của phiên bản cá nhân, dùng cùng policy/service với web.

Đóng góp tuần này: khai báo serializer response timeline để OpenAPI có schema actor/thời gian/before-after chính xác; select_related actor tránh N+1; ba contract test kiểm tra OpenAPI, dữ liệu actor, thông tin nhạy cảm không xuất trong event và giá trị biên ngày/ID không gây 500. Thêm collection [Bruno](../api/bruno/bruno.json) với ba request thực, biến token để trống. Không commit JWT hoặc mật khẩu hoạt động.

Chạy lại: từ backend chạy `pytest apps/tickets/tests/test_week06_personal.py`. Runtime: tạo token của tài khoản riêng qua endpoint JWT có trong Swagger, điền token vào environment cục bộ không commit; chọn ticket CLOSED thuộc người gửi hoặc dùng manager rồi gọi Reopen. Gọi lại cùng ticket trả 409; activity chỉ đọc, CRUD saved filters lấy owner từ request. Collection chưa được chạy bằng Bruno CLI; API tương ứng được kiểm thử bằng DRF APIClient, không gọi đó là log Bruno thành công.

Yêu cầu review: tính nhất quán web/API, 400/403/404/409, không nhận actor/owner từ client. Hai lỗi biên bổ sung được chặn: ngày 9999 gây tràn khi tính ngày kế tiếp, ID quá dài vượt bigint. Kiến thức: serializer contract, OpenAPI và validation ở biên dữ liệu. Tuần 7 chạy regression đầy đủ, lưu coverage và chuẩn bị review độc lập; không tự approval.
