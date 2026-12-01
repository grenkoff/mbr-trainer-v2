from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ('statistics', '0002_knockouts'),
    ]

    operations = [
        migrations.RunSQL(
            'UPDATE statistics_swing SET stale = true',
            reverse_sql=migrations.RunSQL.noop,
        ),
    ]
