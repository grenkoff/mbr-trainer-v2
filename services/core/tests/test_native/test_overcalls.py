"""Tests of push/fold with overcalls against the old solver, on the tables of core."""

import math
from pathlib import Path
from types import MappingProxyType
from typing import Final

import pytest
import solver
from django.conf import settings

_PAYOUTS: Final = (4.0, 3.0, 2.0)
_BOUNTY: Final = (0.945, True)
_COMBOS: Final = 1326

type Decision = tuple[list[float], list[float], float]
type Node = tuple[tuple[int, ...], float, float, tuple[tuple[float, float], ...]]

_HANDS: Final = (
    ('AA', 0),
    ('KQs', 15),
    ('A5o', 117),
    ('T9s', 57),
    ('72o', 163),
    ('22', 168),
    ('K9o', 66),
    ('Q7s', 33),
    ('QQ', 28),
    ('AKo', 13),
)
_SPOTS: Final = MappingProxyType({
    'three': (
        (12000.0, 8000.0, 7000.0),
        (150.0, 750.0, 1350.0),
    ),
    'four': (
        (12500.0, 18000.0, 9350.0, 6150.0),
        (150.0, 150.0, 750.0, 1350.0),
    ),
})
_GOLDEN: Final = MappingProxyType({
    'three': (
        (
            (0,),
            61.599,
            4.053029,
            (
                (1.0, 4.69415),
                (1.0, 4.296587),
                (1.0, 4.212347),
                (1.0, 4.13971),
                (0, 3.970982),
                (1.0, 4.199552),
                (1.0, 4.161135),
                (1.0, 4.103293),
                (1.0, 4.54396),
                (1.0, 4.450068),
            ),
        ),
        (
            (0, 1),
            24.365,
            3.43171,
            (
                (1.0, 4.367797),
                (1.0, 3.660022),
                (1.0, 3.468566),
                (0, 3.321739),
                (0, 2.859707),
                (0, 3.331287),
                (1.0, 3.453854),
                (0, 3.301288),
                (1.0, 4.107212),
                (1.0, 3.802874),
            ),
        ),
        (
            (0, 2),
            39.542,
            3.11956,
            (
                (1.0, 4.073495),
                (1.0, 3.469496),
                (1.0, 3.301393),
                (1.0, 3.167423),
                (0, 2.756451),
                (1.0, 3.177681),
                (1.0, 3.291401),
                (1.0, 3.150379),
                (1.0, 3.859893),
                (1.0, 3.59336),
            ),
        ),
        (
            (1,),
            89.11,
            3.365629,
            (
                (1.0, 4.247155),
                (1.0, 3.841985),
                (1.0, 3.72049),
                (1.0, 3.583416),
                (0, 3.316133),
                (1.0, 3.637088),
                (1.0, 3.709498),
                (1.0, 3.605886),
                (1.0, 4.099956),
                (1.0, 3.924787),
            ),
        ),
        (
            (1, 2),
            60.707,
            3.091294,
            (
                (1.0, 4.097706),
                (1.0, 3.55057),
                (1.0, 3.402078),
                (1.0, 3.284446),
                (0, 2.822757),
                (1.0, 3.225354),
                (1.0, 3.396903),
                (1.0, 3.302391),
                (1.0, 3.951288),
                (1.0, 3.610511),
            ),
        ),
        (
            (0, 1, 2),
            4.223,
            3.293475,
            (
                (1.0, 4.180602),
                (0, 3.115459),
                (0, 2.863415),
                (0, 2.928913),
                (0, 2.5635),
                (0, 2.858926),
                (0, 2.816652),
                (0, 2.821817),
                (1.0, 3.655408),
                (1.0, 3.355531),
            ),
        ),
    ),
    'four': (
        (
            (0,),
            29.309,
            3.287321,
            (
                (1.0, 3.82114),
                (1.0, 3.372885),
                (1.0, 3.299378),
                (1.0, 3.320054),
                (0, 3.158305),
                (1.0, 3.317911),
                (0, 3.275494),
                (0, 3.281791),
                (1.0, 3.656851),
                (1.0, 3.569248),
            ),
        ),
        (
            (0, 1),
            11.082,
            4.019116,
            (
                (1.0, 5.362855),
                (1.0, 4.061144),
                (0, 3.791387),
                (0, 3.649614),
                (0, 3.180176),
                (0, 3.796291),
                (0, 3.667631),
                (0, 3.569161),
                (1.0, 4.850495),
                (1.0, 4.505616),
            ),
        ),
        (
            (0, 2),
            5.43,
            2.615308,
            (
                (1.0, 3.753475),
                (0, 2.283546),
                (0, 2.005851),
                (0, 1.807669),
                (0, 1.269022),
                (0, 1.971003),
                (0, 1.82935),
                (0, 1.714133),
                (1.0, 3.16806),
                (1.0, 2.795068),
            ),
        ),
        (
            (0, 3),
            15.773,
            1.579024,
            (
                (1.0, 2.851937),
                (1.0, 1.733515),
                (0, 1.51119),
                (0, 1.371294),
                (0, 0.962824),
                (0, 1.497598),
                (0, 1.38954),
                (0, 1.301421),
                (1.0, 2.413369),
                (1.0, 2.121047),
            ),
        ),
        (
            (1,),
            90.628,
            3.98386,
            (
                (1.0, 4.684766),
                (1.0, 4.307578),
                (1.0, 4.208434),
                (1.0, 4.134534),
                (0, 3.955981),
                (1.0, 4.185544),
                (1.0, 4.192995),
                (1.0, 4.11883),
                (1.0, 4.540359),
                (1.0, 4.42431),
            ),
        ),
        (
            (1, 2),
            10.406,
            2.638316,
            (
                (1.0, 3.675329),
                (1.0, 2.717837),
                (0, 2.472537),
                (0, 2.268882),
                (0, 1.471241),
                (0, 2.146177),
                (0, 2.457616),
                (0, 2.299223),
                (1.0, 3.409075),
                (1.0, 2.818832),
            ),
        ),
        (
            (1, 3),
            48.263,
            1.602197,
            (
                (1.0, 2.777942),
                (1.0, 2.060419),
                (1.0, 1.870834),
                (1.0, 1.718813),
                (0, 1.109583),
                (1.0, 1.627664),
                (1.0, 1.86361),
                (1.0, 1.741441),
                (1.0, 2.587735),
                (1.0, 2.136235),
            ),
        ),
        (
            (2,),
            96.057,
            2.494144,
            (
                (1.0, 3.662316),
                (1.0, 3.146744),
                (1.0, 2.990708),
                (1.0, 2.816046),
                (0, 2.471232),
                (1.0, 2.880585),
                (1.0, 2.978564),
                (1.0, 2.848584),
                (1.0, 3.477706),
                (1.0, 3.249804),
            ),
        ),
        (
            (2, 3),
            61.766,
            1.541074,
            (
                (1.0, 2.866594),
                (1.0, 2.131754),
                (1.0, 1.940168),
                (1.0, 1.802207),
                (0, 1.154947),
                (1.0, 1.686924),
                (1.0, 1.939179),
                (1.0, 1.816583),
                (1.0, 2.681741),
                (1.0, 2.201543),
            ),
        ),
        (
            (0, 1, 2),
            0.452,
            3.036597,
            (
                (1.0, 3.626048),
                (0, 1.661721),
                (0, 1.063303),
                (0, 1.407522),
                (0, 0.878953),
                (0, 1.302968),
                (0, 1.215522),
                (0, 1.287796),
                (0, 2.693055),
                (0, 2.029727),
            ),
        ),
        (
            (0, 1, 3),
            0.905,
            2.323122,
            (
                (1.0, 2.952835),
                (0, 1.348129),
                (0, 0.863112),
                (0, 1.143974),
                (0, 0.715889),
                (0, 1.06182),
                (0, 0.987337),
                (0, 1.046768),
                (0, 2.190662),
                (0, 1.655428),
            ),
        ),
        (
            (0, 2, 3),
            0.905,
            2.141761,
            (
                (1.0, 2.996978),
                (0, 1.158967),
                (0, 0.839174),
                (0, 1.067015),
                (0, 0.671882),
                (0, 1.032952),
                (0, 0.870021),
                (0, 0.932966),
                (0, 1.968966),
                (0, 1.535104),
            ),
        ),
        (
            (1, 2, 3),
            1.81,
            1.923354,
            (
                (1.0, 2.926433),
                (0, 1.403208),
                (0, 0.980574),
                (0, 1.200113),
                (0, 0.697939),
                (0, 1.0399),
                (0, 1.054165),
                (0, 1.07765),
                (1.0, 2.192889),
                (0, 1.690632),
            ),
        ),
    ),
})


def _combos(index: int) -> int:
    """Returns the number of combos of a class of the grid."""
    row, column = divmod(index, 13)
    if row == column:
        return 6
    return 4 if row < column else 12


def _share(play: list[float]) -> float:
    """Returns the share of all combos a range plays, in percent."""
    weights = map(_combos, range(len(play)))
    return math.sumprod(play, weights) / _COMBOS * 100


def _solved(name: str) -> dict[tuple[int, ...], Decision]:
    """Returns the decisions of a spot solved with overcalls, by their keys."""
    stacks, posted = _SPOTS[name]
    table = solver.FinalTable(stacks, posted, _PAYOUTS, _BOUNTY)
    solved = solver.OvercallTable(table, _tables())()
    return {tuple(answer[0]): answer[1:] for answer in solved}


def _tables() -> solver.ThreeWay:
    """Returns the outcome tables of 3-way all-ins the image carries."""
    folder = Path(settings.SOLVER_OUTCOMES)
    return solver.ThreeWay(
        (folder / 'equity3.f32').read_bytes(),
        (folder / 'equity3_ties.f32').read_bytes(),
    )


def _assert_node(decision: Decision, node: Node) -> None:
    """Fails unless a decision is the old solver's, within its precision."""
    share = _share(decision[0])
    assert share == pytest.approx(node[1], abs=0.5)
    assert decision[2] == pytest.approx(node[2], abs=1e-3)
    _assert_hands(decision, node[3])


def _assert_hands(decision: Decision, hands: tuple[tuple[float, float], ...]) -> None:
    """Fails unless the hands play and gain as the old solver had them."""
    play, gain, _ = decision
    for (_, index), (often, worth) in zip(_HANDS, hands, strict=True):
        assert play[index] == pytest.approx(often, abs=0.05)
        assert gain[index] == pytest.approx(worth, abs=1e-3)


@pytest.mark.parametrize('name', ['three', 'four'])
def test_overcalls_match_the_old_solver(name: str) -> None:
    found = _solved(name)

    for node in _GOLDEN[name]:
        _assert_node(found[node[0]], node)
