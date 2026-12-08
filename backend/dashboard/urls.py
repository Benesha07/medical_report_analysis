from django.urls import path
from . import views

urlpatterns = [
    path("stats/", views.DashboardStatsView.as_view(), name="dashboard_stats"),
    path("admin-analytics/", views.AdminAnalyticsView.as_view(), name="admin_analytics"),
    path("notifications/", views.NotificationListView.as_view(), name="notifications"),
]
