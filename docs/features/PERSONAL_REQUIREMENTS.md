# Yêu cầu phiên bản TicketDesk-Vy

Ngày soạn: 21/12/2026. Đây là đề xuất kỹ thuật từ yêu cầu của sinh viên, chưa có biên bản phỏng vấn hoặc duyệt độc lập của mentor. Kế thừa các quy tắc bốn vai trò và quyền nhìn thấy ticket của upstream.

## Stakeholder, phạm vi và MoSCoW

Người gửi yêu cầu nội bộ muốn theo dõi và phản hồi; nhân viên hỗ trợ chỉ xử lý yêu cầu được giao; quản lý/admin giám sát và phân công; mentor đánh giá mã và bằng chứng; sinh viên vận hành môi trường phát triển.

Must: các tính năng nền đã kế thừa, reopen có lý do, timeline, saved filters, auth/ownership, training seed, Template/HTMX, Docker/CI và minh chứng mới. Should: CSAT, thông báo trong ứng dụng, báo cáo SLA nâng cao. Could: đề xuất nhân viên theo tải. Ngoài phạm vi: SPA, ứng dụng di động, tổng đài và hệ thống thanh toán.

## User stories và tiêu chí Given/When/Then

| ID | As a / I want / So that | Given / When / Then |
|---|---|---|
| VY-US01 | Người gửi muốn tạo yêu cầu để nhóm hỗ trợ tiếp nhận | Đã đăng nhập; gửi form hợp lệ; tạo ticket gắn đúng người gửi và trả trang chi tiết |
| VY-US02 | Người gửi muốn chỉ xem yêu cầu của mình để bảo vệ dữ liệu | Có ticket của hai người; truy cập ID người khác; nhận 404 và không lộ timeline |
| VY-US03 | Nhân viên muốn thấy hàng đợi được giao để xử lý đúng trách nhiệm | Agent đã đăng nhập; mở danh sách; chỉ thấy ticket được giao |
| VY-US04 | Quản lý muốn phân công cho agent hợp lệ để điều phối | Ticket còn mở; chọn agent hoạt động; cập nhật assignee và lưu sự kiện |
| VY-US05 | Người gửi muốn mở lại yêu cầu đã đóng khi lỗi tái diễn | Ticket CLOSED thuộc người gửi; nhập lý do không rỗng; mở lại đúng một lần và lưu actor/thời gian/lý do |
| VY-US06 | Quản lý muốn mở lại yêu cầu để tiếp tục hỗ trợ | Manager/admin; reopen ticket CLOSED; giữ người tạo/ngày tạo và áp dụng chính sách SLA đã công bố |
| VY-US07 | Người xử lý muốn biết lịch sử thay đổi để hiểu bối cảnh | Có quyền xem ticket; mở chi tiết; thấy tạo/sửa/trạng thái/ưu tiên/assignment/comment/reopen theo thời gian |
| VY-US08 | Người gửi muốn xem ai đã sửa yêu cầu để truy vết | Có sự kiện cập nhật; xem timeline; hiển thị actor, before/after và thời gian; không có thao tác sửa lịch sử |
| VY-US09 | Người dùng muốn lưu bộ lọc đặt tên để mở nhanh hàng đợi | Form lọc hợp lệ; lưu tên; chỉ tài khoản đó thấy và dùng bộ lọc |
| VY-US10 | Người dùng muốn sửa/xóa bộ lọc của mình để duy trì tiện ích | Bộ lọc tồn tại; owner sửa/xóa; cập nhật đúng, người khác nhận 404 |
| VY-US11 | Người dùng muốn chọn bộ lọc mặc định để mở danh sách đúng ngữ cảnh | Nhiều bộ lọc; đặt mặc định; tối đa một default mỗi owner; query string tường minh luôn ưu tiên |
| VY-US12 | Người dùng muốn tìm và phân trang không reload để thao tác nhanh | Đang lọc; tìm kiếm HTMX/chuyển trang; chỉ thay vùng kết quả và giữ tất cả tham số lọc |
| VY-US13 | Quản lý muốn tải báo cáo nền để không chặn giao diện | Đủ quyền; yêu cầu Excel; worker tạo file, chỉ người được phép tải được |
| VY-US14 | Người dùng muốn nhận thông báo trạng thái để theo dõi tiến độ | Transaction thành công; thay trạng thái/reopen; task thông báo chỉ được queue sau commit |
| VY-US15 | Mentor muốn chạy lại kiểm thử và xem ảnh thật để đánh giá | Clone đúng revision; thực hiện guide; tìm được source/test/evidence cùng commit và trạng thái đúng |

## Quy tắc nghiệp vụ

1. Mọi đối tượng ticket dùng cùng queryset phân quyền của upstream; không suy quyền chỉ từ việc ẩn nút.
2. Reopen chỉ dành cho creator hoặc manager/admin đang hoạt động, trạng thái nguồn CLOSED, lý do 5–1000 ký tự sau trim. Lock row trong transaction để chặn gửi trùng.
3. Reopen trả IN_PROGRESS nếu assignee là agent hoạt động, ngược lại NEW và bỏ assignee không hợp lệ. Giữ nguyên created_at; không làm mới tuổi ticket nhằm né SLA. Quy tắc urgent/SLA kế thừa phải được nêu rõ, không gọi chỉ số urgent là tỷ lệ SLA cam kết.
4. Timeline dùng server time và actor từ request đã xác thực, không nhận actor hay timestamp do client tự gán. Không cung cấp endpoint sửa/xóa event riêng.
5. Bộ lọc chỉ lưu tham số đã whitelist và validate; không lưu SQL/URL tùy ý; owner lấy từ session/token. Một default mỗi owner bằng constraint database và transaction.
6. Dữ liệu training có tên hư cấu, idempotent, chỉ chạy development/test. Không dùng dữ liệu seed như minh chứng lịch sử thực tập.

## Yêu cầu phi chức năng và cách đo

- XSS: template escape, không render reason/filter name bằng safe HTML.
- CSRF: mọi POST web/HTMX có token và kiểm thử client enforce_csrf_checks.
- Hiệu năng: 20 dòng/trang; đo query count và response trên tập cùng kích thước; mốc 500ms từ ví dụ giáo trình là mục tiêu cần đo, chưa tuyên bố đạt.
- Bảo trì: nghiệp vụ dùng service và constraints; API/web cùng chính sách.
- Accessibility: focus rõ, label form, semantic landmarks và kích thước 375–1920px.
- Vận hành: backup/restore trước schema change trên database riêng; CI giữ log/coverage; không bypass review.

## Những xác nhận còn thiếu

Chưa có buổi phỏng vấn có biên bản, mentor duyệt MVP hoặc review thiết kế độc lập. Đặc tả mở rộng SLA là đề xuất kỹ thuật; cần mentor xác nhận để được coi là yêu cầu đã nghiệm thu.
