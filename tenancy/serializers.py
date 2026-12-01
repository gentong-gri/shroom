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
    production_phase_name = serializers.CharField(source="production_phase.name", read_only=True, allow_null=True)
    balance = MaterialBalanceSerializer(read_only=True)

    class Meta:
        model = Material
        fields = ["id", "name", "kind", "unit", "unit_name", "material_use", "material_use_name", "production_phase", "production_phase_name", "minimum_stock", "unit_price", "is_active", "balance", "created_at", "updated_at"]
        read_only_fields = ["id", "is_active", "created_at", "updated_at"]

    def validate_production_phase(self, phase):
        tenant = self.context.get("tenant")
        if phase and tenant and phase.tenant_id != tenant.id:
            raise serializers.ValidationError("Fase produksi tidak dimiliki tenant aktif.")
        return phase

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
