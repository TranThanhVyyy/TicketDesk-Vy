import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


def test_htmx_comment_updates_timeline_with_server_actor(client, requester, ticket):
    client.force_login(requester)
    response = client.post(
        reverse("tickets:detail", args=[ticket.pk]),
        {
            "content": "Đã kiểm tra lại kết nối",
            "actor": 999999,
        },
        HTTP_HX_REQUEST="true",
    )
    assert response.status_code == 200
    assert b'hx-swap-oob="outerHTML"' in response.content
    event = ticket.activities.get(action="commented")
    assert event.actor_id == requester.pk


def test_foreign_comment_cannot_create_event(client, other_requester, ticket):
    client.force_login(other_requester)
    before = ticket.activities.count()
    assert (
        client.post(
            reverse("tickets:detail", args=[ticket.pk]),
            {
                "content": "Không được phép",
            },
            HTTP_HX_REQUEST="true",
        ).status_code
        == 404
    )
    assert ticket.activities.count() == before


def test_anonymous_web_redirects_and_api_denies(client, api, ticket):
    assert client.get(reverse("tickets:detail", args=[ticket.pk])).status_code == 302
    assert api.get(f"/api/tickets/{ticket.pk}/activity/").status_code in (401, 403)
