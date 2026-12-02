"""Kosongkan data operasional Mixing, Logging, Sterilisasi, dan Inokulasi."""

from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.db.models import Q

from core.material_costing import post_stock_change

from tenancy.models import (
    BaglogInvoice,
    BaglogInvoiceLine,
    BaglogLateCost,
    BaglogLogging,
    BaglogPayment,
    BaglogRackStockMovement,
    BaglogReservation,
    BaglogReservationMovement,
    InoculationAllocation,
    InoculationRun,
    InoculationRunMaterial,
    Material,
    MaterialBalance,
    MaterialMovement,
    MixingBatch,
    SterilizationInput,
    SterilizationRun,
    Tenant,
)


# Catatan mutasi stok yang dibuat oleh layanan produksi. Tidak ada foreign key
# dari MaterialMovement ke batch/run, jadi catatan dikenali dari awalan note yang
# memang dipakai di mixing_batches.py, logging_batches.py, sterilization_runs.py,
# dan inoculation_runs.py.
CATATAN_PEMAKAIAN_PRODUKSI = (
    "Pemakaian Mixing ",
    "Pemakaian Logging ",
    "Pemakaian Sterilisasi ",
    "Bibit Inokulasi ",
    "Bahan pendukung Inokulasi ",
)


def _filter_tenant(queryset, tenants, field="tenant"):
    if tenants is None:
        return queryset
    return queryset.filter(**{f"{field}__in": tenants})


def _catatan_pemakaian(tenants):
    query = Q()
    for prefix in CATATAN_PEMAKAIAN_PRODUKSI:
        query |= Q(note__startswith=prefix)
    queryset = MaterialMovement.objects.filter(kind=MaterialMovement.Kind.CONSUMPTION).filter(query)
    return _filter_tenant(queryset, tenants)


def _hitung_data(tenants):
    """Hitung baris yang akan dihapus tanpa mengubah apa pun."""
    allocations = InoculationAllocation.objects.all()
    rack_movements = BaglogRackStockMovement.objects.all()
    if tenants is not None:
        allocations = allocations.filter(run__tenant__in=tenants)
        rack_movements = rack_movements.filter(allocation__run__tenant__in=tenants)
    return {
        "Batch Mixing": _filter_tenant(MixingBatch.objects.all(), tenants).count(),
        "Logging": _filter_tenant(BaglogLogging.objects.all(), tenants).count(),
        "Run Sterilisasi": _filter_tenant(SterilizationRun.objects.all(), tenants).count(),
        "Run Inokulasi": _filter_tenant(InoculationRun.objects.all(), tenants).count(),
        "Alokasi Inokulasi": allocations.count(),
        "Mutasi stok baglog": rack_movements.count(),
        "Pemakaian bahan produksi": _catatan_pemakaian(tenants).count(),
        "Jurnal transfer baglog": _jurnal_transfer(tenants).count(),
        "Reservasi pesanan baglog": BaglogReservation.objects.filter(
            allocation__in=allocations,
        ).count(),
        "Tagihan penjualan baglog": _filter_tenant(
            BaglogInvoice.objects.filter(lines__isnull=False).distinct(), tenants,
        ).count(),
    }


def _jurnal_transfer(tenants):
    """Jurnal baglog siap jual milik transfer yang ikut dihapus."""
    from finance.models import JournalEntry

    entries = JournalEntry.objects.filter(source_type="baglog_transfer")
    return _filter_tenant(entries, tenants)


def _hapus_jurnal_produksi(tenants, movements, invoice_ids=(), payment_ids=()):
    """Hapus jurnal produksi draft milik data yang akan dihapus."""
    from finance.models import JournalEntry

    entries = JournalEntry.objects.filter(
        source_type="material_consumption",
        source_id__in=[str(pk) for pk in movements.values_list("pk", flat=True)],
    )
    if tenants is not None:
        entries = entries.filter(tenant__in=tenants)
    entry_ids = list(entries.values_list("pk", flat=True))
    entry_ids += list(_jurnal_transfer(tenants).values_list("pk", flat=True))
    for source_type, ids in (("baglog_invoice", invoice_ids), ("baglog_payment", payment_ids)):
        if not ids:
            continue
        sale_entries = JournalEntry.objects.filter(
            source_type=source_type, source_id__in=[str(pk) for pk in ids],
        )
        entry_ids += list(_filter_tenant(sale_entries, tenants).values_list("pk", flat=True))
    entries = JournalEntry.objects.filter(pk__in=entry_ids)
    blocked = sorted(
        entries.exclude(status=JournalEntry.Status.DRAFT).values_list("number", flat=True)
    )
    if blocked:
        raise CommandError(
            "Jurnal produksi berikut sudah diposting atau dibalik di keuangan: "
            f"{', '.join(blocked)}. Selesaikan koreksinya dulu, lalu jalankan ulang perintah ini."
        )
    entries.filter(status=JournalEntry.Status.DRAFT).delete()


def _pulihkan_saldo_bahan(tenants, material_ids):
    """Bangun ulang saldo bahan yang terkena pemakaian produksi.

    Pemakaian produksi dihapus dari ledger, lalu saldo dihitung ulang dengan
    urutan waktu yang sama seperti saat mutasi diposting. Pembelian, saldo awal,
    dan penyesuaian manual tetap dipertahankan.
    """
    material_ids = list(material_ids)
    if not material_ids:
        return

    materials = Material.objects.select_for_update(of=("self",)).filter(pk__in=material_ids)
    if tenants is not None:
        materials = materials.filter(tenant__in=tenants)
    materials = list(materials.order_by("id"))

    balances = {}
    for material in materials:
        balance, _ = MaterialBalance.objects.select_for_update(of=("self",)).get_or_create(material=material)
        balance.on_hand = Decimal("0")
        balance.inventory_value = Decimal("0")
        balance.average_unit_cost = Decimal("0")
        balance.save(update_fields=["on_hand", "inventory_value", "average_unit_cost", "updated_at"])
        balances[material.pk] = balance

    movements = MaterialMovement.objects.select_for_update(of=("self",)).filter(material_id__in=material_ids)
    if tenants is not None:
        movements = movements.filter(tenant__in=tenants)
    movements = movements.order_by("recorded_at", "id")

    harga_terakhir = {}
    for movement in movements:
        balance = balances.get(movement.material_id)
        if balance is None:
            continue
        masuk = movement.kind in {
            MaterialMovement.Kind.OPENING,
            MaterialMovement.Kind.PURCHASE,
            MaterialMovement.Kind.ADJUSTMENT_IN,
        }
        try:
            on_hand, inventory_value, average_unit_cost, cost_snapshot = post_stock_change(
                balance.on_hand,
                balance.inventory_value,
                movement.quantity_delta,
                movement.unit_cost if masuk else Decimal("0"),
            )
        except ValueError as error:
            raise CommandError(
                f"Saldo bahan {movement.material.name} tidak konsisten saat memutar ulang mutasi "
                f"#{movement.pk}: {error}"
            ) from error
        balance.on_hand = on_hand
        balance.inventory_value = inventory_value
        balance.average_unit_cost = average_unit_cost
        balance.save(update_fields=["on_hand", "inventory_value", "average_unit_cost", "updated_at"])
        if movement.kind in {MaterialMovement.Kind.OPENING, MaterialMovement.Kind.PURCHASE}:
            harga_terakhir[movement.material_id] = cost_snapshot

    for material_id, unit_price in harga_terakhir.items():
        Material.objects.filter(pk=material_id).update(unit_price=unit_price)


class Command(BaseCommand):
    help = (
        "Kosongkan data Mixing, Logging, Sterilisasi, dan Inokulasi beserta "
        "pemakaian bahan produksinya, lalu pulihkan saldo bahan dari mutasi yang tersisa."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--tenant",
            help="Batasi ke satu tenant berdasarkan slug. Tanpa opsi ini semua tenant diproses.",
        )
        parser.add_argument(
            "--yes",
            action="store_true",
            help="Benar-benar hapus data. Tanpa opsi ini command hanya menampilkan ringkasan (dry-run).",
        )

    def handle(self, *args, **options):
        tenants = None
        if options["tenant"]:
            tenant = Tenant.objects.filter(slug=options["tenant"]).first()
            if tenant is None:
                raise CommandError(f"Tenant dengan slug '{options['tenant']}' tidak ditemukan.")
            tenants = [tenant.pk]

        ringkasan = _hitung_data(tenants)
        cakupan = f"tenant {options['tenant']}" if options["tenant"] else "semua tenant"
        self.stdout.write(f"Ringkasan data produksi ({cakupan}):")
        for label, jumlah in ringkasan.items():
            self.stdout.write(f"  {label}: {jumlah}")

        if not options["yes"]:
            self.stdout.write(self.style.WARNING(
                "Mode pratinjau. Jalankan ulang dengan --yes untuk menghapus data."
            ))
            return

        with transaction.atomic():
            tenant_rows = Tenant.objects.select_for_update(of=("self",))
            if tenants is not None:
                tenant_rows = tenant_rows.filter(pk__in=tenants)
            list(tenant_rows.values_list("pk", flat=True))

            # 0. Data penjualan yang memakai lot/rak ini (tagihan, late cost,
            # pembayaran, dan reservasi). Jurnalnya diperiksa di langkah 5.
            invoices = BaglogInvoice.objects.all()
            if tenants is not None:
                invoices = invoices.filter(tenant__in=tenants)
            invoice_ids = list(invoices.values_list("pk", flat=True))
            payments = BaglogPayment.objects.filter(invoice_id__in=invoice_ids)
            payment_ids = list(payments.values_list("pk", flat=True))
            reservations = BaglogReservation.objects.all()
            if tenants is not None:
                reservations = reservations.filter(order_line__order__tenant__in=tenants)
            reservation_ids = list(reservations.values_list("pk", flat=True))
            BaglogReservationMovement.objects.filter(
                reservation_id__in=reservation_ids,
            ).delete()
            BaglogLateCost.objects.filter(
                invoice_line__invoice_id__in=invoice_ids,
            ).delete()
            BaglogInvoiceLine.objects.filter(invoice_id__in=invoice_ids).delete()
            payments.delete()
            invoices.delete()
            reservations.delete()

            # 1. Mutasi stok baglog dan alokasi Inokulasi.
            rack_movements = BaglogRackStockMovement.objects.all()
            if tenants is not None:
                rack_movements = rack_movements.filter(allocation__run__tenant__in=tenants)
            rack_movements.delete()

            allocations = InoculationAllocation.objects.all()
            if tenants is not None:
                allocations = allocations.filter(run__tenant__in=tenants)
            allocations.delete()

            # 2. Inokulasi (bahan dan run).
            inoculation_materials = InoculationRunMaterial.objects.all()
            if tenants is not None:
                inoculation_materials = inoculation_materials.filter(run__tenant__in=tenants)
            inoculation_materials.delete()

            inoculation_runs = InoculationRun.objects.all()
            if tenants is not None:
                inoculation_runs = inoculation_runs.filter(tenant__in=tenants)
            inoculation_runs.delete()

            # 3. Sterilisasi (alokasi input, bahan, lalu run).
            sterilization_inputs = SterilizationInput.objects.all()
            if tenants is not None:
                sterilization_inputs = sterilization_inputs.filter(run__tenant__in=tenants)
            sterilization_inputs.delete()

            sterilization_runs = SterilizationRun.objects.all()
            if tenants is not None:
                sterilization_runs = sterilization_runs.filter(tenant__in=tenants)
            sterilization_runs.delete()

            # 4. Logging, lalu Mixing. Keduanya memakai PROTECT satu sama lain,
            # jadi Logging harus dihapus lebih dulu.
            loggings = BaglogLogging.objects.all()
            if tenants is not None:
                loggings = loggings.filter(tenant__in=tenants)
            loggings.delete()

            mixing_batches = MixingBatch.objects.all()
            if tenants is not None:
                mixing_batches = mixing_batches.filter(tenant__in=tenants)
            mixing_batches.delete()

            # 5. Hapus pemakaian bahan yang berasal dari keempat modul, lalu
            # bangun ulang saldo dari mutasi yang masih ada.
            material_ids = list(
                _catatan_pemakaian(tenants).values_list("material_id", flat=True).distinct()
            )
            _hapus_jurnal_produksi(
                tenants, _catatan_pemakaian(tenants), invoice_ids, payment_ids,
            )
            _catatan_pemakaian(tenants).delete()
            _pulihkan_saldo_bahan(tenants, material_ids)

        self.stdout.write(self.style.SUCCESS(
            "Data Mixing, Logging, Sterilisasi, dan Inokulasi berhasil dikosongkan; "
            "saldo bahan dipulihkan dari mutasi yang tersisa."
        ))
