"""Routes of the pages of the statistics."""

from django.urls import path

from server.apps.statistics.views import mistakes, pages

urlpatterns = [
    path('stats/', pages.StatsPage.as_view(), name='stats'),
    path('mistakes/', mistakes.MistakesPage.as_view(), name='mistakes'),
    path(
        'mistakes/<str:hand>/',
        mistakes.MistakePage.as_view(),
        name='mistake',
    ),
]
