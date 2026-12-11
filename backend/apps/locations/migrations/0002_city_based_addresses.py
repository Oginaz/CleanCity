from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('locations', '0001_initial')]

    operations = [
        migrations.RenameField(model_name='address', old_name='address_line', new_name='street_address'),
        migrations.AddField(model_name='servicearea', name='city', field=models.CharField(blank=True, default='', max_length=120)),
        migrations.RemoveField(model_name='address', name='latitude'),
        migrations.RemoveField(model_name='address', name='longitude'),
        migrations.RemoveField(model_name='address', name='service_area'),
        migrations.RemoveField(model_name='servicearea', name='min_latitude'),
        migrations.RemoveField(model_name='servicearea', name='max_latitude'),
        migrations.RemoveField(model_name='servicearea', name='min_longitude'),
        migrations.RemoveField(model_name='servicearea', name='max_longitude'),
    ]
