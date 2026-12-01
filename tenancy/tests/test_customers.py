"""Pelanggan tenant dan perannya."""

from .base import _TenantApplicationTestCase
from .base import *  # noqa: F401,F403


class CustomerTests(_TenantApplicationTestCase):

    def test_customer_roles_are_tenant_scoped(self):
        customer = Customer.objects.create(name="Supplier")
        link = TenantCustomer.objects.create(tenant=self.tenant, customer=customer, is_supplier=True)
        self.assertEqual(link.tenant, self.tenant)
        self.assertFalse(TenantCustomer.objects.filter(tenant=self.other_tenant, customer=customer).exists())

    def test_customer_form_role_dropdown_supports_buyer_supplier_and_both(self):
        from ..forms import CustomerForm

        self.tenant.subscriptions.update(plan=Plan.objects.get(code=Plan.Code.PRO))
        self.client.force_login(self.owner)
        page = self.client.get("/customers/")
        self.assertContains(page, '<select name="role"', html=False)
        self.assertContains(page, "Pembeli dan Pemasok")
        for role, expected in (("buyer", (True, False)), ("supplier", (False, True)), ("both", (True, True))):
            with self.subTest(role=role):
                form = CustomerForm(data={"name": "Customer Uji", "role": role, "email": "", "phone": ""}, tenant=self.tenant)
                self.assertTrue(form.is_valid(), form.errors)
                self.assertEqual((form.cleaned_data["is_buyer"], form.cleaned_data["is_supplier"]), expected)
