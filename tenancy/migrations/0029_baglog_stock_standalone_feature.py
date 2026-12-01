from django.db import migrations


def add_stock_feature(apps, schema_editor):
    Feature = apps.get_model("tenancy", "Feature")
    Plan = apps.get_model("tenancy", "Plan")
    PlanFeature = apps.get_model("tenancy", "PlanFeature")

    stock, _ = Feature.objects.get_or_create(
        code="baglog-stock",
        defaults={
            "name": "Stok Baglog",
            "description": "Pelacakan lot baglog, saldo lokasi, rak, dan QR.",
            "sort_order": 35,
            "is_active": True,
            "is_core": False,
            "is_addon": False,
            "parent_id": None,
        },
    )
    # Beri akses ke paket yang saat ini memuat Produksi Baglog, supaya
    # pemisahan menu tidak mencabut akses tenant yang sudah berjalan.
    for plan in Plan.objects.filter(features__code="production-baglog").distinct():
        PlanFeature.objects.get_or_create(plan_id=plan.pk, feature_id=stock.pk)


def remove_stock_feature(apps, schema_editor):
    Feature = apps.get_model("tenancy", "Feature")
    Feature.objects.filter(code="baglog-stock").delete()


class Migration(migrations.Migration):
    dependencies = [("tenancy", "0028_bagloglocation_baglograck_location_and_more")]

    operations = [migrations.RunPython(add_stock_feature, remove_stock_feature)]
