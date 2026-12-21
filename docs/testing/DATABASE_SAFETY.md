# Cách ly dữ liệu và xác minh backup

Ngày thực hiện: 21/12/2026. Docker project mới `ticketdesk-vy`, volume `ticketdesk-vy_postgres_data`, database `ticketdesk_vy`. Không dùng các volume/database của repository cũ.

Trước khi migrate/seed lần đầu, đã chạy `pg_dump -Fc` và `pg_restore --exit-on-error` sang database riêng `ticketdesk_vy_restore_audit`. Cả hai kết thúc exit 0. Snapshot này là database mới còn rỗng, không phải backup dữ liệu doanh nghiệp hoặc database của người dùng.

Backup local (đã được gitignore): `backup/vy-before-migrations.dump`.
SHA256: `1CEAFDE337909E35366B6AFCEEB76B9268AC197ACA38CB99136013B47B84B47D`.

Trước migration tính năng tiếp theo cần tạo dump mới sau khi đã có baseline schema/dữ liệu, restore sang database audit khác, rồi mới áp dụng migration. Không sử dụng snapshot rỗng này để tuyên bố bảo toàn được dữ liệu thêm sau đó.
