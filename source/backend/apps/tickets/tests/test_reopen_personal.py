from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch

import pytest
from django.core.exceptions import PermissionDenied
from django.db import connections
from django.test import Client
from django.urls import reverse

from apps.accounts.models import User
from apps.tickets import services
from apps.tickets.models import Ticket

pytestmark = pytest.mark.django_db


def close_for_test(ticket):
    ticket.status = Ticket.Status.CLOSED
    ticket.save(update_fields=["status"])
    return ticket


def test_owner_reopens_once_preserving_sla_age(requester, ticket):
    close_for_test(ticket)
    created_at = ticket.created_at
    reopened = services.reopen_ticket(ticket.pk, requester, "Lỗi vẫn tái diễn")
    assert reopened.status == Ticket.Status.NEW
    assert reopened.created_at == created_at
    assert reopened.activities.first().actor_id == requester.pk
    assert reopened.activities.first().reason == "Lỗi vẫn tái diễn"
    with pytest.raises(services.ReopenStateError):
        services.reopen_ticket(ticket.pk, requester, "Gửi lại yêu cầu")
    assert reopened.activities.filter(action="reopened").count() == 1


def test_manager_keeps_only_an_active_agent(manager, agent, ticket):
    ticket.assignee = agent
    ticket.save(update_fields=["assignee"])
    close_for_test(ticket)
    result = services.reopen_ticket(ticket.pk, manager, "Cần kiểm tra thêm")
    assert result.status == Ticket.Status.IN_PROGRESS and result.assignee_id == agent.pk
    close_for_test(result)
    agent.is_active = False
    agent.save()
    result = services.reopen_ticket(ticket.pk, manager, "Nhân viên cũ đã nghỉ")
    assert result.status == Ticket.Status.NEW and result.assignee_id is None


@pytest.mark.parametrize("reason", ["", "   ", "abcd", "x" * 1001])
def test_reason_is_validated(requester, ticket, reason):
    close_for_test(ticket)
    with pytest.raises(services.TicketServiceError):
        services.reopen_ticket(ticket.pk, requester, reason)
    ticket.refresh_from_db()
    assert ticket.is_closed


def test_inactive_and_unrelated_actors_are_denied(other_requester, requester, ticket):
    close_for_test(ticket)
    with pytest.raises(PermissionDenied):
        services.reopen_ticket(ticket.pk, other_requester, "Không phải yêu cầu của tôi")
    requester.is_active = False
    with pytest.raises(PermissionDenied):
        services.reopen_ticket(ticket.pk, requester, "Tài khoản ngừng hoạt động")


def test_api_owner_and_foreign_visibility(api_as, requester, other_requester, ticket):
    close_for_test(ticket)
    url = f"/api/tickets/{ticket.pk}/reopen/"
    assert api_as(other_requester).post(url, {"reason": "Lý do hợp lệ"}).status_code == 404
    assert api_as(requester).post(url, {"reason": ""}).status_code == 400
    assert api_as(requester).post(url, {"reason": "Lý do hợp lệ"}).status_code == 200
    assert api_as(requester).post(url, {"reason": "Lý do hợp lệ"}).status_code == 409


def test_generic_api_cannot_bypass_reason(api_as, manager, ticket):
    close_for_test(ticket)
    api = api_as(manager)
    assert api.patch(f"/api/tickets/{ticket.pk}/", {"status": "NEW"}).status_code == 400
    assert api.patch(f"/api/tickets/{ticket.pk}/status/", {"status": "NEW"}).status_code == 409
    assert not ticket.activities.filter(action="reopened").exists()


def test_web_reopen_requires_csrf(requester, ticket):
    close_for_test(ticket)
    client = Client(enforce_csrf_checks=True)
    client.force_login(requester)
    url = reverse("tickets:reopen", args=[ticket.pk])
    assert client.post(url, {"reason": "Lý do hợp lệ"}).status_code == 403
    response = client.get(reverse("tickets:detail", args=[ticket.pk]))
    assert response.status_code == 200
    token = client.cookies["csrftoken"].value
    assert (
        client.post(url, {"reason": "Lý do hợp lệ", "csrfmiddlewaretoken": token}).status_code
        == 302
    )


def test_reopen_notification_runs_after_commit(
    requester, ticket, django_capture_on_commit_callbacks
):
    close_for_test(ticket)
    with patch("apps.tickets.tasks.notify_status_changed.delay") as send:
        with django_capture_on_commit_callbacks(execute=True):
            services.reopen_ticket(ticket.pk, requester, "Lỗi lại xuất hiện")
            send.assert_not_called()
        send.assert_called_once_with(ticket.pk, "CLOSED", "NEW")


def test_reopen_reason_is_escaped_in_detail(client, requester, ticket):
    close_for_test(ticket)
    services.reopen_ticket(ticket.pk, requester, '<script>alert("xss")</script>')
    client.force_login(requester)
    response = client.get(reverse("tickets:detail", args=[ticket.pk]))
    assert response.status_code == 200
    html = response.content.decode()
    assert "&lt;script&gt;" in html
    assert '<script>alert("xss")</script>' not in html


@pytest.mark.django_db(transaction=True)
def test_concurrent_reopen_has_one_event(requester, ticket):
    close_for_test(ticket)
    barrier = Barrier(2)

    def attempt():
        try:
            actor = User.objects.get(pk=requester.pk)
            barrier.wait(timeout=10)
            try:
                services.reopen_ticket(ticket.pk, actor, "Kiểm tra gửi đồng thời")
                return "ok"
            except services.ReopenStateError:
                return "conflict"
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: attempt(), range(2)))
    assert sorted(results) == ["conflict", "ok"]
    assert ticket.activities.filter(action="reopened").count() == 1
