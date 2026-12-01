from rest_framework.routers import DefaultRouter
from django.urls import include, path
from .api import MaterialViewSet, TenantInfoView

router = DefaultRouter()
router.register("materials", MaterialViewSet, basename="api-material")

urlpatterns = [
    path("tenant/", TenantInfoView.as_view(), name="api-tenant-info"),
    path("", include(router.urls)),
]
