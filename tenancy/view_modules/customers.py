"""View data Customer tenant."""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from ..forms import CustomerForm
from ..models import Customer, Membership, TenantCustomer
from ..services import feature_enabled
from .common import paginate
from .access import tenant_required

@login_required
@tenant_required
def customer_list(request):
    tenant = request.tenant
    if not feature_enabled(tenant, "customer"):
        return HttpResponseForbidden("Modul Customer belum termasuk dalam paket tenant.")

    links = TenantCustomer.objects.filter(tenant=tenant).select_related("customer", "created_by")
    query = request.GET.get("q", "").strip()
    role_filter = request.GET.get("role", "")
    if query:
        links = links.filter(
            Q(customer__name__icontains=query)
            | Q(customer__email__icontains=query)
            | Q(customer__phone__icontains=query)
        )
    if role_filter == "buyer":
        links = links.filter(is_buyer=True)
    elif role_filter == "supplier":
        links = links.filter(is_supplier=True)

    editing_link = None
    form = CustomerForm(tenant=tenant)
    edit_id = request.GET.get("edit", "")
    if edit_id.isdecimal():
        editing_link = links.filter(pk=edit_id).first()
        if editing_link:
            form = CustomerForm(instance=editing_link.customer, tenant=tenant, link=editing_link)

    if request.method == "POST":
        membership = Membership.objects.filter(user=request.user, tenant=tenant, is_active=True).first()
        can_manage = request.user.is_superuser or bool(membership and membership.role in {
            Membership.Role.OWNER, Membership.Role.ADMIN, Membership.Role.MANAGER,
        })
        if not can_manage:
            return HttpResponseForbidden("Peran Anda tidak dapat mengelola data Customer.")

        link_id = request.POST.get("link_id", "")
        editing_link = get_object_or_404(TenantCustomer, pk=link_id, tenant=tenant) if link_id.isdecimal() else None
        form = CustomerForm(
            request.POST,
            instance=editing_link.customer if editing_link else None,
            tenant=tenant,
            link=editing_link,
        )
        if form.is_valid():
            with transaction.atomic():
                if editing_link:
                    customer = form.save()
                    link = editing_link
                else:
                    email = form.cleaned_data["email"].strip()
                    customer = Customer.objects.filter(email__iexact=email).first() if email else None
                    if customer is None:
                        customer = form.save()
                    link, _ = TenantCustomer.objects.get_or_create(
                        tenant=tenant, customer=customer,
                        defaults={
                            "is_buyer": form.cleaned_data["is_buyer"],
                            "is_supplier": form.cleaned_data["is_supplier"],
                            "created_by": request.user,
                        },
                    )
                link.is_buyer = form.cleaned_data["is_buyer"]
                link.is_supplier = form.cleaned_data["is_supplier"]
                link.is_active = True
                link.save()
            messages.success(request, "Customer berhasil disimpan untuk tenant ini.")
            return redirect("customer-list")

    active_links = TenantCustomer.objects.filter(tenant=tenant, is_active=True)
    customer_page = paginate(links, request)
    return render(request, "tenancy/customers/list.html", {
        "page_title": "Customer", "breadcrumbs": ["Customer"],
        "customer_links": customer_page.object_list, "page_obj": customer_page,
        "search_query": query, "role_filter": role_filter,
        "metrics": {
            "total": active_links.count(),
            "buyers": active_links.filter(is_buyer=True).count(),
            "suppliers": active_links.filter(is_supplier=True).count(),
        },
        "form": form, "editing_link": editing_link,
        "modal_open": bool(editing_link and request.method == "GET") or (request.method == "POST" and form.errors),
        "can_manage_customers": request.user.is_superuser or bool(
            Membership.objects.filter(user=request.user, tenant=tenant, is_active=True,
                role__in=[Membership.Role.OWNER, Membership.Role.ADMIN, Membership.Role.MANAGER]).exists()
        ),
    })
