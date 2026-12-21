"""Business operations on tickets that touch several fields or rows.

Views (web and API) call these functions instead of editing the model directly,
so the locking and validation rules live in one place.
"""

import logging
from functools import partial

from django.core.exceptions import PermissionDenied
from django.db import transaction

from apps.accounts.models import User

from .models import Comment, Ticket

logger = logging.getLogger(__name__)


class TicketServiceError(Exception):
    """Base class for business-rule violations raised by this module."""


class TicketClosedError(TicketServiceError):
    pass


class InvalidAssigneeError(TicketServiceError):
    pass


class ReopenStateError(TicketServiceError):
    pass


@transaction.atomic
def reopen_ticket(ticket_id: int, actor: User, reason: str) -> Ticket:
    from .api.permissions import is_manager

    if not actor.is_authenticated or not actor.is_active:
        raise PermissionDenied("Tài khoản không có quyền mở lại yêu cầu.")
    reason = reason.strip() if isinstance(reason, str) else ""
    if not 5 <= len(reason) <= 1000:
        raise TicketServiceError("Lý do cần từ 5 đến 1000 ký tự.")
    ticket = Ticket.objects.select_for_update().get(pk=ticket_id)
    if not (is_manager(actor) or ticket.created_by_id == actor.pk):
        raise PermissionDenied("Chỉ người tạo hoặc quản lý được mở lại yêu cầu.")
    if ticket.status != Ticket.Status.CLOSED:
        raise ReopenStateError("Chỉ yêu cầu đã đóng mới được mở lại.")
    agent = ticket.assignee
    if agent and agent.is_active and agent.role == User.Role.SUPPORT_AGENT:
        ticket.status = Ticket.Status.IN_PROGRESS
    else:
        ticket.status = Ticket.Status.NEW
        ticket.assignee = None
    ticket._audit_actor = actor
    ticket._audit_action = "reopened"
    ticket._audit_reason = reason
    ticket.save(update_fields=["status", "assignee", "updated_at"])
    return ticket


@transaction.atomic
def assign_ticket(ticket_id: int, agent: User) -> Ticket:
    """Assign a ticket to a support agent.

    select_for_update() locks the ticket row until the transaction ends, so two
    managers assigning the same ticket at the same moment are serialised instead
    of silently overwriting each other.
    """
    if agent.role != User.Role.SUPPORT_AGENT or not agent.is_active:
        raise InvalidAssigneeError("Người được gán phải là nhân viên hỗ trợ đang hoạt động.")

    ticket = Ticket.objects.select_for_update().get(pk=ticket_id)
    if ticket.status == Ticket.Status.CLOSED:
        raise TicketClosedError("Ticket đã đóng, không thể gán.")

    ticket.assignee = agent
    update_fields = ["assignee", "updated_at"]
    if ticket.status == Ticket.Status.NEW:
        ticket.status = Ticket.Status.IN_PROGRESS
        update_fields.append("status")
    ticket.save(update_fields=update_fields)
    return ticket


@transaction.atomic
def close_ticket(ticket_id: int) -> Ticket:
    """Đóng ticket. Ticket đã đóng thì báo lỗi thay vì lặng lẽ không làm gì."""
    ticket = Ticket.objects.select_for_update().get(pk=ticket_id)
    if ticket.status == Ticket.Status.CLOSED:
        raise TicketClosedError("Ticket đã đóng.")
    ticket.status = Ticket.Status.CLOSED
    ticket.save(update_fields=["status", "updated_at"])
    return ticket


@transaction.atomic
def change_status(ticket_id: int, new_status: str) -> Ticket:
    ticket = Ticket.objects.select_for_update().get(pk=ticket_id)
    if ticket.status == Ticket.Status.CLOSED and new_status != Ticket.Status.CLOSED:
        raise TicketClosedError("Dùng thao tác mở lại và nhập lý do cho yêu cầu đã đóng.")
    ticket.status = new_status
    ticket.save(update_fields=["status", "updated_at"])
    return ticket


@transaction.atomic
def add_comment(ticket: Ticket, author: User, content: str) -> Comment:
    """Create a comment and bump the ticket's updated_at in the same transaction."""
    comment = Comment.objects.create(ticket=ticket, author=author, content=content)
    Ticket.objects.filter(pk=ticket.pk).update(updated_at=comment.created_at)
    return comment


def _delete_stored_file(storage, name):
    try:
        storage.delete(name)
    except Exception:
        logger.exception("Could not delete ticket attachment object %s", name)


def delete_ticket(ticket: Ticket) -> None:
    """Delete a ticket; its attachment files are removed only after the commit succeeds."""
    stored_files = [(item.file.storage, item.file.name) for item in ticket.attachments.all()]
    with transaction.atomic():
        ticket.delete()
        for storage, name in stored_files:
            transaction.on_commit(partial(_delete_stored_file, storage, name))
