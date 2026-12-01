import uuid

from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('trainer', '0002_answer'),
    ]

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
                ('players', models.PositiveSmallIntegerField()),
                ('stacks', models.JSONField()),
                ('forced', models.BooleanField()),
                ('level', models.PositiveSmallIntegerField()),
                ('small_blind', models.PositiveIntegerField()),
                ('big_blind', models.PositiveIntegerField()),
                ('ante', models.PositiveIntegerField()),
            ],
        ),
    ]
