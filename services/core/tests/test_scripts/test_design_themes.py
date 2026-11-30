"""Tests of the report of themes of the design system."""

from pathlib import Path
from typing import Final

import pytest

from scripts.design import ThemeReport

_THEMES: Final = Path('server/common/django/styles/themes.css')

_GOOD_THEME: Final = """
[data-theme="plain"] {
  --ds-surface: #ffffff;
  --ds-surface-raised: #f8fafc;
  --ds-ink: #0f172a;
  --ds-ink-muted: #475569;
  --ds-line: #e2e8f0;
  --ds-accent: #1d4ed8;
  --ds-accent-ink: #ffffff;
  --ds-danger: #b91c1c;
  --ds-play: #bbf7d0;
  --ds-fold: #fecaca;
  --ds-font-body: system-ui, sans-serif;
  --ds-font-heading: Georgia, serif;
  --ds-radius-control: 0.375rem;
  --ds-radius-card: 0.5rem;
  --ds-shadow-card: none;
}
"""


def test_complete_readable_theme_passes() -> None:
    assert not list(ThemeReport(_GOOD_THEME).problems())


def test_theme_without_a_token_is_reported() -> None:
    theme = _GOOD_THEME.replace('  --ds-danger: #b91c1c;\n', '')
    assert list(ThemeReport(theme).problems()) == [
        'theme plain has no token --ds-danger',
    ]


def test_theme_without_play_colours_is_reported() -> None:
    theme = _GOOD_THEME.replace('  --ds-play: #bbf7d0;\n', '')
    assert list(ThemeReport(theme).problems()) == [
        'theme plain has no token --ds-play',
    ]


@pytest.mark.parametrize('token', ['play', 'fold'])
def test_unreadable_text_on_play_colours_is_reported(token: str) -> None:
    theme = _GOOD_THEME.replace(f'--ds-{token}: #', f'--ds-{token}: #1f2937; --x: #')
    problems = list(ThemeReport(theme).problems())
    assert len(problems) == 1
    assert problems[0].startswith(f'theme plain: ink on {token}')


def test_theme_with_low_contrast_is_reported() -> None:
    theme = _GOOD_THEME.replace('--ds-ink-muted: #475569', '--ds-ink-muted: #cbd5e1')
    problems = list(ThemeReport(theme).problems())
    assert len(problems) == 1
    assert problems[0].startswith('theme plain: ink-muted on surface')


def test_contrast_is_checked_past_a_missing_token() -> None:
    theme = _GOOD_THEME.replace('  --ds-ink: #0f172a;\n', '').replace(
        '--ds-danger: #b91c1c',
        '--ds-danger: #fca5a5',
    )
    problems = list(ThemeReport(theme).problems())
    assert problems[0] == 'theme plain has no token --ds-ink'
    assert problems[1].startswith('theme plain: danger on surface')


def test_contrast_of_four_and_a_half_is_readable() -> None:
    theme = _GOOD_THEME.replace('--ds-ink-muted: #475569', '--ds-ink-muted: #6c7b67')
    assert not list(ThemeReport(theme).problems())


def test_no_theme_is_reported() -> None:
    assert list(ThemeReport('').problems()) == ['no theme is defined']


def test_themes_of_the_site_pass() -> None:
    themes = _THEMES.read_text(encoding='utf-8')
    assert not list(ThemeReport(themes).problems())
