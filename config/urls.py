from django.contrib import admin
from django.urls import include, path
from django.contrib.auth import views as auth_views
from tenancy.forms import TenantLoginForm
from tenancy.auth_views import ExpiringObtainAuthToken

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("accounts/login/", auth_views.LoginView.as_view(template_name="tenancy/auth/login.html", authentication_form=TenantLoginForm), name="login"),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("api/auth/token/", ExpiringObtainAuthToken.as_view(), name="api-token"),
    path("api/", include("tenancy.api_urls")),
    path("finance/", include("finance.urls")),
    path("", include("tenancy.urls")),
]
