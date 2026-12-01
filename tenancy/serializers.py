from rest_framework import serializers
from .models import Material, MaterialBalance, MaterialPhase, MaterialUse, UnitOfMeasure


class UnitOfMeasureSerializer(serializers.ModelSerializer):
    class Meta:
        model = UnitOfMeasure
        fields = ["id", "code", "name"]


class MaterialBalanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = MaterialBalance
        fields = ["on_hand", "average_unit_cost", "updated_at"]


class MaterialSerializer(serializers.ModelSerializer):
    unit_name = serializers.CharField(source="unit.name", read_only=True)
    material_use_name = serializers.CharField(source="material_use.name", read_only=True, allow_null=True)
    production_phases = serializers.PrimaryKeyRelatedField(
        many=True, queryset=MaterialPhase.objects.none(), required=False,
    )
    production_phase_names = serializers.SerializerMethodField()
    balance = MaterialBalanceSerializer(read_only=True)

    class Meta:
        model = Material
        fields = ["id", "name", "kind", "unit", "unit_name", "material_use", "material_use_name", "production_phases", "production_phase_names", "minimum_stock", "unit_price", "is_active", "balance", "created_at", "updated_at"]
        read_only_fields = ["id", "is_active", "created_at", "updated_at"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        tenant = self.context.get("tenant")
        if tenant:
            # many=True: queryset berada di child_relation, bukan field induk.
            self.fields["production_phases"].child_relation.queryset = MaterialPhase.objects.filter(tenant=tenant)

    def get_production_phase_names(self, material):
        return [phase.name for phase in material.production_phases.all()]

    def validate(self, attrs):
        tenant = self.context.get("tenant")
        phases = attrs.get("production_phases")
        if phases is None:
            phases = list(self.instance.production_phases.all()) if self.instance else []
        if tenant and any(phase.tenant_id != tenant.id for phase in phases):
            raise serializers.ValidationError({"production_phases": "Fase produksi tidak dimiliki tenant aktif."})
        candidate = self.instance or Material(tenant=tenant)
        for field, value in attrs.items():
            if field != "production_phases":
                setattr(candidate, field, value)
        if tenant:
            candidate.tenant = tenant
        try:
            candidate.validate_phase_rules(phases)
        except ValueError as error:
            raise serializers.ValidationError(str(error)) from error
        return attrs

    def validate_material_use(self, material_use):
        tenant = self.context.get("tenant")
        if material_use and tenant and material_use.tenant_id != tenant.id:
            raise serializers.ValidationError("Klasifikasi penggunaan tidak dimiliki tenant aktif.")
        return material_use

    def validate_unit(self, unit):
        tenant = self.context.get("tenant")
        if tenant and unit.tenant_id != tenant.id:
            raise serializers.ValidationError("Satuan tidak dimiliki tenant aktif.")
        return unit
