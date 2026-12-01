from decimal import Decimal
import unittest

from core.inoculation import inoculation_costs, weighted_source_unit_cost


class InoculationCostTests(unittest.TestCase):
    def test_weights_source_lot_costs_by_input_baglogs(self):
        result = weighted_source_unit_cost([
            {"quantity": 400, "unit_cost": Decimal("800")},
            {"quantity": 600, "unit_cost": Decimal("850")},
        ])
        self.assertEqual(result["quantity"], 1000)
        self.assertEqual(result["total_cost"], Decimal("830000.0000"))
        self.assertEqual(result["unit_cost"], Decimal("830.00000000"))

    def test_rejects_empty_or_invalid_source_lots(self):
        with self.assertRaisesRegex(ValueError, "minimal satu"):
            weighted_source_unit_cost([])
        with self.assertRaisesRegex(ValueError, "tidak valid"):
            weighted_source_unit_cost([{"quantity": 0, "unit_cost": Decimal("1")}])
    def test_allocates_shared_cost_by_good_baglogs_and_calculates_variety_costs(self):
        costs = inoculation_costs(
            source_unit_cost=Decimal("850"),
            allocations=[
                {"input_count": 600, "reject_count": 6, "seed_cost": Decimal("96000")},
                {"input_count": 400, "reject_count": 0, "seed_cost": Decimal("64000")},
            ],
            shared_material_cost=Decimal("40000"),
        )
        self.assertEqual(costs[0]["shared_material_cost"], Decimal("23903.4205"))
        self.assertEqual(costs[1]["shared_material_cost"], Decimal("16096.5795"))
        self.assertEqual(costs[0]["total_cost"], Decimal("629903.4205"))
        self.assertEqual(costs[0]["cost_per_baglog"], Decimal("1060.4435"))
        self.assertEqual(costs[1]["total_cost"], Decimal("420096.5795"))
        self.assertEqual(costs[1]["cost_per_baglog"], Decimal("1050.2414"))
        self.assertEqual(sum(item["shared_material_cost"] for item in costs), Decimal("40000.0000"))

    def test_weighted_source_total_is_distributed_exactly_without_repeated_average_rounding(self):
        costs = inoculation_costs(
            source_unit_cost=Decimal("3.33333333"),
            source_total_cost=Decimal("10.0000"),
            allocations=[
                {"input_count": 1, "reject_count": 0, "seed_cost": Decimal("0")},
                {"input_count": 2, "reject_count": 0, "seed_cost": Decimal("0")},
            ],
        )
        self.assertEqual([item["source_cost"] for item in costs], [Decimal("3.3333"), Decimal("6.6667")])
        self.assertEqual(sum(item["source_cost"] for item in costs), Decimal("10.0000"))

    def test_shared_cost_rounding_remainder_is_assigned_exactly(self):
        costs = inoculation_costs(
            source_unit_cost=Decimal("1"),
            allocations=[
                {"input_count": 1, "reject_count": 0, "seed_cost": Decimal("0")},
                {"input_count": 1, "reject_count": 0, "seed_cost": Decimal("0")},
                {"input_count": 1, "reject_count": 0, "seed_cost": Decimal("0")},
            ],
            shared_material_cost=Decimal("0.0002"),
        )
        self.assertEqual([item["shared_material_cost"] for item in costs], [
            Decimal("0.0001"), Decimal("0.0001"), Decimal("0.0000"),
        ])
        self.assertEqual(sum(item["shared_material_cost"] for item in costs), Decimal("0.0002"))

    def test_allocates_machine_overhead_by_input_and_keeps_remainder_exact(self):
        costs = inoculation_costs(
            source_unit_cost=Decimal("1"),
            allocations=[
                {"input_count": 1, "reject_count": 0, "seed_cost": Decimal("0")},
                {"input_count": 1, "reject_count": 0, "seed_cost": Decimal("0")},
                {"input_count": 1, "reject_count": 0, "seed_cost": Decimal("0")},
            ],
            machine_overhead=Decimal("0.0002"),
        )
        self.assertEqual([item["machine_overhead"] for item in costs], [
            Decimal("0.0001"), Decimal("0.0001"), Decimal("0.0000"),
        ])
        self.assertEqual(sum(item["machine_overhead"] for item in costs), Decimal("0.0002"))

    def test_machine_overhead_is_included_in_allocation_total_and_hpp(self):
        costs = inoculation_costs(
            source_unit_cost=Decimal("1000"),
            allocations=[
                {"input_count": 600, "reject_count": 6, "seed_cost": Decimal("96000")},
                {"input_count": 400, "reject_count": 0, "seed_cost": Decimal("64000")},
            ],
            shared_material_cost=Decimal("40000"),
            machine_overhead=Decimal("100000"),
        )
        self.assertEqual([item["machine_overhead"] for item in costs], [Decimal("60000.0000"), Decimal("40000.0000")])
        self.assertEqual(costs[0]["total_cost"], Decimal("779903.4205"))
        self.assertEqual(costs[0]["cost_per_baglog"], Decimal("1312.9687"))
        self.assertEqual(costs[1]["total_cost"], Decimal("520096.5795"))
        self.assertEqual(costs[1]["cost_per_baglog"], Decimal("1300.2414"))

    def test_rejects_allocations_without_good_units(self):
        with self.assertRaisesRegex(ValueError, "baglog baik"):
            inoculation_costs(
                source_unit_cost=Decimal("100"),
                allocations=[{"input_count": 10, "reject_count": 10, "seed_cost": Decimal("0")}],
            )
