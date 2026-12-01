from django.db import migrations


def ensure_machine_overhead_column(apps, schema_editor):
    model = apps.get_model("tenancy", "BaglogLogging")
    table_name = model._meta.db_table
    column_name = model._meta.get_field("machine_overhead").column
    with schema_editor.connection.cursor() as cursor:
        existing_columns = {
            column.name
            for column in schema_editor.connection.introspection.get_table_description(cursor, table_name)
        }
    if column_name in existing_columns:
        return

    field = model._meta.get_field("machine_overhead")
    table = schema_editor.quote_name(table_name)
    column = schema_editor.quote_name(column_name)
    schema_editor.execute(
        f"ALTER TABLE {table} ADD COLUMN {column} {field.db_type(schema_editor.connection)} NOT NULL DEFAULT 0"
    )


class Migration(migrations.Migration):
    dependencies = [
        ("tenancy", "0017_bagloglogging_baglogloggingmaterial_and_more"),
    ]

    operations = [
        migrations.RunPython(ensure_machine_overhead_column, migrations.RunPython.noop),
    ]
