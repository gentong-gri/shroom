from decimal import Decimal
import unittest

from core.machine_costing import (
    estimate_electric_machine_cost,
    estimate_fuel_machine_cost,
    estimate_machine_cost,
)


class MachineCostingTests(unittest.TestCase):
    def test_electric_cost_uses_hp_efficiency_and_throughput(self):
        result = estimate_electric_machine_cost(
            motor_power_hp=Decimal("1"),
            efficiency_percent=Decimal("85"),
            throughput_baglogs_per_hour=Decimal("500"),
            baglog_quantity=Decimal("500"),
            rate_per_unit=Decimal("1500"),
        )
        self.assertEqual(result["power_kw"], Decimal("0.877647"))
        self.assertEqual(result["runtime_hours"], Decimal("1.000000"))
        self.assertEqual(result["energy_quantity"], Decimal("0.877647"))
        self.assertEqual(result["total_cost"], Decimal("1316.4706"))
        self.assertEqual(result["cost_per_baglog"], Decimal("2.6329"))

    def test_electric_cost_at_full_efficiency_matches_hp_conversion(self):
        result = estimate_electric_machine_cost(
            motor_power_hp=Decimal("1"),
            efficiency_percent=Decimal("100"),
            throughput_baglogs_per_hour=Decimal("500"),
            baglog_quantity=Decimal("500"),
            rate_per_unit=Decimal("1500"),
        )
        self.assertEqual(result["energy_quantity"], Decimal("0.746000"))
        self.assertEqual(result["total_cost"], Decimal("1119.0000"))
        self.assertEqual(result["cost_per_baglog"], Decimal("2.2380"))

    def test_fuel_cost_uses_liters_per_hour_and_throughput(self):
        result = estimate_fuel_machine_cost(
            fuel_rate_liters_per_hour=Decimal("1.2"),
            throughput_baglogs_per_hour=Decimal("500"),
            baglog_quantity=Decimal("1000"),
            rate_per_liter=Decimal("6800"),
        )
        self.assertEqual(result["runtime_hours"], Decimal("2.000000"))
        self.assertEqual(result["energy_quantity"], Decimal("2.400000"))
        self.assertEqual(result["total_cost"], Decimal("16320.0000"))
        self.assertEqual(result["cost_per_baglog"], Decimal("16.3200"))

    def test_load_factor_scales_energy_and_rejects_invalid_values(self):
        result = estimate_electric_machine_cost(
            motor_power_hp=Decimal("1"),
            efficiency_percent=Decimal("100"),
            throughput_baglogs_per_hour=Decimal("500"),
            baglog_quantity=Decimal("500"),
            rate_per_unit=Decimal("1500"),
            load_factor=Decimal("0.5"),
        )
        self.assertEqual(result["energy_quantity"], Decimal("0.373000"))
        self.assertEqual(result["total_cost"], Decimal("559.5000"))
        with self.assertRaises(ValueError):
            estimate_electric_machine_cost(
                motor_power_hp=Decimal("1"),
                efficiency_percent=Decimal("85"),
                throughput_baglogs_per_hour=Decimal("0"),
                baglog_quantity=Decimal("500"),
                rate_per_unit=Decimal("1500"),
            )

    def test_legacy_formula_remains_available_for_old_machines(self):
        result = estimate_machine_cost(
            standard_consumption=Decimal("2"),
            basis_baglogs=Decimal("500"),
            baglog_quantity=Decimal("1000"),
            rate_per_unit=Decimal("6800"),
        )
        self.assertEqual(result["estimated_consumption"], Decimal("4"))
        self.assertEqual(result["total_cost"], Decimal("27200.0000"))
        self.assertEqual(result["cost_per_baglog"], Decimal("27.2000"))