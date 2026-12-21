"""Giao diện web của ticket: class-based view + template, tương tác bằng HTMX.

Mỗi view vẫn chạy được như một trang bình thường. Khi request có header
HX-Request (do HTMX gửi), view chỉ trả về phần HTML cần thay (partial) thay vì
cả trang, nên lọc danh sách, bình luận, đổi trạng thái, gán người xử lý không
phải tải lại trang.

Quyền xem dữ liệu nằm ở get_queryset(): ticket người dùng không được xem thì
không bao giờ được load, gõ thẳng URL sẽ nhận 404.
"""

from typing import cast
from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Prefetch
from django.http import Http404, HttpRequest, HttpResponseRedirect, QueryDict
from django.shortcuts import get_object_or_404, render
from django.template.loader import render_to_string
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)

from apps.accounts.models import User

from . import services
from .api.permissions import is_manager, visible_tickets_for
from .filtering import apply_ticket_filters
from .forms import (
    AssignForm,
    CommentForm,
    QuickStatusForm,
    ReopenForm,
    TicketFilterForm,
    TicketForm,
    TicketManagerForm,
    TicketStatusForm,
)
from .models import Comment, SavedFilter, Ticket
from .stats import cached_ticket_statistics


def is_htmx(request):
    return request.headers.get("HX-Request") == "true"


def can_create_ticket(user):
    return is_manager(user) or user.role == User.Role.REQUESTER


def can_edit_ticket(user, ticket):
    if is_manager(user):
        return True
    if user.role == User.Role.REQUESTER:
        return ticket.created_by_id == user.id and not ticket.is_closed
    if user.role == User.Role.SUPPORT_AGENT:
        return ticket.assignee_id == user.id
    return False


def can_change_status(user, ticket):
    return is_manager(user) or (
        user.role == User.Role.SUPPORT_AGENT and ticket.assignee_id == user.id
    )


def ticket_queryset(user):
    return visible_tickets_for(user).select_related("category", "created_by", "assignee")


def summary_context(user, ticket, error=None):
    """Context cho khối thông tin ticket (_ticket_summary.html)."""
    context = {
        "ticket": ticket,
        "can_edit": can_edit_ticket(user, ticket),
        "can_delete": is_manager(user),
        "summary_error": error,
    }
    if can_change_status(user, ticket):
        context["status_form"] = QuickStatusForm(initial={"status": ticket.status})
    if is_manager(user) and not ticket.is_closed:
        context["assign_form"] = AssignForm(initial={"assignee": ticket.assignee_id})
    if ticket.is_closed and (is_manager(user) or ticket.created_by_id == user.pk):
        context["reopen_form"] = ReopenForm()
    return context


def render_summary(request, ticket_pk, error=None):
    ticket = get_object_or_404(
        ticket_queryset(request.user).prefetch_related("activities__actor"), pk=ticket_pk
    )
    response = render(
        request, "tickets/_ticket_summary.html", summary_context(request.user, ticket, error)
    )
    response.content += render_to_string(
        "tickets/_activity.html", {"ticket": ticket, "activity_oob": True}, request=request
    ).encode()
    return response


class TicketReopenView(LoginRequiredMixin, View):
    def post(self, request, pk):
        ticket = get_object_or_404(visible_tickets_for(request.user), pk=pk)
        if not (is_manager(request.user) or ticket.created_by_id == request.user.pk):
            raise PermissionDenied("Chỉ người tạo hoặc quản lý được mở lại yêu cầu.")
        form = ReopenForm(request.POST)
        if not form.is_valid():
            return render(
                request, "tickets/reopen.html", {"ticket": ticket, "form": form}, status=400
            )
        try:
            services.reopen_ticket(ticket.pk, request.user, form.cleaned_data["reason"])
        except services.TicketServiceError as exc:
            form.add_error(None, str(exc))
            return render(
                request, "tickets/reopen.html", {"ticket": ticket, "form": form}, status=409
            )
        if is_htmx(request):
            return render_summary(request, pk)
        messages.success(request, "Đã mở lại yêu cầu và ghi nhận lý do.")
        return HttpResponseRedirect(reverse("tickets:detail", kwargs={"pk": pk}))


class TicketQuerysetMixin(LoginRequiredMixin):
    request: HttpRequest  # stub của mixin không khai báo request

    def get_queryset(self):
        return ticket_queryset(self.request.user)


class ManagerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    request: HttpRequest  # stub của mixin không khai báo request

    def test_func(self):
        return is_manager(self.request.user)


class TicketListView(TicketQuerysetMixin, ListView):
    template_name = "tickets/ticket_list.html"
    context_object_name = "tickets"
    paginate_by = 20

    def get_template_names(self):
        # Form lọc gửi bằng HTMX: chỉ cần thay bảng kết quả.
        if is_htmx(self.request):
            return ["tickets/_ticket_table.html"]
        return [self.template_name]

    def get_queryset(self):
        # select_related (trong mixin) + annotate(comment_count): số query của trang
        # không tăng theo số dòng.
        queryset = super().get_queryset().annotate(comment_count=Count("comments"))
        self.filter_params = self.request.GET.copy()
        saved = None
        if self.request.GET.get("saved_filter"):
            identifier = self.request.GET["saved_filter"]
            if not identifier.isdecimal() or len(identifier) > 18:
                raise Http404
            saved = get_object_or_404(
                SavedFilter, owner=self.request.user, pk=self.request.GET["saved_filter"]
            )
        elif not self.request.GET:
            saved = SavedFilter.objects.filter(
                owner_id=self.request.user.pk, is_default=True
            ).first()
        if saved:
            self.filter_params = QueryDict(urlencode(saved.params)).copy()
            for key in ("page",):
                if key in self.request.GET:
                    self.filter_params[key] = self.request.GET[key]
        self.filter_form = TicketFilterForm(self.filter_params)
        if self.filter_form.is_valid():
            return apply_ticket_filters(queryset, self.filter_form.cleaned_data)
        return queryset.order_by("-created_at")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["filter_form"] = self.filter_form
        query = self.filter_params.copy()
        query.pop("page", None)
        context["query_string"] = query.urlencode()
        context["can_create"] = can_create_ticket(self.request.user)
        context["saved_filters"] = SavedFilter.objects.filter(owner_id=self.request.user.pk)
        context["filter_values"] = {
            key: self.filter_params.get(key, "") for key in self.filter_form.fields
        }
        return context


class TicketDetailView(TicketQuerysetMixin, DetailView):
    template_name = "tickets/ticket_detail.html"
    context_object_name = "ticket"

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .prefetch_related(
                # Thiếu select_related("author") thì mỗi bình luận tốn thêm 1 query.
                Prefetch("comments", queryset=Comment.objects.select_related("author")),
                "attachments",
                "activities__actor",
            )
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(summary_context(self.request.user, self.object))
        context["comment_form"] = kwargs.get("comment_form") or CommentForm()
        return context

    def post(self, request, *args, **kwargs):
        """Thêm bình luận. Ai xem được ticket thì bình luận được."""
        self.object = self.get_object()
        form = CommentForm(request.POST)
        if form.is_valid():
            services.add_comment(self.object, request.user, form.cleaned_data["content"])
            if not is_htmx(request):
                messages.success(request, "Đã thêm bình luận.")
                return HttpResponseRedirect(
                    reverse("tickets:detail", kwargs={"pk": self.object.pk})
                )
            self.object = self.get_object()  # đọc lại để có bình luận mới
            form = CommentForm()
        if is_htmx(request):
            response = render(
                request, "tickets/_comments.html", {"ticket": self.object, "comment_form": form}
            )
            response.content += render_to_string(
                "tickets/_activity.html",
                {"ticket": self.object, "activity_oob": True},
                request=request,
            ).encode()
            return response
        return self.render_to_response(self.get_context_data(comment_form=form))


class TicketCreateView(LoginRequiredMixin, UserPassesTestMixin, CreateView):
    request: HttpRequest  # stub của mixin không khai báo request
    object: Ticket  # có giá trị sau form_valid()
    model = Ticket
    form_class = TicketForm
    template_name = "tickets/ticket_form.html"

    def test_func(self):
        return can_create_ticket(self.request.user)

    def form_valid(self, form):
        form.instance.created_by = self.request.user
        response = super().form_valid(form)
        messages.success(self.request, f"Đã tạo ticket #{self.object.pk}.")
        return response

    def get_success_url(self):
        return reverse("tickets:detail", kwargs={"pk": self.object.pk})


class TicketUpdateView(TicketQuerysetMixin, UserPassesTestMixin, UpdateView):
    template_name = "tickets/ticket_form.html"

    def test_func(self):
        return can_edit_ticket(self.request.user, self.get_object())

    def get_form_class(self):
        user = cast(User, self.request.user)  # LoginRequiredMixin: chắc chắn đã đăng nhập
        if is_manager(user):
            return TicketManagerForm
        if user.role == User.Role.SUPPORT_AGENT:
            return TicketStatusForm
        return TicketForm

    def form_valid(self, form):
        messages.success(self.request, "Đã cập nhật ticket.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("tickets:detail", kwargs={"pk": self.object.pk})


class TicketDeleteView(ManagerRequiredMixin, TicketQuerysetMixin, DeleteView):
    template_name = "tickets/ticket_confirm_delete.html"
    success_url = reverse_lazy("tickets:list")

    def form_valid(self, form):
        pk = self.object.pk
        services.delete_ticket(self.object)
        messages.success(self.request, f"Đã xoá ticket #{pk}.")
        return HttpResponseRedirect(self.get_success_url())


class TicketAssignView(ManagerRequiredMixin, View):
    def post(self, request, pk):
        ticket = get_object_or_404(visible_tickets_for(request.user), pk=pk)
        form = AssignForm(request.POST)
        error = None
        if not form.is_valid():
            error = "Người được gán không hợp lệ."
        else:
            try:
                services.assign_ticket(ticket.pk, form.cleaned_data["assignee"])
            except services.TicketServiceError as exc:
                error = str(exc)
        if is_htmx(request):
            return render_summary(request, pk, error)
        if error:
            messages.error(request, error)
        else:
            messages.success(request, f"Đã gán cho {form.cleaned_data['assignee'].username}.")
        return HttpResponseRedirect(reverse("tickets:detail", kwargs={"pk": pk}))


class TicketStatusView(LoginRequiredMixin, UserPassesTestMixin, View):
    """Đổi nhanh trạng thái (nhân viên được gán hoặc quản lý)."""

    def test_func(self):
        self.ticket = get_object_or_404(
            visible_tickets_for(self.request.user), pk=self.kwargs["pk"]
        )
        return can_change_status(self.request.user, self.ticket)

    def post(self, request, pk):
        form = QuickStatusForm(request.POST)
        error = None
        if form.is_valid():
            try:
                services.change_status(pk, form.cleaned_data["status"])
            except services.TicketServiceError as exc:
                error = str(exc)
        else:
            error = "Trạng thái không hợp lệ."
        if is_htmx(request):
            return render_summary(request, pk, error)
        if error:
            messages.error(request, error)
        return HttpResponseRedirect(reverse("tickets:detail", kwargs={"pk": pk}))


class TicketStatsView(ManagerRequiredMixin, TemplateView):
    template_name = "tickets/ticket_stats.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["stats"] = cached_ticket_statistics()
        return context
