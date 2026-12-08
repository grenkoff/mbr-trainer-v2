from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('histories', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='hand',
            name='parsed',
            field=models.BinaryField(null=True),
        ),
    ]
