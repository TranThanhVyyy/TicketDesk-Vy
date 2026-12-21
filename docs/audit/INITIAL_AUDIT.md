# Kiểm tra ban đầu — 21/12/2026

Root: `C:/TranThanhVy/TicketDesk/TicketDesk`. Ban đầu `main` chưa có commit, 319 tệp không bị ignore đang untracked. GitHub CLI xác thực tài khoản TranThanhVyyy, quyền ADMIN trên TicketDesk-Vy; repository đích chưa có branch. Không cấu hình lại remote hoặc đăng nhập.

Đối chiếu blob với upstream/main: 10 tệp khác nội dung, không có tệp local-only, thiếu 20 tệp upstream (bao gồm workflow CI, kiểm thử/tài liệu tuần 10 và cache/lock kế thừa). Khôi phục những tệp còn thiếu từ commit nguồn, không ghi đè `.env`, database hoặc sửa repository cũ.

Quét sơ bộ tệp văn bản không phát hiện token GitHub, AWS access key hoặc private key theo các mẫu đã dùng. Kiểm tra XML trong 9 DOCX và 1 XLSX không thấy các mẫu đó. Ảnh và binary cần đánh giá nội dung riêng; không suy ra an toàn tuyệt đối từ regex.

Gitleaks 8.30.1 phát hiện đúng một cảnh báo lịch sử: placeholder tiếng Việt ở `.env.example:13` trong commit 35b5c81. Đã đối chiếu nội dung với Git object và giới hạn ngoại lệ đúng fingerprint, không bỏ qua file hoặc toàn bộ quy tắc.

Docker ban đầu chưa chạy; virtualenv được sao chép tham chiếu đường dẫn Python trên máy ASUS và không dùng được. Cần môi trường Linux/Docker độc lập để đo baseline. Chưa công nhận kết quả 255 test/95% của upstream là kết quả chạy của sinh viên.
