from __future__ import annotations

from typing import TYPE_CHECKING

from django.conf import settings
from django.core.validators import FileExtensionValidator
from django.db import models, transaction

from .validators import ALLOWED_ATTACHMENT_EXTENSIONS, validate_file_size

if TYPE_CHECKING:
    from apps.accounts.models import User


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class Ticket(models.Model):
    _audit_actor: User | None = None
    _audit_action: str = ""
    _audit_reason: str = ""

    class Status(models.TextChoices):
        NEW = "NEW", "New"
        IN_PROGRESS = "IN_PROGRESS", "In progress"
        RESOLVED = "RESOLVED", "Resolved"
        CLOSED = "CLOSED", "Closed"

    class Priority(models.IntegerChoices):
        LOW = 1, "Low"
        MEDIUM = 2, "Medium"
        HIGH = 3, "High"

    title = models.CharField(max_length=200)
    description = models.TextField()
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
    )
    priority = models.IntegerField(
        choices=Priority.choices,
        default=Priority.MEDIUM,
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="tickets",
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="created_tickets",
    )
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_tickets",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            # Week 5: composite indexes matching the real list queries
            # ("tickets with status X, newest first", "my tickets, newest first").
            # ticket_status_created_idx also covers plain "WHERE status = ...".
            models.Index(fields=["status", "-created_at"], name="ticket_status_created_idx"),
            models.Index(fields=["created_by", "-created_at"], name="ticket_creator_created_idx"),
            models.Index(fields=["assignee", "status"], name="ticket_assignee_status_idx"),
            models.Index(fields=["priority"], name="ticket_priority_idx"),
            models.Index(fields=["created_at"], name="ticket_created_idx"),
        ]
        constraints = [
            # Enforced by PostgreSQL itself, not only by forms/serializers.
            models.CheckConstraint(condition=~models.Q(title=""), name="ticket_title_not_empty"),
            models.CheckConstraint(
                condition=models.Q(priority__in=[1, 2, 3]), name="ticket_priority_valid"
            ),
        ]

    def __str__(self):
        return f"#{self.pk} {self.title}"

    def save(self, *args, **kwargs):
        # Persist the ticket and its audit event together, including form/API saves.
        with transaction.atomic():
            return super().save(*args, **kwargs)

    @property
    def is_closed(self):
        return self.status == self.Status.CLOSED

    # Tuần 8: nhớ trạng thái / người xử lý lúc đọc từ DB, để signal post_save biết
    # cái gì vừa đổi (đổi trạng thái → email người gửi, gán mới → email nhân viên).
    # Mọi đường sửa ticket (service, form web, serializer API) đều đi qua save().
    @classmethod
    def from_db(cls, db, field_names, values, *args, **kwargs):
        instance = super().from_db(db, field_names, values, *args, **kwargs)
        instance.remember_state()
        return instance

    def remember_state(self):
        self._loaded_status = self.__dict__.get("status")
        self._loaded_assignee_id = self.__dict__.get("assignee_id")


class Comment(models.Model):
    ticket = models.ForeignKey(
        Ticket,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
        indexes = [models.Index(fields=["ticket", "created_at"], name="comment_ticket_created_idx")]

    def __str__(self):
        return f"Comment #{self.pk} on ticket #{self.ticket_id}"

    def save(self, *args, **kwargs):
        with transaction.atomic():
            return super().save(*args, **kwargs)


class Attachment(models.Model):
    class FileType(models.TextChoices):
        IMAGE = "image", "Image"
        AUDIO = "audio", "Audio"
        DOCUMENT = "document", "Document"

    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="attachments")
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="uploaded_attachments",
    )
    file = models.FileField(
        upload_to="attachments/%Y/%m/",
        validators=[
            FileExtensionValidator(allowed_extensions=ALLOWED_ATTACHMENT_EXTENSIONS),
            validate_file_size,
        ],
    )
    file_type = models.CharField(max_length=20, choices=FileType.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Attachment #{self.pk} on ticket #{self.ticket_id}"


class TicketExport(models.Model):
    """Một lần xuất danh sách ticket ra Excel, chạy nền bằng Celery (tuần 8).

    Người dùng tạo yêu cầu → nhận ngay id → task ghi file → trạng thái DONE → tải về.
    """

    class Status(models.TextChoices):
        PENDING = "PENDING", "Đang chờ"
        RUNNING = "RUNNING", "Đang xuất"
        DONE = "DONE", "Hoàn tất"
        FAILED = "FAILED", "Lỗi"

    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ticket_exports"
    )
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    # Bộ lọc lúc yêu cầu (status, priority, category, search…), áp lại khi task chạy.
    params = models.JSONField(default=dict, blank=True)
    file = models.FileField(upload_to="exports/%Y/%m/", blank=True)
    row_count = models.PositiveIntegerField(null=True, blank=True)
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Export #{self.pk} ({self.status})"

    @property
    def is_finished(self):
        return self.status in (self.Status.DONE, self.Status.FAILED)


class TicketActivity(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name="activities")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=32)
    before = models.JSONField(default=dict, blank=True)
    after = models.JSONField(default=dict, blank=True)
    reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        indexes = [models.Index(fields=["ticket", "-created_at"], name="activity_ticket_time_idx")]

    def __str__(self):
        return f"{self.action} on ticket #{self.ticket_id}"


class SavedFilter(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="saved_filters"
    )
    name = models.CharField(max_length=80)
    params = models.JSONField(default=dict, blank=True)
    is_default = models.BooleanField(default=False)

    class Meta:
        ordering = ["name", "pk"]
        constraints = [
            models.UniqueConstraint(fields=["owner", "name"], name="filter_owner_name_unique"),
            models.UniqueConstraint(
                fields=["owner"],
                condition=models.Q(is_default=True),
                name="filter_one_default_per_owner",
            ),
        ]

    def __str__(self):
        return self.name
