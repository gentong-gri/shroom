from django.db import migrations


def rename_feature(apps, schema_editor):
    Feature = apps.get_model("tenancy", "Feature")
    Feature.objects.filter(code="baglog-stock").update(name="Manajemen Baglog")


def restore_feature_name(apps, schema_editor):
    Feature = apps.get_model("tenancy", "Feature")
    Feature.objects.filter(code="baglog-stock").update(name="Stok Baglog")


class Migration(migrations.Migration):
    dependencies = [("tenancy", "0029_baglog_stock_standalone_feature")]

    operations = [
        migrations.RunPython(rename_feature, restore_feature_name),
    ]
