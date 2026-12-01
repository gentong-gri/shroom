# Generated manually for explicit seed-material to mushroom-variety mapping.
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("tenancy", "0025_inoculationrun_inoculationallocation_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="material",
            name="seed_variety",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                related_name="seed_materials",
                to="tenancy.variety",
            ),
        ),
        migrations.AddConstraint(
            model_name="material",
            constraint=models.UniqueConstraint(
                condition=models.Q(("seed_variety__isnull", False)),
                fields=("tenant", "seed_variety"),
                name="uniq_tenant_seed_material_variety",
            ),
        ),
    ]
