import uuid

from django.db import migrations, models
from django.utils import timezone


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Setup',
            fields=[
                (
                    'id',
                    models.UUIDField(
                        default=uuid.uuid7,
                        editable=False,
                        primary_key=True,
                        serialize=False,
                    ),
                ),
                ('hand', models.CharField(max_length=32, unique=True)),
                ('tournament', models.CharField(db_index=True, max_length=32)),
                ('players', models.PositiveSmallIntegerField()),
                ('level', models.PositiveSmallIntegerField()),
                ('small_blind', models.PositiveIntegerField()),
                ('big_blind', models.PositiveIntegerField()),
                ('ante', models.PositiveIntegerField()),
                ('stacks', models.JSONField()),
                ('forced', models.BooleanField()),
            ],
        ),
        migrations.CreateModel(
            name='SolveJob',
            fields=[
                (
                    'id',
                    models.UUIDField(
                        default=uuid.uuid7,
                        editable=False,
                        primary_key=True,
                        serialize=False,
                    ),
                ),
                ('variant', models.CharField(max_length=16)),
                ('status', models.CharField(default='queued', max_length=8)),
                ('error', models.TextField(blank=True, default='')),
                ('queued_at', models.DateTimeField(default=timezone.now)),
                ('started_at', models.DateTimeField(default=timezone.now)),
                ('seconds', models.FloatField(default=0)),
                (
                    'setup',
                    models.ForeignKey(
                        db_index=False,
                        on_delete=models.CASCADE,
                        to='library.setup',
                    ),
                ),
            ],
            options={
                'constraints': [
                    models.UniqueConstraint(
                        fields=('setup', 'variant'),
                        name='library_job_once',
                    ),
                ],
            },
        ),
    ]
