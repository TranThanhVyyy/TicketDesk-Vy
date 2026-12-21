from django.urls import path

from . import export_web_views, filter_views, views

app_name = "tickets"

urlpatterns = [
    path("filters/new/", filter_views.SavedFilterEditView.as_view(), name="filter-create"),
    path("filters/<int:pk>/edit/", filter_views.SavedFilterEditView.as_view(), name="filter-edit"),
    path(
        "filters/<int:pk>/delete/",
        filter_views.SavedFilterDeleteView.as_view(),
        name="filter-delete",
    ),
    path("", views.TicketListView.as_view(), name="list"),
    path("new/", views.TicketCreateView.as_view(), name="create"),
    path("stats/", views.TicketStatsView.as_view(), name="stats"),
    path("exports/", export_web_views.ExportListView.as_view(), name="exports"),
    path(
        "exports/<int:pk>/",
        export_web_views.ExportStatusView.as_view(),
        name="export-status",
    ),
    path(
        "exports/<int:pk>/download/",
        export_web_views.ExportDownloadView.as_view(),
        name="export-download",
    ),
    path("<int:pk>/", views.TicketDetailView.as_view(), name="detail"),
    path("<int:pk>/reopen/", views.TicketReopenView.as_view(), name="reopen"),
    path("<int:pk>/edit/", views.TicketUpdateView.as_view(), name="update"),
    path("<int:pk>/delete/", views.TicketDeleteView.as_view(), name="delete"),
    path("<int:pk>/assign/", views.TicketAssignView.as_view(), name="assign"),
    path("<int:pk>/status/", views.TicketStatusView.as_view(), name="status"),
]
