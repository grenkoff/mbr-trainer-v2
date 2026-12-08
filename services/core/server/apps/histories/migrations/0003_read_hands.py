import itertools
from typing import Final

import msgspec
from django.apps.registry import Apps
from django.db import migrations
from django.db.backends.base.schema import BaseDatabaseSchemaEditor

from server.apps.histories.logic.hand_text import HandText

_BATCH: Final = 1000


def _read(apps: Apps, schema_editor: BaseDatabaseSchemaEditor) -> None:
    """Keeps every hand uploaded without its reading as read from its text."""
    hands = apps.get_model('histories', 'Hand')
    unread = hands.objects.filter(parsed__isnull=True).order_by('id')
    chunks = unread.only('id', 'raw').iterator(chunk_size=_BATCH)
    for batch in itertools.batched(chunks, _BATCH, strict=False):
        for hand in batch:
            hand.parsed = msgspec.msgpack.encode(HandText(hand.raw).hand())
        hands.objects.bulk_update(batch, ['parsed'])


class Migration(migrations.Migration):
    dependencies = [
        ('histories', '0002_hand_parsed'),
    ]

    operations = [
        migrations.RunPython(_read, migrations.RunPython.noop),
    ]
