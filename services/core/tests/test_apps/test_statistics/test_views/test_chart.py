"""Tests of the curves drawn in one box."""

from typing import Final

from server.apps.statistics.views.chart import Chart

_NAMES: Final = ('Факт', 'Без удачи')
_MONEY: Final = '+.2f'
_CURVES: Final = ((0, 2, -2), (0, 1, 1))


def test_curves_are_scaled_into_the_box() -> None:
    chart = Chart(_NAMES, _CURVES, _MONEY)

    assert chart.facts() == {
        'zero': '20',
        'lines': [
            ('Факт', '-2.00', '0,20 50,0 100,40', 'stroke-ink', 'text-ink'),
            ('Без удачи', '+1.00', '0,20 50,10 100,10', 'stroke-accent', 'text-accent'),
        ],
    }


def test_flat_curves_stay_in_the_box() -> None:
    chart = Chart(_NAMES[:1], ((0, 0),), _MONEY)

    assert chart.facts() == {
        'zero': '0',
        'lines': [('Факт', '+0.00', '0,0 100,0', 'stroke-ink', 'text-ink')],
    }


def test_no_curve_draws_nothing() -> None:
    assert Chart(_NAMES, (), _MONEY).facts() == {}
