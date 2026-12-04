from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = f"{settings.SHOP['name']} admin"
admin.site.site_title = f"{settings.SHOP['name']} admin"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", include("menu.urls")),
    path("", include("orders.urls")),
]

# Serve uploaded menu photos while developing
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
