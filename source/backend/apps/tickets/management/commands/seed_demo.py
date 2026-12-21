"""Create demo accounts (one per role) plus a few readable tickets.

    python manage.py seed_demo
    python manage.py seed_demo --password "AnotherPass1!"

Idempotent: running it twice does not duplicate users or tickets.
"""

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.accounts.models import User
from apps.tickets.models import Category, Comment, Ticket

DEMO_USERS = [
    ("admin", User.Role.ADMIN),
    ("manager", User.Role.MANAGER),
    ("agent1", User.Role.SUPPORT_AGENT),
    ("agent2", User.Role.SUPPORT_AGENT),
    ("customer1", User.Role.REQUESTER),
    ("customer2", User.Role.REQUESTER),
]

DEMO_TICKETS = [
    (
        "Không đăng nhập được email công ty",
        "Tài khoản",
        "customer1",
        "agent1",
        Ticket.Status.IN_PROGRESS,
        3,
    ),
    ("Máy in tầng 2 bị kẹt giấy", "Phần cứng", "customer1", None, Ticket.Status.NEW, 2),
    ("Wifi phòng họp chập chờn", "Mạng", "customer2", "agent2", Ticket.Status.RESOLVED, 2),
    ("Cài đặt phần mềm kế toán", "Phần mềm", "customer2", "agent1", Ticket.Status.CLOSED, 1),
    ("Màn hình laptop bị sọc", "Phần cứng", "customer2", None, Ticket.Status.NEW, 3),
]


class Command(BaseCommand):
    help = "Tạo tài khoản demo cho từng vai trò và vài ticket mẫu."

    def add_arguments(self, parser):
        parser.add_argument("--password")

    @transaction.atomic
    def handle(self, *args, password=None, **options):
        if password is None:
            if settings.SETTINGS_MODULE.endswith("test"):
                password = "Demo@12345"  # compatibility fixture only; never shown in UI
            else:
                raise CommandError(
                    "Đặt --password; không có mật khẩu mặc định ở môi trường chạy thật."
                )
        users = {}
        for username, role in DEMO_USERS:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={"role": role, "email": f"{username}@ticketdesk.local"},
            )
            if created:
                user.set_password(password)
                user.save()
            users[username] = user

        for title, category_name, creator, assignee, status, priority in DEMO_TICKETS:
            category, _ = Category.objects.get_or_create(name=category_name)
            ticket, created = Ticket.objects.get_or_create(
                title=title,
                defaults={
                    "description": f"Mô tả chi tiết: {title.lower()}.",
                    "category": category,
                    "created_by": users[creator],
                    "assignee": users[assignee] if assignee else None,
                    "status": status,
                    "priority": priority,
                },
            )
            if created and assignee:
                Comment.objects.create(
                    ticket=ticket, author=users[assignee], content="Đã tiếp nhận, đang kiểm tra."
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Đã sẵn sàng {len(DEMO_USERS)} tài khoản demo (mật khẩu: {password}) "
                f"và {len(DEMO_TICKETS)} ticket mẫu."
            )
        )
