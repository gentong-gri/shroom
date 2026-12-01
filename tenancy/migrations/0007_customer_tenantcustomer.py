from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ("tenancy", "0006_materialbalance_inventory_value_and_more"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name="Customer",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=160)),
                ("email", models.EmailField(blank=True, max_length=254)),
                ("phone", models.CharField(blank=True, max_length=30)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["name", "id"]},
        ),
        migrations.CreateModel(
            name="TenantCustomer",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("is_buyer", models.BooleanField(default=False)),
                ("is_supplier", models.BooleanField(default=False)),
                ("is_active", models.BooleanField(default=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("customer", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="tenant_links", to="tenancy.customer")),
                ("created_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL)),
                ("tenant", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="customer_links", to="tenancy.tenant")),
            ],
            options={"ordering": ["customer__name", "id"]},
        ),
        migrations.AddConstraint(
            model_name="tenantcustomer",
            constraint=models.UniqueConstraint(fields=("tenant", "customer"), name="uniq_tenant_customer_link"),
        ),
        migrations.AddConstraint(
            model_name="tenantcustomer",
            constraint=models.CheckConstraint(condition=models.Q(("is_buyer", True), ("is_supplier", True), _connector="OR"), name="tenant_customer_has_role"),
        ),
        migrations.AddIndex(
            model_name="tenantcustomer",
            index=models.Index(fields=["tenant", "is_active"], name="tenancy_ten_tenant__b2a115_idx"),
        ),
    ]
