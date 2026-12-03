"""Mesin produksi dan tarif energi."""

from .base import _TenantApplicationTestCase
from .base import *  # noqa: F401,F403


class MachineTests(_TenantApplicationTestCase):

    def test_machine_rate_form_and_estimator_are_tenant_scoped_and_use_power_and_throughput(self):
        from core.machine_costing import estimate_electric_machine_cost
        from ..forms.machine import ProductionMachineForm

        rate = MachineEnergyRate.objects.create(
            tenant=self.tenant, energy_type=MachineEnergyRate.EnergyType.ELECTRICITY,
            rate_per_unit=Decimal("1500"), effective_from=timezone.localdate(),
        )
        self.assertEqual(MachineEnergyRate.objects.filter(tenant=self.other_tenant).count(), 0)
        form = ProductionMachineForm(data={
            "name": "Mixer Uji", "category": ProductionMachine.Category.MIXER,
            "energy_type": MachineEnergyRate.EnergyType.ELECTRICITY, "motor_power_hp": "1,5",
            "motor_efficiency_percent": "85", "throughput_baglogs_per_hour": "500",
            "steamer_capacity": "", "acquisition_date": "2024-01-15", "payment_type": "cash", "acquisition_cost": "12.000.000",
            "useful_life_years": "8", "residual_value": "1.000.000",
        }, tenant=self.tenant)
        self.assertTrue(form.is_valid(), form.errors)
        machine = form.save(commit=False)
        machine.tenant = self.tenant
        machine.save()
        self.assertEqual(machine.energy_unit, "kWh")
        self.assertEqual(machine.acquisition_date.isoformat(), "2024-01-15")
        self.assertIsNone(machine.steamer_capacity)
        result = estimate_electric_machine_cost(
            motor_power_hp=machine.motor_power_hp,
            efficiency_percent=machine.motor_efficiency_percent,
            throughput_baglogs_per_hour=machine.throughput_baglogs_per_hour,
            baglog_quantity=1000, rate_per_unit=rate.rate_per_unit,
        )
        self.assertEqual(result["energy_quantity"], Decimal("2.632941"))
        self.assertEqual(result["total_cost"], Decimal("3949.4118"))
        self.assertEqual(result["cost_per_baglog"], Decimal("3.9494"))
        self.client.force_login(self.owner)
        response = self.client.post("/settings/machines/", {
            "action": "save_rate", "energy_type": MachineEnergyRate.EnergyType.GASOLINE,
            "rate_per_unit": "1.500", "effective_from": timezone.localdate().isoformat(),
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(MachineEnergyRate.objects.filter(tenant=self.tenant).count(), 2)

    def test_machine_acquisition_date_is_required_not_future_and_not_before_1900(self):
        from datetime import timedelta
        from ..forms.machine import ProductionMachineForm

        base = {
            "name": "Mixer Tanggal", "category": ProductionMachine.Category.MIXER,
            "energy_type": MachineEnergyRate.EnergyType.ELECTRICITY,
            "motor_power_hp": "1", "motor_efficiency_percent": "85",
            "throughput_baglogs_per_hour": "500", "steamer_capacity": "",
            "payment_type": "cash", "acquisition_cost": "12.000.000", "useful_life_years": "8",
            "residual_value": "1.000.000",
        }
        form = ProductionMachineForm(data=base, tenant=self.tenant)
        self.assertFalse(form.is_valid())
        self.assertIn("acquisition_date", form.errors)

        base["acquisition_date"] = (timezone.localdate() + timedelta(days=1)).isoformat()
        form = ProductionMachineForm(data=base, tenant=self.tenant)
        self.assertFalse(form.is_valid())
        self.assertIn("masa depan", " ".join(form.errors["acquisition_date"]))

        base["acquisition_date"] = "1899-12-31"
        form = ProductionMachineForm(data=base, tenant=self.tenant)
        self.assertFalse(form.is_valid())
        self.assertIn("1900", " ".join(form.errors["acquisition_date"]))

    def test_machine_form_creates_inline_electric_rate_and_calculates_new_formula(self):
        self.client.force_login(self.owner)
        response = self.client.post("/settings/machines/", {
            "action": "save_machine", "name": "Mixer Inline",
            "category": ProductionMachine.Category.MIXER,
            "energy_type": MachineEnergyRate.EnergyType.ELECTRICITY,
            "motor_power_hp": "1", "throughput_baglogs_per_hour": "500",
            "steamer_capacity": "", "acquisition_date": "2024-01-15",
            "payment_type": "cash", "acquisition_cost": "12.000.000", "useful_life_years": "8",
            "residual_value": "1.000.000", "rate_per_unit": "1.500",
            "effective_from": timezone.localdate().isoformat(),
        })
        self.assertEqual(response.status_code, 302)
        machine = ProductionMachine.objects.get(tenant=self.tenant, name="Mixer Inline")
        self.assertEqual(machine.acquisition_date.isoformat(), "2024-01-15")
        self.assertEqual(machine.motor_efficiency_percent, Decimal("85"))
        self.assertIsNone(machine.fuel_rate_liters_per_hour)
        self.assertEqual(MachineEnergyRate.objects.filter(tenant=self.tenant).count(), 1)
        rate = MachineEnergyRate.objects.get(tenant=self.tenant)
        self.assertEqual(rate.rate_per_unit, Decimal("1500"))

        response = self.client.post("/settings/machines/", {
            "action": "calculate", "machine": machine.pk, "baglog_quantity": "500",
        })
        self.assertEqual(response.status_code, 200)
        result = response.context["result"]
        self.assertEqual(result["basis"], "electric")
        self.assertEqual(result["runtime_hours"], Decimal("1.000000"))
        self.assertEqual(result["energy_quantity"], Decimal("0.877647"))
        self.assertEqual(result["total_cost"], Decimal("1316.4706"))
        self.assertEqual(result["cost_per_baglog"], Decimal("2.6329"))

    def test_machine_form_creates_inline_fuel_rate_and_rejects_duplicate_date(self):
        self.client.force_login(self.owner)
        response = self.client.post("/settings/machines/", {
            "action": "save_machine", "name": "Genset Solar",
            "category": ProductionMachine.Category.MIXER,
            "energy_type": MachineEnergyRate.EnergyType.DIESEL,
            "motor_power_hp": "", "motor_efficiency_percent": "",
            "throughput_baglogs_per_hour": "500", "fuel_rate_liters_per_hour": "1,2",
            "steamer_capacity": "", "acquisition_date": "2024-01-15",
            "payment_type": "cash", "acquisition_cost": "8.000.000", "useful_life_years": "8",
            "residual_value": "500.000", "rate_per_unit": "6.800",
            "effective_from": timezone.localdate().isoformat(),
        })
        self.assertEqual(response.status_code, 302)
        machine = ProductionMachine.objects.get(tenant=self.tenant, name="Genset Solar")
        self.assertEqual(machine.fuel_rate_liters_per_hour, Decimal("1.2"))
        self.assertIsNone(machine.motor_power_hp)
        self.assertIsNone(machine.motor_efficiency_percent)
        self.assertEqual(machine.energy_unit, "liter")

        response = self.client.post("/settings/machines/", {
            "action": "calculate", "machine": machine.pk, "baglog_quantity": "1000",
        })
        self.assertEqual(response.status_code, 200)
        result = response.context["result"]
        self.assertEqual(result["basis"], "fuel")
        self.assertEqual(result["energy_quantity"], Decimal("2.400000"))
        self.assertEqual(result["total_cost"], Decimal("16320.0000"))
        self.assertEqual(result["cost_per_baglog"], Decimal("16.3200"))

        response = self.client.post("/settings/machines/", {
            "action": "save_rate", "energy_type": MachineEnergyRate.EnergyType.DIESEL,
            "rate_per_unit": "7.000", "effective_from": timezone.localdate().isoformat(),
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "sudah tercatat")
        self.assertEqual(MachineEnergyRate.objects.filter(tenant=self.tenant).count(), 1)

    def test_machine_model_rejects_residual_above_acquisition_cost(self):
        from django.core.exceptions import ValidationError

        machine = ProductionMachine(
            tenant=self.tenant, name="Mesin Invalid", category=ProductionMachine.Category.MIXER,
            energy_type=MachineEnergyRate.EnergyType.ELECTRICITY, motor_power=Decimal("1"),
            standard_consumption=Decimal("1"), basis_baglogs=100,
            acquisition_cost=Decimal("100"), residual_value=Decimal("101"),
        )
        with self.assertRaises(ValidationError):
            machine.clean()

    def test_machine_calculator_view_is_tenant_scoped_and_manager_only_for_changes(self):
        self.tenant.subscriptions.update(plan=Plan.objects.get(code=Plan.Code.PRO))
        rate = MachineEnergyRate.objects.create(
            tenant=self.tenant, energy_type=MachineEnergyRate.EnergyType.DIESEL,
            rate_per_unit=Decimal("6800"), effective_from=timezone.localdate(),
        )
        machine = ProductionMachine.objects.create(
            tenant=self.tenant, name="Mixer tenant A", category=ProductionMachine.Category.MIXER,
            energy_type=MachineEnergyRate.EnergyType.DIESEL, motor_power=Decimal("10"),
            standard_consumption=Decimal("2"), basis_baglogs=500,
        )
        self.client.force_login(self.owner)
        page = self.client.get("/settings/machines/")
        self.assertEqual(page.status_code, 200)
        self.assertContains(page, "Mixer tenant A")
        self.assertContains(page, 'role="tablist" aria-label="Data mesin dan energi"', html=False)
        self.assertContains(page, 'id="machines-panel"', html=False)
        self.assertContains(page, 'id="energy-rates-panel"', html=False)
        self.assertContains(page, 'id="steamer-capacity-field" hidden', html=False)
        self.assertContains(page, "updateMachineFields", html=False)
        response = self.client.post("/settings/machines/", {
            "action": "calculate", "machine": machine.pk, "baglog_quantity": "1000",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["result"]["energy_quantity"], Decimal("4"))
        self.assertEqual(response.context["result"]["total_cost"], Decimal("27200.0000"))

        self.client.force_login(self.other_owner)
        page = self.client.get("/settings/machines/")
        self.assertEqual(page.status_code, 200)
        self.assertNotContains(page, "Mixer tenant A")
        self.assertEqual(page.context["calculator_form"].fields["machine"].queryset.count(), 0)
        operator = self.User.objects.create_user("machine-operator", password="SecurePass123!")
        Membership.objects.create(user=operator, tenant=self.tenant, role=Membership.Role.OPERATOR)
        self.client.force_login(operator)
        self.assertEqual(self.client.post("/settings/machines/", {
            "action": "save_machine", "name": "Mesin Tidak Sah",
        }).status_code, 403)

    def test_machine_capacity_is_required_only_for_steamer_and_hidden_field_is_cleared(self):
        from ..forms.machine import ProductionMachineForm

        MachineEnergyRate.objects.create(
            tenant=self.tenant, energy_type=MachineEnergyRate.EnergyType.ELECTRICITY,
            rate_per_unit=Decimal("20"), effective_from=timezone.localdate(),
        )
        base = {
            "name": "Steamer Form", "category": ProductionMachine.Category.STEAMER,
            "steamer_capacity": "", "acquisition_date": "2020-01-15",
            "payment_type": "cash", "acquisition_cost": "12.000.000", "useful_life_years": "10", "residual_value": "1.000.000",
        }
        form = ProductionMachineForm(data=base, tenant=self.tenant)
        self.assertFalse(form.is_valid())
        self.assertIn("steamer_capacity", form.errors)
        base.update(name="Steamer Form", steamer_capacity="400")
        form = ProductionMachineForm(data=base, tenant=self.tenant)
        self.assertTrue(form.is_valid(), form.errors)
        machine = form.save(commit=False)
        machine.tenant = self.tenant
        machine.save()
        self.assertEqual(machine.steamer_capacity, 400)
        self.assertEqual(machine.energy_type, MachineEnergyRate.EnergyType.ELECTRICITY)
        self.assertEqual(machine.motor_power, Decimal("0"))
        self.assertEqual(machine.standard_consumption, Decimal("0"))
        self.assertEqual(machine.useful_life_years, 10)
        self.assertEqual(machine.acquisition_cost, Decimal("12000000"))
        self.assertEqual(machine.residual_value, Decimal("1000000"))
        base.update(
            name="Mixer Form", category=ProductionMachine.Category.MIXER,
            energy_type=MachineEnergyRate.EnergyType.ELECTRICITY, motor_power_hp="1",
            motor_efficiency_percent="85", throughput_baglogs_per_hour="500",
            steamer_capacity="400",
        )
        form = ProductionMachineForm(data=base, tenant=self.tenant)
        self.assertTrue(form.is_valid(), form.errors)
        machine = form.save(commit=False)
        machine.tenant = self.tenant
        machine.save()
        self.assertIsNone(machine.steamer_capacity)
        self.assertEqual(machine.motor_power_hp, Decimal("1"))
        self.assertEqual(machine.motor_efficiency_percent, Decimal("85"))
        self.assertEqual(machine.throughput_baglogs_per_hour, Decimal("500"))

        self.client.force_login(self.owner)
        response = self.client.post("/settings/machines/", {
            "action": "save_machine", "name": "Steamer UI", "category": ProductionMachine.Category.STEAMER,
            "steamer_capacity": "400", "acquisition_date": "2020-01-15",
            "payment_type": "cash", "acquisition_cost": "12.000.000", "useful_life_years": "10", "residual_value": "1.000.000",
        })
        self.assertEqual(response.status_code, 302)
        page = self.client.get("/settings/machines/")
        self.assertContains(page, "Kapasitas Steamer")
        self.assertContains(page, "Data penyusutan mesin")
        self.assertContains(page, "15 Jan 2020")
        self.assertContains(page, 'id="machine-energy-fields"')
