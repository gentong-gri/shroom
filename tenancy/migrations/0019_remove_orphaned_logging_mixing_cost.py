from django.db import migrations, models


def remove_orphaned_mixing_cost_column(apps, schema_editor):
    model = apps.get_model("tenancy", "BaglogLogging")
    table_name = model._meta.db_table
    column_name = "mixing_cost"
    table = schema_editor.quote_name(table_name)
    column = schema_editor.quote_name(column_name)

    with schema_editor.connection.cursor() as cursor:
        columns = {
            item.name
            for item in schema_editor.connection.introspection.get_table_description(cursor, table_name)
        }
        if column_name not in columns:
            return
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        existing_records = cursor.fetchone()[0]

    if existing_records:
        raise RuntimeError(
            "Kolom tenancy_bagloglogging.mixing_cost masih berisi catatan. "
            "Migrasi dihentikan agar data biaya lama tidak hilang; arsipkan dan tinjau data sebelum memperbaiki skema."
        )

    schema_editor.execute(f"ALTER TABLE {table} DROP COLUMN {column}")


def restore_nullable_mixing_cost_column(apps, schema_editor):
    model = apps.get_model("tenancy", "BaglogLogging")
    table = schema_editor.quote_name(model._meta.db_table)
    column = schema_editor.quote_name("mixing_cost")
    field_type = models.DecimalField(max_digits=19, decimal_places=4).db_type(schema_editor.connection)
    schema_editor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {field_type} NULL")


class Migration(migrations.Migration):
    dependencies = [
        ("tenancy", "0018_repair_logging_machine_overhead"),
    ]

    operations = [
        migrations.RunPython(
            remove_orphaned_mixing_cost_column,
            restore_nullable_mixing_cost_column,
        ),
    ]
