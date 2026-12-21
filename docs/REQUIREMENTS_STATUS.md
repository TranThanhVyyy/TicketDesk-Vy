# Trạng thái yêu cầu cá nhân

Nguồn trạng thái là [RTM CSV](REQUIREMENTS_TRACEABILITY.csv), không dùng tỷ lệ MUST của repository ticket cũ.

Kế thừa có source không đồng nghĩa với phần tự phát triển hoặc đã nghiệm thu cá nhân. Kết quả đo ban đầu: 258 passed, 4 expected failures, 95% coverage; không gọi xfail là PASS. Docker runtime, healthz, check và migration check đã chạy thành công trên PostgreSQL riêng.

Các yêu cầu phỏng vấn, thiết kế duyệt, 2 review PR của đồng đội/mentor và approval độc lập chưa có. Các tính năng mở rộng chưa triển khai được đánh dấu NOT_VERIFIED, không đếm vào PASS. CI của PR #1 đang chạy cho head mới nhất; xem GitHub thay vì suy luận từ local.
