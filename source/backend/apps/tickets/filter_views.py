from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from .filtering import PARAMETERS
from .forms import SavedFilterForm, TicketFilterForm
from .models import SavedFilter
from .saved_filters import store_filter


class SavedFilterEditView(LoginRequiredMixin, View):
    def get(self, request, pk):
        item = get_object_or_404(SavedFilter, owner=request.user, pk=pk)
        return render(
            request,
            "tickets/saved_filter_form.html",
            {
                "item": item,
                "form": SavedFilterForm(initial={"name": item.name, "is_default": item.is_default}),
                "filter_form": TicketFilterForm(item.params),
            },
        )

    def post(self, request, pk=None):
        item = get_object_or_404(SavedFilter, owner=request.user, pk=pk) if pk else None
        form = SavedFilterForm(request.POST)
        params = {key: request.POST[key] for key in PARAMETERS if key in request.POST}
        if form.is_valid():
            try:
                store_filter(
                    request.user, pk=item.pk if item else None, params=params, **form.cleaned_data
                )
            except ValidationError as error:
                form.add_error(None, error)
            else:
                messages.success(request, "Đã lưu bộ lọc cá nhân.")
                return redirect("tickets:list")
        return render(
            request,
            "tickets/saved_filter_form.html",
            {
                "item": item,
                "form": form,
                "filter_form": TicketFilterForm(params),
            },
            status=400,
        )


class SavedFilterDeleteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        get_object_or_404(SavedFilter, owner=request.user, pk=pk).delete()
        messages.success(request, "Đã xóa bộ lọc.")
        return redirect("tickets:list")
