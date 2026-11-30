"""Admin of models that only the code writes."""

from typing import override

from django.contrib import admin
from django.db import models
from django.http import HttpRequest


class ReadOnlyAdmin[Kept: models.Model](admin.ModelAdmin[Kept]):
    """Admin that shows the rows of a model and refuses to add or change them."""

    @override
    def has_add_permission(self, request: HttpRequest) -> bool:
        """Refuses to add rows by hand."""
        return False

    @override
    def has_change_permission(
        self,
        request: HttpRequest,
        _kept: Kept | None = None,
    ) -> bool:
        """Refuses to change rows by hand."""
        return False
