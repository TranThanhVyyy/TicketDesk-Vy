"""Create repeatable fictional training data in an explicitly development database.

The command refuses production settings and requires TRAINING_PASSWORD from the
environment. It uses a private username prefix so existing application records
are never overwritten or deleted.
"""

import os
from random import Random

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.accounts.models import User

from ...models import Category, Comment, Ticket

PREFIX = "vy_training_"
DEPARTMENTS = (
    "Kỹ thuật",
    "Tài chính",
    "Nhân sự",
    "Kinh doanh",
    "Vận hành",
    "Pháp chế",
    "Marketing",
)
CATEGORIES = (
    "Tài khoản",
    "Mạng",
    "Phần cứng",
    "Phần mềm",
    "Email",
    "In ấn",
    "Bảo mật",
    "VPN",
    "Cơ sở vật chất",
    "Khác",
)
SUBJECTS = (
    "Không đăng nhập được",
    "Thiết bị cần kiểm tra",
    "Kết nối chập chờn",
    "Cần cấp quyền",
    "Ứng dụng báo lỗi",
)


class Command(BaseCommand):
    help = "Seed dữ liệu hư cấu cho đánh giá cục bộ; không xóa dữ liệu hiện có."

    def add_arguments(self, parser):
        parser.add_argument("--tickets", type=int, default=140)
        parser.add_argument("--seed", type=int, default=183137)

    @transaction.atomic
    def handle(self, *args, tickets, seed, **options):
        settings_module = os.environ.get("DJANGO_SETTINGS_MODULE", "")
        if settings_module.endswith("prod") or (
            not settings.DEBUG and not settings_module.endswith("test")
        ):
            raise CommandError("Training seed chỉ chạy khi DEBUG=True hoặc settings test.")
        password = os.environ.get("TRAINING_PASSWORD", "")
        if len(password) < 12:
            raise CommandError(
                "Đặt TRAINING_PASSWORD (ít nhất 12 ký tự) trong môi trường hiện tại."
            )
        if not 100 <= tickets <= 200:
            raise CommandError("--tickets phải trong khoảng 100 đến 200.")
        rng = Random(seed)
        users = []

        def account(username, role, email):
            user, created = User.objects.get_or_create(
                username=PREFIX + username,
                defaults={"role": role, "email": email, "first_name": username.title()},
            )
            if created:
                user.set_password(password)
                user.save(update_fields=["password"])
            return user

        users.append(account("admin", User.Role.ADMIN, "admin@training.ticketdesk.local"))
        users.extend(
            account(f"manager{i}", User.Role.MANAGER, f"manager{i}@training.ticketdesk.local")
            for i in range(1, 3)
        )
        users.extend(
            account(f"agent{i}", User.Role.SUPPORT_AGENT, f"agent{i}@training.ticketdesk.local")
            for i in range(1, 6)
        )
        users.extend(
            account(
                f"requester{i:02d}",
                User.Role.REQUESTER,
                f"requester{i:02d}@training.ticketdesk.local",
            )
            for i in range(1, 16)
        )
        categories = [
            Category.objects.get_or_create(name=f"{PREFIX}{name}")[0] for name in CATEGORIES
        ]
        requesters = users[3 + 5 :]
        agents = users[3:8]
        created = 0
        for index in range(tickets):
            title = f"{PREFIX}{rng.choice(SUBJECTS)} #{index + 1:03d}"
            ticket, was_created = Ticket.objects.get_or_create(
                title=title,
                defaults={
                    "description": (
                        "Tình huống hư cấu phục vụ kiểm thử nội bộ, không phải lịch sử thực tập."
                    ),
                    "category": rng.choice(categories),
                    "created_by": rng.choice(requesters),
                    "assignee": rng.choice(agents),
                    "status": rng.choice(Ticket.Status.values),
                    "priority": rng.choice(Ticket.Priority.values),
                },
            )
            if was_created:
                Comment.objects.create(
                    ticket=ticket, author=rng.choice(agents), content="Đã tiếp nhận để kiểm tra."
                )
                created += 1
        self.stdout.write(
            self.style.SUCCESS(
                f"Training seed ready: {len(users)} accounts, {created} new tickets, "
                f"{len(categories)} categories."
            )
        )
