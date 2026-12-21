from datetime import timedelta

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.tickets.exports import filter_tickets
from apps.tickets.filtering import apply_ticket_filters, normalise_params
from apps.tickets.forms import TicketFilterForm
from apps.tickets.models import SavedFilter, Ticket, TicketExport
from apps.tickets.saved_filters import store_filter

pytestmark = pytest.mark.django_db


def test_names_are_unique_per_owner_and_default_is_replaced(requester, other_requester):
    first = store_filter(requester, name="  Khẩn cấp  ", params={"priority": 3}, is_default=True)
    second = store_filter(requester, name="Đang chờ", params={"status": "NEW"}, is_default=True)
    first.refresh_from_db()
    assert first.name == "Khẩn cấp" and not first.is_default and second.is_default
    with pytest.raises(ValidationError):
        store_filter(requester, name="Khẩn cấp", params={})
    store_filter(other_requester, name="Khẩn cấp", params={}, is_default=True)
    assert SavedFilter.objects.filter(is_default=True).count() == 2
    with transaction.atomic(), pytest.raises(IntegrityError):
        SavedFilter.objects.create(owner=requester, name="Bộ lọc thứ ba", is_default=True)


@pytest.mark.parametrize(
    "params",
    [
        [],
        {"owner": 1},
        {"q": ["x"]},
        {"status": "BAD"},
        {"created_after": "2026-12-22", "created_before": "2026-12-21"},
        {"category": 999999},
    ],
)
def test_invalid_parameters_are_not_stored(requester, params):
    with pytest.raises(ValidationError):
        store_filter(requester, name="Sai", params=params)
    assert not SavedFilter.objects.exists()


def test_api_crud_is_private_and_protected(api_as, requester, other_requester):
    api = api_as(requester)
    response = api.post("/api/saved-filters/", {"name": "Của tôi"}, format="json")
    assert response.status_code == 201 and response.data["params"] == {}
    url = f"/api/saved-filters/{response.data['id']}/"
    other = api_as(other_requester)
    assert other.get(url).status_code == 404
    assert other.patch(url, {"name": "Chiếm quyền"}).status_code == 404
    assert other.delete(url).status_code == 404
    api = api_as(requester)
    assert api.patch(url, {"owner": other_requester.pk}).status_code == 400
    assert api.patch(url, {"params": {"priority": "3"}}, format="json").status_code == 200
    assert api.delete(url).status_code == 204


def test_default_applies_but_clear_and_foreign_filters_are_safe(
    client, requester, other_requester, ticket
):
    item = store_filter(requester, name="Đã đóng", params={"status": "CLOSED"}, is_default=True)
    foreign = store_filter(other_requester, name="Riêng tư", params={})
    client.force_login(requester)
    url = reverse("tickets:list")
    response = client.get(url)
    assert list(response.context["tickets"]) == []
    assert response.context["filter_values"]["status"] == "CLOSED"
    assert ticket in client.get(url, {"all": 1}).context["tickets"]
    assert client.get(url, {"saved_filter": foreign.pk}).status_code == 404
    assert client.get(url, {"saved_filter": "bad"}).status_code == 404
    assert client.get(url, {"saved_filter": item.pk}, HTTP_HX_REQUEST="true").status_code == 200


def test_date_bounds_category_and_search_are_consistent(requester, ticket):
    today = timezone.localdate()
    params = normalise_params(
        {
            "q": ticket.title,
            "category": ticket.category_id,
            "created_after": today.isoformat(),
            "created_before": today.isoformat(),
            "ordering": "priority",
        }
    )
    form = TicketFilterForm(params)
    assert form.is_valid()
    assert list(apply_ticket_filters(Ticket.objects.all(), form.cleaned_data)) == [ticket]
    params["created_before"] = (today - timedelta(days=1)).isoformat()
    assert not TicketFilterForm(params).is_valid()
    export = {
        "search": ticket.title,
        "category": ticket.category_id,
        "created_after": today.isoformat(),
    }
    assert list(filter_tickets(requester, export)) == [ticket]


def test_web_crud_requires_csrf_and_ownership(client, requester, other_requester):
    item = store_filter(requester, name="Lọc riêng", params={})
    client.force_login(other_requester)
    assert (
        client.post(reverse("tickets:filter-edit", args=[item.pk]), {"name": "Khác"}).status_code
        == 404
    )
    assert client.post(reverse("tickets:filter-delete", args=[item.pk])).status_code == 404
    csrf = Client(enforce_csrf_checks=True)
    csrf.force_login(requester)
    assert csrf.post(reverse("tickets:filter-delete", args=[item.pk])).status_code == 403
    client.force_login(requester)
    assert (
        client.post(reverse("tickets:filter-create"), {"name": "Mới", "status": "NEW"}).status_code
        == 302
    )
    assert (
        client.post(reverse("tickets:filter-edit", args=[item.pk]), {"name": "Đổi tên"}).status_code
        == 302
    )
    assert client.post(reverse("tickets:filter-delete", args=[item.pk])).status_code == 302


def test_invalid_export_does_not_create_job(client, requester):
    client.force_login(requester)
    assert client.post(reverse("tickets:exports"), {"status": "BAD"}).status_code == 400
    assert not TicketExport.objects.exists()


def test_filter_errors_are_visible_in_partial(client, requester):
    client.force_login(requester)
    response = client.get(reverse("tickets:list"), {"priority": "99"}, HTTP_HX_REQUEST="true")
    assert b'role="alert"' in response.content
