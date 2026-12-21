"""Reproducible 10k-row benchmark. Only pytest's isolated database is modified."""

import json
from time import perf_counter

import pytest
from django.db import connection
from django.test import RequestFactory
from django.test.utils import CaptureQueriesContext

from apps.tickets.models import Ticket
from apps.tickets.views import TicketListView

pytestmark = pytest.mark.django_db


def test_10000_rows_list_query_growth_is_bounded(manager, requester, category):
    # Bulk insert is deliberate synthetic load, not a historical activity audit.
    Ticket.objects.bulk_create(
        [
            Ticket(
                title=f"Kiểm tra tải {index:05d}",
                description="Dữ liệu đo trong database pytest",
                category=category,
                created_by=requester,
                status="NEW",
                priority=2,
            )
            for index in range(10000)
        ],
        batch_size=1000,
    )
    assert Ticket.objects.count() == 10000
    metrics = {"rows": 10000, "database": connection.vendor, "pages": {}}
    request = RequestFactory().get("/tickets/?all=1")
    request.user = manager
    for size in (20, 100):
        with CaptureQueriesContext(connection) as queries:
            start = perf_counter()
            response = TicketListView.as_view(paginate_by=size)(request)
            response.render()
            elapsed = round((perf_counter() - start) * 1000, 2)
        assert response.status_code == 200
        assert len(response.context_data["tickets"]) == size
        metrics["pages"][str(size)] = {"queries": len(queries), "milliseconds": elapsed}
    assert metrics["pages"]["20"]["queries"] == metrics["pages"]["100"]["queries"]
    with CaptureQueriesContext(connection) as naive:
        names_before = [ticket.category.name for ticket in Ticket.objects.all()[:20]]
    with CaptureQueriesContext(connection) as optimized:
        names_after = [
            ticket.category.name for ticket in Ticket.objects.select_related("category")[:20]
        ]
    assert names_before == names_after and len(naive) == 21 and len(optimized) == 1
    metrics["category_queries"] = {"before": len(naive), "after": len(optimized)}
    with connection.cursor() as cursor:
        indexes = connection.introspection.get_constraints(cursor, Ticket._meta.db_table)
    assert indexes["ticket_status_created_idx"]["index"]
    assert indexes["ticket_creator_created_idx"]["index"]
    plan = (
        Ticket.objects.filter(status="NEW")
        .order_by("-created_at")[:20]
        .explain(format="json", analyze=True)
    )
    metrics["plan"] = json.loads(plan)
    print("BENCHMARK_JSON=" + json.dumps(metrics, ensure_ascii=False))
