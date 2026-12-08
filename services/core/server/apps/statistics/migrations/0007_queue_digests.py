from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ('statistics', '0006_digests'),
    ]

    operations = [
        migrations.RunSQL(
            'INSERT INTO statistics_digest (id, tournament, stale, version) '
            'SELECT uuidv7(), tournament, true, 1 FROM statistics_chart '
            'ON CONFLICT (tournament) DO NOTHING',
            reverse_sql=migrations.RunSQL.noop,
        ),
    ]
