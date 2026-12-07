from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ('statistics', '0004_charts'),
    ]

    operations = [
        migrations.RunSQL(
            'INSERT INTO statistics_chart (id, tournament, stale) '
            'SELECT uuidv7(), tournament, true FROM statistics_swing '
            'ON CONFLICT (tournament) DO NOTHING',
            reverse_sql=migrations.RunSQL.noop,
        ),
    ]
