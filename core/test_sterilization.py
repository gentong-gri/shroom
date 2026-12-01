from decimal import Decimal
import unittest

from core.sterilization import allocate_reject_proportionally, sterilization_cost


class SterilizationCoreTests(unittest.TestCase):
    def test_reject_is_allocated_by_largest_remainder_then_fifo_tie_break(self):
        self.assertEqual(allocate_reject_proportionally([200, 200], 20), [10, 10])
        self.assertEqual(allocate_reject_proportionally([1, 1, 1], 2), [1, 1, 0])
        self.assertEqual(allocate_reject_proportionally([200, 600], 3), [1, 2])

    def test_sterilization_cost_spreads_reject_cost_over_surviving_baglogs(self):
        result = sterilization_cost(
            contribution_quantities=[600],
            contribution_unit_costs=[Decimal("500")],
            direct_cost=Decimal("300"),
            reject_count=10,
        )
        self.assertEqual(result, {
            "loaded_count": 600,
            "reject_count": 10,
            "good_count": 590,
            "input_cost": Decimal("300000.0000"),
            "direct_cost": Decimal("300.0000"),
            "material_cost": Decimal("0.0000"),
            "total_cost": Decimal("300300.0000"),
            "reject_memo": Decimal("5005.0000"),
            "cost_per_baglog": Decimal("508.9831"),
        })

    def test_sterilization_cost_includes_material_cost_without_double_counting(self):
        result = sterilization_cost(
            contribution_quantities=[100], contribution_unit_costs=[Decimal("500")],
            material_cost=Decimal("120"), reject_count=10,
        )
        self.assertEqual(result["input_cost"], Decimal("50000.0000"))
        self.assertEqual(result["material_cost"], Decimal("120.0000"))
        self.assertEqual(result["direct_cost"], Decimal("0.0000"))
        self.assertEqual(result["total_cost"], Decimal("50120.0000"))
        self.assertEqual(result["cost_per_baglog"], Decimal("556.8889"))
        self.assertEqual(result["reject_memo"], Decimal("5012.0000"))
