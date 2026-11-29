"""Routes of the pages of histories."""

from django.urls import path

from server.apps.histories.views import pages

urlpatterns = [
    path('upload/', pages.UploadPage.as_view(), name='upload'),
]
