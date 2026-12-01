"""Routes of the pages of the trainer."""

from django.urls import path

from server.apps.trainer.views import clearing, pages

urlpatterns = [
    path('', pages.TrainerPage.as_view(), name='trainer'),
    path('answers/clear/', clearing.ClearPage.as_view(), name='clear'),
]
