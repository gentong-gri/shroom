"""Formulir pencatatan run Sterilisasi dan bahan langsung."""

import re
from decimal import Decimal

from django import forms
from django.utils import timezone
from .angka import AngkaDecimalField, AngkaInput, AngkaIntegerField
from ..domain.material_filters import sterilization_materials
from ..models import ProductionMachine


class SterilizationRunForm(forms.Form):
    process_date = forms.DateField(
        label="Tanggal Sterilisasi", initial=timezone.localdate,
        input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date", "class": "form-field"}),
    )
    machine = forms.ModelChoiceField(
        label="Steamer",
        queryset=ProductionMachine.objects.none(),
        widget=forms.Select(attrs={"class": "form-field", "data-sterilization-machine": "true"}),
    )
    reject_count = AngkaIntegerField(
        label="Baglog reject",
        min_value=0,
        initial=0,
        widget=AngkaInput(attrs={"class": "form-field", "placeholder": "0", "inputmode": "numeric", "data-sterilization-reject": "true"}, preset="int"),
    )

    def __init__(self, *args, tenant=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.tenant = tenant
        self.fields["machine"].queryset = ProductionMachine.objects.filter(
            tenant=tenant,
            category=ProductionMachine.Category.STEAMER,
            is_active=True,
            steamer_capacity__gt=0,
        ) if tenant else ProductionMachine.objects.none()
        self.materials = list(sterilization_materials(tenant).select_related("unit", "balance"))
        self.material_by_id = {str(material.pk): material for material in self.materials}
        self.material_lines = []
        if self.is_bound:
            indices = sorted(
                {match.group(1) for key in self.data if (match := re.fullmatch(r"material_id_(\d+)", key))},
                key=int,
            )
            for index in indices:
                self.fields[f"material_id_{index}"] = forms.ChoiceField(
                    required=False,
                    choices=[("", "Pilih bahan Sterilisasi…"), *[(str(item.pk), item.name) for item in self.materials]],
                    error_messages={"invalid_choice": "Bahan tidak tersedia untuk fase Sterilisasi tenant ini."},
                    widget=forms.Select(attrs={"class": "form-field min-w-0"}),
                )
                self.fields[f"material_qty_{index}"] = AngkaDecimalField(
                    required=False, max_digits=15, decimal_places=4, min_value=Decimal("0.0001"),
                    label="Jumlah bahan",
                    widget=AngkaInput(preset="qty", attrs={"class": "form-field min-w-0", "placeholder": "0"}),
                )

    def clean(self):
        cleaned = super().clean()
        machine = cleaned.get("machine")
        if machine and (not self.tenant or machine.tenant_id != self.tenant.pk or not machine.steamer_capacity):
            self.add_error("machine", "Pilih Steamer aktif dengan kapasitas yang sudah diatur.")

        submitted = {}
        for key in self.data:
            match = re.fullmatch(r"material_id_(\d+)", key)
            if not match:
                continue
            index = match.group(1)
            material_id = self.data.get(key, "").strip()
            quantity_key = f"material_qty_{index}"
            raw_quantity = self.data.get(quantity_key, "").strip()
            if not material_id and not raw_quantity:
                continue
            if not material_id:
                self.add_error(key, "Pilih bahan untuk baris ini.")
                continue
            material = self.material_by_id.get(material_id)
            if material is None:
                self.add_error(key, "Bahan tidak tersedia untuk fase Sterilisasi tenant ini.")
                continue
            if not raw_quantity:
                self.add_error(quantity_key, "Jumlah bahan wajib diisi.")
                continue
            try:
                quantity = AngkaDecimalField(
                    max_digits=15, decimal_places=4, min_value=Decimal("0.0001"),
                ).clean(raw_quantity)
            except forms.ValidationError as error:
                self.add_error(quantity_key, error)
                continue
            if material.pk in submitted:
                self.add_error(key, "Setiap bahan hanya boleh dipilih satu kali.")
                continue
            submitted[material.pk] = (material, quantity)

        self.material_lines = list(submitted.values())
        if self.materials and not self.material_lines:
            self.add_error(None, "Tambahkan minimal satu bahan untuk pencatatan Sterilisasi.")
        return cleaned
