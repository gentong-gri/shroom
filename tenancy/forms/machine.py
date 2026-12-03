from decimal import Decimal

from django import forms
from django.utils import timezone

from .angka import AngkaDecimalField, AngkaInput, AngkaIntegerField
from ..models import MachineEnergyRate, ProductionMachine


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
        self.fields["rate_per_unit"].help_text = "Listrik: total tagihan ÷ total kWh. BBM: harga per liter."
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
    motor_power_hp = AngkaDecimalField(
        label="Daya motor (HP)", min_value=Decimal("0.0001"), max_digits=12, decimal_places=4, required=False,
        widget=AngkaInput(attrs={"placeholder": "Contoh: 1"}, preset="takaran"),
    )
    motor_efficiency_percent = AngkaDecimalField(
        label="Efisiensi motor (%)", min_value=Decimal("0.01"), max_value=Decimal("100"),
        max_digits=5, decimal_places=2, required=False,
        widget=AngkaInput(attrs={"placeholder": "85"}, preset="takaran"),
    )
    throughput_baglogs_per_hour = AngkaDecimalField(
        label="Throughput (baglog/jam)", min_value=Decimal("0.0001"), max_digits=15, decimal_places=4, required=False,
        widget=AngkaInput(attrs={"placeholder": "Contoh: 500"}, preset="takaran"),
    )
    fuel_rate_liters_per_hour = AngkaDecimalField(
        label="Laju BBM (liter/jam)", min_value=Decimal("0"), max_digits=12, decimal_places=4, required=False,
        widget=AngkaInput(attrs={"placeholder": "Contoh: 1,2"}, preset="takaran"),
    )
    rate_per_unit = AngkaDecimalField(
        label="Tarif energi", min_value=Decimal("0"), max_digits=19, decimal_places=4, required=False,
        widget=AngkaInput(attrs={"placeholder": "0"}, preset="rupiah"),
    )
    effective_from = forms.DateField(
        label="Tarif berlaku mulai", required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    acquisition_date = forms.DateField(
        label="Tanggal perolehan", required=True,
        input_formats=["%Y-%m-%d"],
        widget=forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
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
            "name", "category", "energy_type", "motor_power_hp", "motor_efficiency_percent",
            "throughput_baglogs_per_hour", "fuel_rate_liters_per_hour", "steamer_capacity",
            "acquisition_date", "payment_type", "acquisition_cost", "useful_life_years", "residual_value",
        ]
        labels = {
            "name": "Nama mesin", "category": "Kategori mesin", "energy_type": "Tenaga penggerak",
            "acquisition_date": "Tanggal perolehan", "payment_type": "Pembayaran perolehan",
            "useful_life_years": "Umur ekonomis (tahun)",
        }

    def __init__(self, *args, tenant=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.tenant = tenant
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-field")
        self.fields["rate_per_unit"].widget.attrs["data-angka"] = "rupiah"
        self.fields["effective_from"].widget.attrs["type"] = "date"
        if not self.is_bound and not self.instance.pk:
            self.fields["motor_efficiency_percent"].initial = Decimal("85")
        self.fields["motor_power_hp"].help_text = "Daya mekanik motor. 1 HP = 0,746 kW."
        self.fields["motor_efficiency_percent"].help_text = "Dipakai untuk listrik. Default 85%; boleh diubah tenant."
        self.fields["throughput_baglogs_per_hour"].help_text = "Hasil pengamatan tenant: jumlah baglog selesai per jam."
        self.fields["fuel_rate_liters_per_hour"].help_text = "Dari manual mesin; khusus bensin/solar."
        self.fields["rate_per_unit"].help_text = "Listrik: total tagihan ÷ total kWh. BBM: harga per liter. Kosongkan bila tarif aktif sudah ada."
        self.fields["effective_from"].help_text = "Isi bila menambahkan tarif baru bersama mesin ini."
        self.fields["acquisition_date"].help_text = "Menjadi dasar awal perhitungan penyusutan mesin."
        self.fields["payment_type"].help_text = "Tunai mengurangi kas; kredit menambah utang usaha."
        for field_name in (
            "energy_type", "motor_power_hp", "motor_efficiency_percent",
            "throughput_baglogs_per_hour", "fuel_rate_liters_per_hour",
            "steamer_capacity", "acquisition_cost",
            "useful_life_years", "residual_value",
        ):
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
            cleaned.update({
                "energy_type": MachineEnergyRate.EnergyType.ELECTRICITY,
                "motor_power": Decimal("0"),
                "standard_consumption": Decimal("0"),
                "basis_baglogs": 1,
                "motor_power_hp": None,
                "motor_efficiency_percent": None,
                "throughput_baglogs_per_hour": None,
                "fuel_rate_liters_per_hour": None,
                "rate_per_unit": None,
                "effective_from": None,
            })
        else:
            energy_type = cleaned.get("energy_type")
            if not energy_type:
                self.add_error("energy_type", "Pilih tenaga penggerak mesin.")
            throughput = cleaned.get("throughput_baglogs_per_hour")
            if energy_type == MachineEnergyRate.EnergyType.ELECTRICITY:
                if cleaned.get("motor_power_hp") is None:
                    self.add_error("motor_power_hp", "Daya motor wajib diisi untuk mesin listrik.")
                if cleaned.get("motor_efficiency_percent") is None:
                    cleaned["motor_efficiency_percent"] = Decimal("85")
                if throughput is None:
                    self.add_error("throughput_baglogs_per_hour", "Throughput wajib diisi.")
                cleaned["fuel_rate_liters_per_hour"] = None
            elif energy_type in {MachineEnergyRate.EnergyType.GASOLINE, MachineEnergyRate.EnergyType.DIESEL}:
                if throughput is None:
                    self.add_error("throughput_baglogs_per_hour", "Throughput wajib diisi.")
                if cleaned.get("fuel_rate_liters_per_hour") is None:
                    self.add_error("fuel_rate_liters_per_hour", "Laju BBM wajib diisi untuk mesin bensin/solar.")
                cleaned["motor_power_hp"] = None
                cleaned["motor_efficiency_percent"] = None
            rate_value = cleaned.get("rate_per_unit")
            effective = cleaned.get("effective_from")
            has_active = bool(self.tenant and energy_type and MachineEnergyRate.objects.filter(
                tenant=self.tenant, energy_type=energy_type, effective_from__lte=timezone.localdate(),
            ).exists())
            if rate_value is None and effective is None:
                if not has_active:
                    self.add_error("rate_per_unit", "Tambahkan tarif energi tenant yang berlaku untuk mesin ini.")
            else:
                if rate_value is None:
                    self.add_error("rate_per_unit", "Isi tarif energi atau kosongkan kedua field tarif.")
                if effective is None:
                    self.add_error("effective_from", "Isi tanggal berlaku tarif.")
                elif effective > timezone.localdate():
                    self.add_error("effective_from", "Tarif yang dipakai mesin harus berlaku hari ini atau lebih awal.")
                elif self.tenant and energy_type and MachineEnergyRate.objects.filter(
                    tenant=self.tenant, energy_type=energy_type, effective_from=effective,
                ).exists():
                    self.add_error("effective_from", "Tarif untuk jenis energi ini sudah tercatat pada tanggal tersebut.")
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
        acquisition_date = cleaned.get("acquisition_date")
        if acquisition_date and acquisition_date > timezone.localdate():
            self.add_error("acquisition_date", "Tanggal perolehan tidak boleh di masa depan.")
        if acquisition_date and acquisition_date.year < 1900:
            self.add_error("acquisition_date", "Tanggal perolehan tidak boleh sebelum tahun 1900.")
        if cleaned.get("useful_life_years") == 0:
            self.add_error("useful_life_years", "Umur ekonomis harus lebih dari nol tahun.")
        return cleaned

    def save(self, commit=True):
        machine = super().save(commit=False)
        if machine.category == ProductionMachine.Category.STEAMER:
            machine.motor_power = Decimal("0")
            machine.standard_consumption = Decimal("0")
            machine.basis_baglogs = 1
            machine.motor_power_hp = None
            machine.motor_efficiency_percent = None
            machine.throughput_baglogs_per_hour = None
            machine.fuel_rate_liters_per_hour = None
        if commit:
            machine.save()
        return machine


class MachineCostCalculatorForm(forms.Form):
    machine = forms.ModelChoiceField(label="Mesin", queryset=ProductionMachine.objects.none())
    baglog_quantity = AngkaIntegerField(
        label="Jumlah baglog estimasi", min_value=1, initial=100,
        widget=AngkaInput(preset="int", attrs={"min": "1", "step": "1", "inputmode": "numeric"}),
    )

    def __init__(self, *args, tenant=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["machine"].queryset = (
            ProductionMachine.objects.filter(tenant=tenant, is_active=True).exclude(category=ProductionMachine.Category.STEAMER)
            if tenant else ProductionMachine.objects.none()
        )
        self.fields["baglog_quantity"].widget.attrs.update({"class": "form-field", "min": "1", "step": "1"})
        self.fields["machine"].widget.attrs["class"] = "form-field"
