"""Forms of the trainer: the settings of a deal and the answer to a spot."""

from types import MappingProxyType
from typing import Final, final

from django import forms

from server.apps.trainer.logic.spots import ANY, CALL, OPEN, POSITIONS, Settings

DEFAULTS: Final = MappingProxyType({
    'players': '5',
    'position': ANY,
    'kind': ANY,
    'low': '5',
    'high': '20',
    'difficulty': 'medium',
    'model': 'bounty',
})
_COUNTS: Final = tuple(map(str, range(2, 10)))
_PLAYERS: Final = tuple(zip(_COUNTS, _COUNTS, strict=True))
_POSITIONS: Final = ((ANY, 'Любая'), *zip(POSITIONS, POSITIONS, strict=True))
_KINDS: Final = ((ANY, 'Любое'), (OPEN, 'Пуш'), (CALL, 'Колл пуша'))
_DIFFICULTIES: Final = (
    ('natural', 'Как за столом'),
    ('easy', 'Лёгкие'),
    ('medium', 'Средние'),
    ('hard', 'Трудные'),
)
_MODELS: Final = (
    ('hrc', 'HRC: следующая раздача'),
    ('bounty', 'Баунти с будущими'),
    ('bounty-now', 'Баунти без будущих'),
    ('icm', 'ICM без баунти'),
)
_SHALLOWEST: Final = 1
_DEEPEST: Final = 60
_CHOICES: Final = (('play', 'play'), ('fold', 'fold'))


@final
class SettingsForm(forms.Form):
    """Settings of a deal: players, Hero's seat and decision, depth, hands, model."""

    players = forms.TypedChoiceField(label='Игроков', choices=_PLAYERS, coerce=int)
    position = forms.ChoiceField(label='Позиция', choices=_POSITIONS)
    kind = forms.ChoiceField(label='Решение', choices=_KINDS)
    low = forms.FloatField(
        label='Стек от, bb',
        min_value=_SHALLOWEST,
        max_value=_DEEPEST,
    )
    high = forms.FloatField(label='до, bb', min_value=_SHALLOWEST, max_value=_DEEPEST)
    difficulty = forms.ChoiceField(label='Сложность', choices=_DIFFICULTIES)
    model = forms.ChoiceField(label='Модель', choices=_MODELS)

    def settings(self) -> Settings:
        """Returns the settings of a valid form."""
        cleaned = self.cleaned_data
        low, high = sorted((cleaned['low'], cleaned['high']))
        return Settings(
            players=cleaned['players'],
            position=cleaned['position'],
            kind=cleaned['kind'],
            depths=(low, high),
            difficulty=cleaned['difficulty'],
            model=cleaned['model'],
        )


@final
class AnswerForm(forms.Form):
    """Hero's answer to a spot dealt before."""

    deal = forms.UUIDField()
    choice = forms.ChoiceField(choices=_CHOICES)
