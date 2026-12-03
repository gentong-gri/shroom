from datetime import date

from django.db import migrations, models


def copy_year_to_date(apps, schema_editor):
    ProductionMachine = apps.get_model("tenancy", "ProductionMachine")
    db_alias = schema_editor.connection.alias
    machines = (
        ProductionMachine.objects.using(db_alias)
        .exclude(acquisition_year__isnull=True)
        .only("pk", "acquisition_year")
    )
    for machine in machines.iterator():
        machine.acquisition_date = date(machine.acquisition_year, 1, 1)
        machine.save(using=db_alias, update_fields=["acquisition_date"])


def copy_date_to_year(apps, schema_editor):
    ProductionMachine = apps.get_model("tenancy", "ProductionMachine")
    db_alias = schema_editor.connection.alias
    machines = (
        ProductionMachine.objects.using(db_alias)
        .exclude(acquisition_date__isnull=True)
        .only("pk", "acquisition_date")
    )
    for machine in machines.iterator():
        machine.acquisition_year = machine.acquisition_date.year
        machine.save(using=db_alias, update_fields=["acquisition_year"])


class Migration(migrations.Migration):

    dependencies = [
        ("tenancy", "0053_authevent"),
    ]

    operations = [
        migrations.AddField(
            model_name="productionmachine",
            name="acquisition_date",
            field=models.DateField(blank=True, null=True),
        ),
        migrations.RunPython(copy_year_to_date, copy_date_to_year),
        migrations.RemoveField(
            model_name="productionmachine",
            name="acquisition_year",
        ),
    ]
