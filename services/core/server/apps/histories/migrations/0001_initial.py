import uuid

from django.db import migrations, models


def _key() -> tuple[str, models.UUIDField[uuid.UUID, uuid.UUID]]:
    """Returns the UUIDv7 primary key of a model."""
    return (
        'id',
        models.UUIDField(
            default=uuid.uuid7,
            editable=False,
            primary_key=True,
            serialize=False,
        ),
    )


def _money() -> models.DecimalField[object, object]:
    """Returns a field of an amount of dollars and cents."""
    return models.DecimalField(decimal_places=2, max_digits=10)


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Tournament',
            fields=[
                _key(),
                ('number', models.CharField(max_length=32, unique=True)),
            ],
        ),
        migrations.CreateModel(
            name='Upload',
            fields=[
                _key(),
                ('name', models.CharField(max_length=255)),
                ('sha256', models.CharField(max_length=64, unique=True)),
                ('uploaded_at', models.DateTimeField(auto_now_add=True)),
                ('hands', models.PositiveIntegerField()),
                ('summaries', models.PositiveIntegerField()),
            ],
        ),
        migrations.CreateModel(
            name='Summary',
            fields=[
                _key(),
                ('buyin', _money()),
                ('prize_part', _money()),
                ('rake', _money()),
                ('bounty_part', _money()),
                ('place', models.PositiveSmallIntegerField()),
                ('received', _money()),
                (
                    'tournament',
                    models.OneToOneField(
                        on_delete=models.CASCADE,
                        to='histories.tournament',
                    ),
                ),
            ],
        ),
        migrations.CreateModel(
            name='Hand',
            fields=[
                _key(),
                ('number', models.CharField(max_length=32, unique=True)),
                ('played_at', models.DateTimeField()),
                ('final_stage', models.BooleanField()),
                ('raw', models.TextField()),
                (
                    'tournament',
                    models.ForeignKey(
                        db_index=False,
                        on_delete=models.CASCADE,
                        to='histories.tournament',
                    ),
                ),
            ],
            options={
                'indexes': [
                    models.Index(
                        fields=['tournament', 'played_at', 'number'],
                        name='histories_hand_played',
                    ),
                ],
            },
        ),
        migrations.CreateModel(
            name='Setup',
            fields=[
                _key(),
                ('players', models.PositiveSmallIntegerField()),
                ('level', models.PositiveSmallIntegerField()),
                ('small_blind', models.PositiveIntegerField()),
                ('big_blind', models.PositiveIntegerField()),
                ('ante', models.PositiveIntegerField()),
                ('stacks', models.JSONField()),
                ('forced', models.BooleanField()),
                (
                    'hand',
                    models.OneToOneField(
                        on_delete=models.CASCADE,
                        to='histories.hand',
                    ),
                ),
            ],
        ),
    ]
