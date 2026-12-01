import django.db.models.deletion
from django.db import migrations, models


def preserve_seed_production_choice(apps, schema_editor):
    Tenant = apps.get_model("tenancy", "Tenant")
    Tenant.objects.filter(has_seed_production=True).update(seed_sourcing="own")


def restore_seed_production_choice(apps, schema_editor):
    Tenant = apps.get_model("tenancy", "Tenant")
    Tenant.objects.filter(seed_sourcing__in=["own", "both"]).update(has_seed_production=True)


class Migration(migrations.Migration):

    dependencies = [
        ("tenancy", "0022_sterilizationrun_material_cost_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="tenant",
            name="seed_sourcing",
            field=models.CharField(
                blank=True,
                choices=[
                    ("own", "Produksi sendiri"),
                    ("purchased", "Membeli dari pemasok"),
                    ("both", "Produksi sendiri dan membeli"),
                ],
                default="",
                max_length=12,
            ),
        ),
        migrations.AddField(
            model_name="tenant",
            name="production_setup_completed_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.RunPython(preserve_seed_production_choice, restore_seed_production_choice),
        migrations.CreateModel(
            name="Variety",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=120)),
                ("code", models.SlugField(max_length=40)),
                ("incubation_days", models.PositiveSmallIntegerField(blank=True, null=True)),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("tenant", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="varieties", to="tenancy.tenant")),
            ],
            options={"ordering": ["name", "id"]},
        ),
        migrations.AddConstraint(
            model_name="variety",
            constraint=models.UniqueConstraint(fields=("tenant", "code"), name="uniq_tenant_variety_code"),
        ),
        migrations.AddConstraint(
            model_name="variety",
            constraint=models.UniqueConstraint(fields=("tenant", "name"), name="uniq_tenant_variety_name"),
        ),
        migrations.RemoveField(
            model_name="tenant",
            name="has_seed_production",
        ),
    ]
