"""Validated and serialisable parameters shared by saved filters and the web list."""

from datetime import datetime, time, timedelta

from django.core.exceptions import ValidationError
from django.db.models import Q
from django.utils import timezone

from .forms import TicketFilterForm

PARAMETERS = (
    "q",
    "status",
    "priority",
    "category",
    "assignee",
    "created_after",
    "created_before",
    "ordering",
)


def normalise_params(params):
    if not isinstance(params, dict) or set(params) - set(PARAMETERS):
        raise ValidationError("Bộ lọc chứa trường không được hỗ trợ.")
    if any(not isinstance(value, (str, int)) for value in params.values()):
        raise ValidationError("Giá trị bộ lọc phải là chuỗi hoặc số.")
    form = TicketFilterForm(params)
    if not form.is_valid():
        raise ValidationError(form.errors.as_text())
    result = {}
    for key, value in form.cleaned_data.items():
        if value in (None, ""):
            continue
        if hasattr(value, "pk"):
            value = value.pk
        elif hasattr(value, "isoformat"):
            value = value.isoformat()
        result[key] = str(value)
    return result


def apply_ticket_filters(queryset, data):
    if data.get("q"):
        queryset = queryset.filter(
            Q(title__icontains=data["q"]) | Q(description__icontains=data["q"])
        )
    for key in ("status", "priority", "category", "assignee"):
        if data.get(key):
            queryset = queryset.filter(**{key: data[key]})
    if data.get("created_after"):
        lower = timezone.make_aware(datetime.combine(data["created_after"], time.min))
        queryset = queryset.filter(created_at__gte=lower)
    if data.get("created_before"):
        upper = timezone.make_aware(
            datetime.combine(data["created_before"] + timedelta(days=1), time.min)
        )
        queryset = queryset.filter(created_at__lt=upper)
    return queryset.order_by(data.get("ordering") or "-created_at", "-pk")
