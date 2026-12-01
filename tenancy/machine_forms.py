from decimal import Decimal

from django import forms
from django.utils import timezone

from .angka_fields import AngkaDecimalField, AngkaInput, AngkaIntegerField
from .models import MachineEnergyRate, ProductionMachine


ENERGY_UNITS = {
    MachineEnergyRate.EnergyType.ELECTRICITY: "kWh",
    MachineEnergyRate.EnergyType.GASOLINE: "liter",
    MachineEnergyRate.EnergyType.DIESEL: "liter",
}


class MachineEnergyRateForm(forms.ModelForm):
    rate_per_unit = AngkaDecimalField(
        label="Harga energi", min_value=0, max_digits=19, decimal_places=4, required=True,
        widget=AngkaInput(attrs={"placeholder": "0"}, preset="rupiah"),
    )

    class Meta:
        model = MachineEnergyRate
        fields = ["energy_type", "rate_per_unit", "effective_from"]
        labels = {"energy_type": "Tenaga Penggerak", "rate_per_unit": "Harga energi", "effective_from": "Berlaku mulai"}
        widgets = {"effective_from": forms.DateInput(attrs={"type": "date"})}

    def __init__(self, *args, tenant=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.tenant = tenant
        self.fields["rate_per_unit"].widget.attrs["data-angka"] = "rupiah"
        for field in self.fields.values():
            field.widget.attrs["class"] = "form-field"

    def clean(self):
        cleaned = super().clean()
        if self.tenant and cleaned.get("energy_type") and cleaned.get("effective_from"):
            duplicate = MachineEnergyRate.objects.filter(
                tenant=self.tenant, energy_type=cleaned["energy_type"],
                effective_from=cleaned["effective_from"],
            )
            if self.instance.pk:
                duplicate = duplicate.exclude(pk=self.instance.pk)
            if duplicate.exists():
                self.add_error("effective_from", "Tarif untuk jenis energi ini sudah tercatat pada tanggal tersebut.")
        return cleaned


class ProductionMachineForm(forms.ModelForm):
    motor_power = AngkaDecimalField(
        label="Daya penggerak", min_value=0, max_digits=12, decimal_places=4,
        widget=AngkaInput(attrs={"placeholder": "0"}, preset="takaran"),
    )
    standard_consumption = AngkaDecimalField(
        label="Konsumsi standar", min_value=0, max_digits=15, decimal_places=6,
        widget=AngkaInput(attrs={"placeholder": "0"}, preset="takaran"),
    )
    basis_baglogs = AngkaIntegerField(
        label="Jumlah baglog acuan", min_value=1, initial=100,
        widget=AngkaInput(preset="int", attrs={"min": "1", "step": "1", "class": "form-field", "inputmode": "numeric"}),
    )
    acquisition_year = AngkaIntegerField(
        label="Tahun perolehan", min_value=1900, required=False,
        widget=AngkaInput(preset="int", attrs={"min": "1900", "inputmode": "numeric"}),
    )
    useful_life_years = AngkaIntegerField(
        label="Umur ekonomis (tahun)", min_value=1, required=False,
        widget=AngkaInput(preset="int", attrs={"min": "1", "inputmode": "numeric"}),
    )
    steamer_capacity = AngkaIntegerField(
        label="Kapasitas Steamer (baglog)", min_value=1, required=False,
        widget=AngkaInput(attrs={"placeholder": "Contoh: 400", "inputmode": "numeric"}, preset="int"),
    )
    acquisition_cost = AngkaDecimalField(
        label="Harga perolehan", min_value=0, max_digits=19, decimal_places=4, required=False,
        widget=AngkaInput(attrs={"placeholder": "0"}, preset="rupiah"),
    )
    residual_value = AngkaDecimalField(
        label="Nilai residu", min_value=0, max_digits=19, decimal_places=4, required=False,
        widget=AngkaInput(attrs={"placeholder": "0"}, preset="rupiah"),
    )

    class Meta:
        model = ProductionMachine
        fields = [
            "name", "category", "energy_type", "motor_power", "standard_consumption",
            "basis_baglogs", "steamer_capacity", "acquisition_year", "acquisition_cost", "useful_life_years",
            "residual_value",
        ]
        labels = {
            "name": "Nama mesin", "category": "Kategori mesin", "energy_type": "Tenaga penggerak",
            "acquisition_year": "Tahun perolehan", "useful_life_years": "Umur ekonomis (tahun)",
        }
        widgets = {}

    def __init__(self, *args, tenant=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.tenant = tenant
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-field")
        energy_type = (self.data.get(self.add_prefix("energy_type")) if self.is_bound else None) or self.initial.get("energy_type") or getattr(self.instance, "energy_type", None)
        unit = ENERGY_UNITS.get(energy_type, "satuan energi")
        self.fields["motor_power"].label = "Daya penggerak (kW/HP)"
        self.fields["standard_consumption"].label = f"Konsumsi standar ({unit})"
        self.fields["basis_baglogs"].help_text = "Masukkan jumlah baglog yang menjadi basis konsumsi standar."
        self.fields["standard_consumption"].help_text = f"Total energi untuk jumlah baglog acuan dalam satuan {unit}; tidak perlu memasukkan durasi."
        # Field teknis dapat tidak dikirim saat tersembunyi; baris ini mengisi nilai netral.
        for field_name in ("energy_type", "motor_power", "standard_consumption", "basis_baglogs"):
            self.fields[field_name].required = False

    def clean(self):
        cleaned = super().clean()
        if "acquisition_cost" in cleaned and cleaned["acquisition_cost"] is None:
            cleaned["acquisition_cost"] = Decimal("0")
        if "residual_value" in cleaned and cleaned["residual_value"] is None:
            cleaned["residual_value"] = Decimal("0")
        category = cleaned.get("category")
        is_steamer = category == ProductionMachine.Category.STEAMER
        if is_steamer:
            # Steamer tidak memakai penggerak atau energi; penyusutan tetap berlaku.
            cleaned.update({
                "energy_type": MachineEnergyRate.EnergyType.ELECTRICITY,
                "motor_power": Decimal("0"),
                "standard_consumption": Decimal("0"),
                "basis_baglogs": 1,
            })
        else:
            for field_name in ("motor_power", "standard_consumption", "basis_baglogs"):
                if cleaned.get(field_name) in (None, ""):
                    self.add_error(field_name, "Field ini wajib diisi untuk mesin dengan penggerak.")
            energy_type = cleaned.get("energy_type")
            if not energy_type:
                self.add_error("energy_type", "Pilih tenaga penggerak mesin.")
            elif self.tenant and not MachineEnergyRate.objects.filter(
                tenant=self.tenant, energy_type=energy_type, effective_from__lte=timezone.localdate(),
            ).exists():
                self.add_error("energy_type", "Tambahkan tarif energi tenant yang berlaku sebelum mendaftarkan mesin ini.")
        if cleaned.get("name") and self.tenant:
            duplicate = ProductionMachine.objects.filter(tenant=self.tenant, name__iexact=cleaned["name"])
            if self.instance.pk:
                duplicate = duplicate.exclude(pk=self.instance.pk)
            if duplicate.exists():
                self.add_error("name", "Nama mesin sudah digunakan pada tenant ini.")
        if cleaned.get("residual_value") and cleaned.get("acquisition_cost") is not None and cleaned["residual_value"] > cleaned["acquisition_cost"]:
            self.add_error("residual_value", "Nilai residu tidak boleh melebihi harga perolehan.")
        category = cleaned.get("category")
        capacity = cleaned.get("steamer_capacity")
        if category == ProductionMachine.Category.STEAMER and not capacity:
            self.add_error("steamer_capacity", "Kapasitas Steamer wajib diisi dan harus lebih dari nol.")
        elif category != ProductionMachine.Category.STEAMER:
            cleaned["steamer_capacity"] = None
        acquisition_year = cleaned.get("acquisition_year")
        if acquisition_year and acquisition_year > timezone.localdate().year:
            self.add_error("acquisition_year", "Tahun perolehan tidak boleh di masa depan.")
        if cleaned.get("useful_life_years") == 0:
            self.add_error("useful_life_years", "Umur ekonomis harus lebih dari nol tahun.")
        return cleaned


class MachineCostCalculatorForm(forms.Form):
    machine = forms.ModelChoiceField(label="Mesin", queryset=ProductionMachine.objects.none())
    baglog_quantity = AngkaIntegerField(
        label="Jumlah baglog estimasi", min_value=1, initial=100,
        widget=AngkaInput(preset="int", attrs={"min": "1", "step": "1", "inputmode": "numeric"}),
    )

    def __init__(self, *args, tenant=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["machine"].queryset = ProductionMachine.objects.filter(tenant=tenant, is_active=True) if tenant else ProductionMachine.objects.none()
        self.fields["baglog_quantity"].widget.attrs.update({"class": "form-field", "min": "1", "step": "1"})
        self.fields["machine"].widget.attrs["class"] = "form-field"
