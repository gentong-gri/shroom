"""Perhitungan biaya stok bahan tanpa ketergantungan pada Django."""
from decimal import Decimal, ROUND_HALF_UP, localcontext


ZERO = Decimal("0")


def post_stock_change(on_hand, inventory_value, quantity_delta, inbound_unit_cost=ZERO):
    """Hitung saldo baru dan snapshot biaya per unit untuk satu mutasi.

    Mutasi masuk menambahkan biaya aktual dan menghitung rata-rata tertimbang.
    Mutasi keluar memakai rata-rata berjalan sebelum transaksi sebagai snapshot.
    """
    on_hand = Decimal(on_hand)
    inventory_value = Decimal(inventory_value)
    quantity_delta = Decimal(quantity_delta)
    inbound_unit_cost = Decimal(inbound_unit_cost)

    if on_hand < ZERO or inventory_value < ZERO:
        raise ValueError("Saldo dan nilai persediaan tidak boleh negatif.")
    if quantity_delta == ZERO:
        raise ValueError("Jumlah mutasi harus lebih besar dari nol atau kurang dari nol.")
    if inbound_unit_cost < ZERO:
        raise ValueError("Biaya satuan tidak boleh negatif.")

    with localcontext() as context:
        context.prec = 48
        if quantity_delta > ZERO:
            cost_snapshot = inbound_unit_cost
            next_qty = on_hand + quantity_delta
            next_value = inventory_value + quantity_delta * cost_snapshot
        else:
            if on_hand == ZERO or -quantity_delta > on_hand:
                raise ValueError("Stok tidak cukup untuk transaksi keluar.")
            average_cost = (inventory_value / on_hand).quantize(Decimal("0.00000001"), rounding=ROUND_HALF_UP)
            cost_snapshot = average_cost
            next_qty = on_hand + quantity_delta
            next_value = inventory_value + quantity_delta * cost_snapshot
            if next_qty == ZERO:
                next_value = ZERO

        next_value = next_value.quantize(Decimal("0.00000001"), rounding=ROUND_HALF_UP)
        average_cost = next_value / next_qty if next_qty else ZERO
    return next_qty, next_value, average_cost, cost_snapshot
