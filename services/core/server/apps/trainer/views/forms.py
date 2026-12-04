"""Forms of the trainer: the settings of a deal and the answer to a spot."""

from collections.abc import Mapping
from types import MappingProxyType
from typing import Any, Final, final, override

from django import forms

from server.apps.trainer.logic.spots import (
    ANY,
    CALL,
    HISTORY,
    OPEN,
    OVERCALL,
    POSITIONS,
    RANDOM,
    Settings,
)

DEFAULTS: Final = MappingProxyType({
    'players': '5',
    'position': ANY,
    'kind': ANY,
    'low': '5',
    'high': '20',
    'difficulty': 'medium',
    'model': 'bounty',
    'stacks': RANDOM,
    'covers': 'on',
})
_COUNTS: Final = tuple(map(str, range(2, 10)))
_PLAYERS: Final = tuple(zip(_COUNTS, _COUNTS, strict=True))
_POSITIONS: Final = ((ANY, 'Любая'), *zip(POSITIONS, POSITIONS, strict=True))
_KINDS: Final = (
    (ANY, 'Любое'),
    (OPEN, 'Пуш'),
    (CALL, 'Колл пуша'),
    (OVERCALL, 'Оверколл'),
)
_OVERCALLED_MOST: Final = 5
_OVERCALLED_LIVE: Final = MappingProxyType({'hrc': 3})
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
_STACKS: Final = ((RANDOM, 'Случайные'), (HISTORY, 'Из истории'))
_MISSING: Final = MappingProxyType({
    RANDOM: 'Раздача такой сложности не нашлась. Попробуйте ещё раз.',
    HISTORY: 'В истории нет финального стола с вашим стеком в этих пределах.',
})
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
    stacks = forms.ChoiceField(label='Стеки', choices=_STACKS, required=False)
    overcalls = forms.BooleanField(label='Оверколлы', required=False)

    def __init__(self, sent: Mapping[str, str]) -> None:
        """Takes the settings sent and offers the marks of who covers whom."""
        super().__init__(sent)
        self.fields['covers'] = forms.BooleanField(
            label='Кто кого покрывает',
            required=False,
        )

    @override
    def clean(self) -> dict[str, Any] | None:
        """Refuses overcalls at a table of more players than the solver takes."""
        cleaned = super().clean()
        players = self.cleaned_data.get('players', 0)
        model = self.cleaned_data.get('model', '')
        most = _OVERCALLED_LIVE.get(model, _OVERCALLED_MOST)
        if self.cleaned_data.get('overcalls') and players > most:
            self.add_error('overcalls', 'Оверколлы — за столом меньшего размера.')
        return cleaned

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
            stacks=cleaned['stacks'] or RANDOM,
            overcalls=cleaned['overcalls'],
        )

    def covers_shown(self) -> bool:
        """Tells whether the felt marks who covers whom."""
        return self.is_valid() and bool(self.cleaned_data['covers'])

    def missing(self) -> str:
        """Returns what the page says when the settings of a valid form deal nothing."""
        return _MISSING[self.settings().stacks]


@final
class AnswerForm(forms.Form):
    """Hero's answer to a spot dealt before."""

    deal = forms.UUIDField()
    choice = forms.ChoiceField(choices=_CHOICES)
