from django.urls import path, re_path

from apps.leads.views import CallCreateView, LeadDetailView, LeadListView

from .views import HealthView, SessionView, UsageView, not_found

urlpatterns = [
    path("health/", HealthView.as_view(), name="health"),
    path("session/", SessionView.as_view(), name="session"),
    path("usage/", UsageView.as_view(), name="usage"),
    path("leads/", LeadListView.as_view(), name="leads"),
    path("leads/<uuid:lead_id>/", LeadDetailView.as_view(), name="lead-detail"),
    path("leads/<uuid:lead_id>/calls/", CallCreateView.as_view(), name="lead-calls"),
    re_path(r"^.*$", not_found),
]
