from django.db import migrations


TRACKER_TABLE = 'locations_initial_service_area_seed'
OPERATING_CITIES = ('Mombasa', 'Kilifi', 'Nairobi', 'Kisumu')


def _normalized(value):
    return (value or '').strip().casefold()


def seed_operating_service_areas(apps, schema_editor):
    ServiceArea = apps.get_model('locations', 'ServiceArea')
    tracker_table = schema_editor.connection.ops.quote_name(TRACKER_TABLE)
    existing = list(ServiceArea.objects.all().order_by('pk'))

    with schema_editor.connection.cursor() as cursor:
        for city in OPERATING_CITIES:
            match = next(
                (
                    area for area in existing
                    if _normalized(area.city) == _normalized(city)
                ),
                None,
            )
            if match is not None:
                continue

            name = city
            if any(area.name == name for area in existing):
                name = f'{city} Service Area'

            area = ServiceArea.objects.create(
                name=name,
                city=city,
                is_active=True,
            )
            existing.append(area)
            cursor.execute(
                f'INSERT INTO {tracker_table} (service_area_id, name, city) VALUES (%s, %s, %s)',
                [area.pk, area.name, area.city],
            )


def reverse_seeded_service_areas(apps, schema_editor):
    ServiceArea = apps.get_model('locations', 'ServiceArea')
    tracker_table = schema_editor.connection.ops.quote_name(TRACKER_TABLE)

    with schema_editor.connection.cursor() as cursor:
        cursor.execute(f'SELECT service_area_id, name, city FROM {tracker_table}')
        tracked = cursor.fetchall()

    for service_area_id, name, city in tracked:
        ServiceArea.objects.filter(
            pk=service_area_id,
            name=name,
            city=city,
            is_active=True,
        ).delete()


class Migration(migrations.Migration):
    dependencies = [('locations', '0002_city_based_addresses')]

    operations = [
        migrations.RunSQL(
            sql=(
                f'CREATE TABLE IF NOT EXISTS "{TRACKER_TABLE}" '
                '(service_area_id bigint PRIMARY KEY, name varchar(120) NOT NULL, city varchar(120) NOT NULL)'
            ),
            reverse_sql=f'DROP TABLE IF EXISTS "{TRACKER_TABLE}"',
        ),
        migrations.RunPython(seed_operating_service_areas, reverse_seeded_service_areas),
    ]
