from unittest.mock import patch

import pytest
from django.db import transaction
from django.urls import reverse

from apps.tickets.models import Ticket, TicketActivity
from config.audit_actor import current_actor

pytestmark = pytest.mark.django_db


def test_creation_and_changed_fields_are_recorded(ticket):
    created = ticket.activities.get()
    assert created.action == "created" and created.actor_id == ticket.created_by_id
    ticket.priority = Ticket.Priority.HIGH
    ticket.save(update_fields=["priority"])
    event = ticket.activities.first()
    assert event.before == {"priority": 2}
    assert event.after == {"priority": 3}
    ticket.save(update_fields=["priority"])
    assert ticket.activities.count() == 2


def test_partial_save_records_only_persisted_fields(ticket):
    ticket.title = "Unsaved title must not appear in history"
    ticket.priority = 3
    ticket.save(update_fields=["priority"])
    assert ticket.activities.first().after == {"priority": 3}


def test_web_actor_and_comment_are_recorded(client, requester, ticket):
    client.force_login(requester)
    response = client.post(reverse("tickets:detail", args=[ticket.pk]), {"content": "Đã kiểm tra"})
    assert response.status_code == 302
    event = ticket.activities.first()
    assert event.action == "commented" and event.actor_id == requester.pk


def test_foreign_user_cannot_read_activity(api_as, other_requester, ticket):
    response = api_as(other_requester).get(f"/api/tickets/{ticket.pk}/activity/")
    assert response.status_code == 404


def test_owner_can_read_but_cannot_modify_activity(api_as, requester, ticket):
    api = api_as(requester)
    assert api.get(f"/api/tickets/{ticket.pk}/activity/").status_code == 200
    assert api.post(f"/api/tickets/{ticket.pk}/activity/", {}).status_code == 405


def test_api_update_uses_authenticated_actor_and_clears_context(api_as, manager, ticket):
    response = api_as(manager).patch(f"/api/tickets/{ticket.pk}/", {"priority": 3}, format="json")
    assert response.status_code == 200
    assert ticket.activities.first().actor_id == manager.pk
    assert current_actor() is None


def test_event_failure_rolls_back_ticket_change(ticket):
    with pytest.raises(ValueError), transaction.atomic():
        with patch.object(TicketActivity, "save", side_effect=ValueError("audit failed")):
            ticket.priority = 3
            ticket.save(update_fields=["priority"])
    ticket.refresh_from_db()
    assert ticket.priority == 2
