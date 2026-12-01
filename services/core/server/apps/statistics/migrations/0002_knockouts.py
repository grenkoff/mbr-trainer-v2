from typing import Final

from django.db import migrations, models

_SWING: Final = 'swing'


class Migration(migrations.Migration):
    dependencies = [
        ('statistics', '0001_swings'),
    ]

    operations = [
        migrations.AddField(
            model_name=_SWING,
            name='knockouts',
            field=models.FloatField(db_default=0, default=0),
        ),
        migrations.AddField(
            model_name=_SWING,
            name='knockouts_rush',
            field=models.FloatField(db_default=0, default=0),
        ),
        migrations.AddField(
            model_name=_SWING,
            name='knockouts_rush_ev',
            field=models.FloatField(db_default=0, default=0),
        ),
        migrations.AddField(
            model_name=_SWING,
            name='luck_mine',
            field=models.FloatField(db_default=0, default=0),
        ),
        migrations.AddField(
            model_name=_SWING,
            name='luck_others',
            field=models.FloatField(db_default=0, default=0),
        ),
        migrations.AddField(
            model_name=_SWING,
            name='start',
            field=models.FloatField(db_default=0, default=0),
        ),
        migrations.RunSQL(
            'UPDATE statistics_swing SET stale = true',
            reverse_sql=migrations.RunSQL.noop,
        ),
    ]
