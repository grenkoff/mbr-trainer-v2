"""Tests of the admin panel."""

from http import HTTPStatus

import pytest
from axes.models import AccessAttempt, AccessFailureLog, AccessLog
from django.contrib import admin
from django.db.models import Model
from django.test import Client
from django.urls import reverse

from server.apps.appearance.models import ThemeChoice
from server.apps.histories import models as histories
from server.apps.library import models as library
from server.apps.statistics import models as statistics
from server.apps.trainer import models as trainer

# Models that should have restricted (FORBIDDEN) admin add pages
_RESTRICTED_ADMIN_ADD_MODELS = frozenset((
    AccessAttempt,
    AccessLog,
    AccessFailureLog,
    ThemeChoice,
    histories.Hand,
    histories.Setup,
    histories.Summary,
    histories.Tournament,
    histories.Upload,
    library.Setup,
    library.Solution,
    library.SolveJob,
    statistics.Chart,
    statistics.Digest,
    statistics.Spot,
    statistics.Swing,
    trainer.Answer,
    trainer.Deal,
    trainer.Setup,
))

# Creates a list of tuples containing all registered admin sites,
# their associated models, and corresponding model admin classes
# from the admin site's registry.
_MODEL_ADMIN_PARAMS = tuple(
    (site, model, model_admin)
    for site in admin.sites.all_sites
    for model, model_admin in site._registry.items()  # noqa: SLF001
)


def _make_url(site: admin.AdminSite, model: type[Model], page: str) -> str:
    """Generates a URL for the given admin site, model, and page."""
    app_label = model._meta.app_label
    model_name = model._meta.model_name
    return reverse(f'{site.name}:{app_label}_{model_name}_{page}')  # noqa: WPS221


@pytest.mark.django_db
@pytest.mark.parametrize(
    ('site', 'model', 'model_admin'),
    _MODEL_ADMIN_PARAMS,
)
def test_admin_changelist(
    admin_client: Client,
    site: admin.AdminSite,
    model: type[Model],
    model_admin: type[admin.ModelAdmin[Model]],
) -> None:
    """Ensures that admin changelist pages are accessible."""
    url = _make_url(site, model, 'changelist')
    response = admin_client.get(url, {'q': 'something'})

    assert response.status_code == HTTPStatus.OK


@pytest.mark.django_db
@pytest.mark.parametrize(
    ('site', 'model', 'model_admin'),
    _MODEL_ADMIN_PARAMS,
)
def test_admin_add(
    admin_client: Client,
    site: admin.AdminSite,
    model: type[Model],
    model_admin: type[admin.ModelAdmin[Model]],
) -> None:
    """Ensures that admin add pages are accessible or restricted."""
    url = _make_url(site, model, 'add')
    response = admin_client.get(url)
    expected_status = (
        HTTPStatus.FORBIDDEN if model in _RESTRICTED_ADMIN_ADD_MODELS else HTTPStatus.OK
    )

    assert response.status_code == expected_status
