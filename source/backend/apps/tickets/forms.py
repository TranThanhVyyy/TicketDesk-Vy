from django import forms

from apps.accounts.models import User

from .models import Category, Comment, Ticket


class TicketForm(forms.ModelForm):
    """Fields a requester may fill in when creating or editing their own ticket."""

    class Meta:
        model = Ticket
        fields = ["title", "description", "category", "priority"]
        labels = {
            "title": "Tiêu đề",
            "description": "Mô tả",
            "category": "Danh mục",
            "priority": "Mức ưu tiên",
        }
        widgets = {"description": forms.Textarea(attrs={"rows": 6})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        category = self.fields["category"]
        if isinstance(category, forms.ModelChoiceField):
            category.empty_label = "— Chọn danh mục —"  # thay cho "---------"

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if len(title) < 5:
            raise forms.ValidationError("Tiêu đề tối thiểu 5 ký tự.")
        return title

    def clean_status(self):
        status = self.cleaned_data["status"]
        if self.instance.is_closed and status != Ticket.Status.CLOSED:
            raise forms.ValidationError("Hãy dùng thao tác mở lại yêu cầu và nhập lý do.")
        return status


class TicketManagerForm(TicketForm):
    """Managers can also change the status directly."""

    class Meta(TicketForm.Meta):
        fields = [*TicketForm.Meta.fields, "status"]
        labels = {**TicketForm.Meta.labels, "status": "Trạng thái"}


class TicketStatusForm(forms.ModelForm):
    """Support agents only move a ticket through its workflow."""

    class Meta:
        model = Ticket
        fields = ["status", "priority"]
        labels = {"status": "Trạng thái", "priority": "Mức ưu tiên"}

    def clean_status(self):
        status = self.cleaned_data["status"]
        if self.instance.is_closed and status != Ticket.Status.CLOSED:
            raise forms.ValidationError("Hãy dùng thao tác mở lại yêu cầu và nhập lý do.")
        return status


class ReopenForm(forms.Form):
    reason = forms.CharField(
        label="Lý do mở lại",
        min_length=5,
        max_length=1000,
        widget=forms.Textarea(attrs={"rows": 3}),
    )


class QuickStatusForm(forms.Form):
    status = forms.ChoiceField(label="Trạng thái", choices=Ticket.Status.choices)


class AgentChoiceField(forms.ModelChoiceField):
    """Hiện "Họ tên (username)" thay cho chuỗi kỹ thuật "agent1 (SUPPORT_AGENT)"."""

    def label_from_instance(self, obj):
        full_name = obj.get_full_name()
        return f"{full_name} ({obj.username})" if full_name else obj.username


class AssignForm(forms.Form):
    assignee = AgentChoiceField(
        label="Gán cho",
        queryset=User.objects.filter(role=User.Role.SUPPORT_AGENT, is_active=True).order_by(
            "username"
        ),
    )


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["content"]
        labels = {"content": "Bình luận"}
        widgets = {"content": forms.Textarea(attrs={"rows": 3})}

    def clean_content(self):
        content = self.cleaned_data["content"].strip()
        if not content:
            raise forms.ValidationError("Nội dung không được để trống.")
        return content


class TicketFilterForm(forms.Form):
    q = forms.CharField(
        max_length=200,
        label="Tìm kiếm",
        required=False,
        widget=forms.TextInput(attrs={"type": "search", "placeholder": "Tiêu đề hoặc mô tả…"}),
    )
    status = forms.ChoiceField(
        label="Trạng thái", required=False, choices=[("", "Tất cả"), *Ticket.Status.choices]
    )
    priority = forms.TypedChoiceField(
        label="Ưu tiên",
        required=False,
        coerce=int,
        empty_value=None,
        choices=[("", "Tất cả"), *Ticket.Priority.choices],
    )
    category = forms.ModelChoiceField(
        label="Danh mục", queryset=Category.objects.all(), required=False
    )
    assignee = AgentChoiceField(
        label="Phụ trách",
        required=False,
        queryset=User.objects.filter(role=User.Role.SUPPORT_AGENT, is_active=True).order_by(
            "username"
        ),
    )
    created_after = forms.DateField(
        label="Từ ngày", required=False, widget=forms.DateInput(attrs={"type": "date"})
    )
    created_before = forms.DateField(
        label="Đến ngày", required=False, widget=forms.DateInput(attrs={"type": "date"})
    )
    ordering = forms.ChoiceField(
        label="Sắp xếp",
        required=False,
        choices=[
            ("-created_at", "Mới nhất"),
            ("created_at", "Cũ nhất"),
            ("-priority", "Ưu tiên cao trước"),
            ("priority", "Ưu tiên thấp trước"),
        ],
    )

    def clean(self):
        data = super().clean() or {}
        start, end = data.get("created_after"), data.get("created_before")
        if start and end and start > end:
            raise forms.ValidationError("Từ ngày phải trước hoặc bằng đến ngày.")
        if end and end.year == 9999:
            self.add_error("created_before", "Năm phải nhỏ hơn 9999.")
        return data


class SavedFilterForm(forms.Form):
    name = forms.CharField(label="Tên bộ lọc", max_length=80)
    is_default = forms.BooleanField(label="Đặt làm mặc định", required=False)
