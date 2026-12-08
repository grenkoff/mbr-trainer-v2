from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ('histories', '0002_hand_parsed'),
    ]

    operations = [
        migrations.RunPython(migrations.RunPython.noop, migrations.RunPython.noop),
    ]
