from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ('statistics', '0007_queue_digests'),
    ]

    operations = [
        migrations.RunSQL(
            'UPDATE statistics_digest SET stale = true, version = version + 1',
            reverse_sql=migrations.RunSQL.noop,
        ),
    ]
