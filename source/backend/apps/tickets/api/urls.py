from django.urls import path
from rest_framework.routers import DefaultRouter

from .resource_views import CategoryViewSet, TicketCommentListCreateView
from .saved_filter_views import SavedFilterViewSet
from .ticket_views import TicketViewSet
from .views import TicketAttachmentDetailView, TicketAttachmentListCreateView

router = DefaultRouter()
router.register("", TicketViewSet, basename="ticket")

# /api/categories/ — gắn ở config/urls.py
category_router = DefaultRouter()
category_router.register("", CategoryViewSet, basename="category")

saved_filter_router = DefaultRouter()
saved_filter_router.register("", SavedFilterViewSet, basename="saved-filter")

urlpatterns = [
    path(
        "<int:ticket_id>/comments/",
        TicketCommentListCreateView.as_view(),
        name="ticket-comments",
    ),
    path(
        "<int:ticket_id>/attachments/<int:attachment_id>/",
        TicketAttachmentDetailView.as_view(),
        name="ticket-attachment-detail",
    ),
    path(
        "<int:ticket_id>/attachments/",
        TicketAttachmentListCreateView.as_view(),
        name="ticket-attachments",
    ),
] + router.urls
