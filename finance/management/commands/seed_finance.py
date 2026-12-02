from django.core.management.base import BaseCommand, CommandError

from finance.services import initialize_tenant
from tenancy.models import Tenant


class Command(BaseCommand):
    help = "Siapkan COA, mapping, tahun fiskal, dan periode finance untuk satu tenant."

    def add_arguments(self, parser):
        parser.add_argument("--tenant", required=True, help="Slug tenant.")
        parser.add_argument("--year", type=int, default=None, help="Tahun fiskal; default tahun berjalan.")

    def handle(self, *args, **options):
        tenant = Tenant.objects.filter(slug=options["tenant"]).first()
        if tenant is None:
            raise CommandError(f"Tenant {options['tenant']} tidak ditemukan.")
        setting = initialize_tenant(tenant, year=options["year"])
        self.stdout.write(self.style.SUCCESS(f"Finance {tenant.slug} siap (mulai {setting.finance_start_date})."))
