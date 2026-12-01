from django.db import migrations


def add_hpp_report_feature(apps, schema_editor):
    Feature = apps.get_model("tenancy", "Feature")
    Plan = apps.get_model("tenancy", "Plan")
    PlanFeature = apps.get_model("tenancy", "PlanFeature")

    production = Feature.objects.filter(code="production-baglog").first()
    if production is None:
        return
    feature, _ = Feature.objects.update_or_create(
        code="hpp-report",
        defaults={
            "name": "Laporan HPP",
            "parent_id": production.pk,
            "is_core": False,
            "is_addon": False,
            "is_active": True,
            "sort_order": 35,
        },
    )
    Feature.objects.filter(code="baglog-stock").update(sort_order=36)
    for plan in Plan.objects.filter(features__code="production-baglog").distinct():
        PlanFeature.objects.get_or_create(plan=plan, feature=feature)


def remove_hpp_report_feature(apps, schema_editor):
    Feature = apps.get_model("tenancy", "Feature")
    Feature.objects.filter(code="hpp-report").delete()
    Feature.objects.filter(code="baglog-stock", sort_order=36).update(sort_order=35)


class Migration(migrations.Migration):
    dependencies = [
        ("tenancy", "0043_productionmachine_fuel_rate_liters_per_hour_and_more"),
    ]

    operations = [
        migrations.RunPython(add_hpp_report_feature, remove_hpp_report_feature),
    ]
