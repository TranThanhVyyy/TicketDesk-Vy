import pytest
from django.urls import reverse

pytestmark = pytest.mark.django_db


def test_personal_routes_have_openapi_contract(api):
    response = api.get("/api/schema/", HTTP_ACCEPT="application/vnd.oai.openapi+json")
    assert response.status_code == 200
    schema = response.json()
    assert "get" in schema["paths"]["/api/tickets/{id}/activity/"]
    assert "post" in schema["paths"]["/api/tickets/{id}/reopen/"]
    assert "patch" in schema["paths"]["/api/saved-filters/{id}/"]
    assert "TicketActivity" in schema["components"]["schemas"]


def test_activity_has_typed_actor_and_server_time(api_as, requester, ticket):
    row = api_as(requester).get(f"/api/tickets/{ticket.pk}/activity/").data[0]
    assert row["actor_username"] == requester.username
    assert row["created_at"] and row["action"] == "created"
    assert "email" not in row and "password" not in row


def test_extreme_filter_values_do_not_return_500(client, requester):
    client.force_login(requester)
    response = client.get(reverse("tickets:list"), {"created_before": "9999-12-31"})
    assert response.status_code == 200 and response.context["filter_form"].errors
    assert client.get(reverse("tickets:list"), {"saved_filter": "9" * 100}).status_code == 404
