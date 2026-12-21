from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction

from apps.accounts.models import User

from .filtering import normalise_params
from .models import SavedFilter


@transaction.atomic
def store_filter(owner, *, name, params, is_default=False, pk=None):
    if not owner.is_authenticated or not owner.is_active:
        raise PermissionDenied("Tài khoản không hoạt động.")
    name = name.strip()
    if not 1 <= len(name) <= 80:
        raise ValidationError("Tên bộ lọc cần từ 1 đến 80 ký tự.")
    params = normalise_params(params)
    User.objects.select_for_update().get(pk=owner.pk)
    current = SavedFilter.objects.get(pk=pk, owner=owner) if pk else SavedFilter(owner=owner)
    duplicate = SavedFilter.objects.filter(owner=owner, name=name).exclude(pk=current.pk)
    if duplicate.exists():
        raise ValidationError("Bạn đã có bộ lọc cùng tên.")
    if is_default:
        SavedFilter.objects.filter(owner=owner, is_default=True).exclude(pk=current.pk).update(
            is_default=False
        )
    current.name, current.params, current.is_default = name, params, is_default
    current.save()
    return current
