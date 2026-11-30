"""Routes of the pages of the statistics."""

from django.urls import path

from server.apps.statistics.views import pages

urlpatterns = [
    path('stats/', pages.StatsPage.as_view(), name='stats'),
]
