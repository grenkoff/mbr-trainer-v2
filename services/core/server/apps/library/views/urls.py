"""Routes of the pages of library."""

from django.urls import path

from server.apps.library.views import pages

urlpatterns = [
    path('library/', pages.LibraryPage.as_view(), name='library'),
]
