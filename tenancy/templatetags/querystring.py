from django import template
from django.utils.http import urlencode

register = template.Library()


@register.simple_tag(takes_context=True)
def querystring(context, key, value):
    """Return a query string preserving current filters while replacing page state."""
    query = context["request"].GET.copy()
    for page_key in ("page", "movement_page", "material_page", "tenant_page"):
        if page_key != key:
            query.pop(page_key, None)
    query.setlist(key, [str(value)])
    encoded = query.urlencode()
    return f"?{encoded}" if encoded else ""
