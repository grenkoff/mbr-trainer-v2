import uuid

from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Swing',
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
                ('tournament', models.CharField(max_length=32, unique=True)),
                ('stale', models.BooleanField(default=True)),
                ('rush', models.FloatField(default=0)),
                ('rush_ev', models.FloatField(default=0)),
                ('final', models.FloatField(default=0)),
                ('final_ev', models.FloatField(default=0)),
                ('final_mine', models.FloatField(default=0)),
                ('final_others', models.FloatField(default=0)),
            ],
        ),
    ]
