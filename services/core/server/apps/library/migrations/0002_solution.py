import uuid

from django.db import migrations, models
from django.utils import timezone


class Migration(migrations.Migration):
    dependencies = [
        ('library', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Solution',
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
                ('seats', models.JSONField()),
                ('keys', models.JSONField()),
                ('folds', models.JSONField()),
                ('plays', models.BinaryField()),
                ('gains', models.BinaryField()),
                ('solved_at', models.DateTimeField(default=timezone.now)),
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
                        name='library_solution_once',
                    ),
                ],
            },
        ),
    ]
