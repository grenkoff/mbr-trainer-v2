import uuid

from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('trainer', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Answer',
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
                ('answered_at', models.DateTimeField(unique=True)),
                ('players', models.PositiveSmallIntegerField()),
                ('position', models.CharField(max_length=8)),
                ('kind', models.CharField(max_length=8)),
                ('difficulty', models.CharField(max_length=16)),
                ('model', models.CharField(max_length=16)),
                ('hand', models.CharField(max_length=8)),
                ('correct', models.BooleanField()),
                ('cost', models.FloatField()),
                ('gap', models.FloatField()),
                ('rating', models.FloatField()),
            ],
            options={
                'indexes': [
                    models.Index(
                        fields=['players', 'answered_at'],
                        name='trainer_answer_table',
                    ),
                ],
            },
        ),
    ]
