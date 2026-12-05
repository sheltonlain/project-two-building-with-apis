from django.contrib import admin
from django.urls import include, path

from catalog.views import HomeView

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("accounts.urls")),
    path("", include("catalog.urls")),
    path("", include("collection.urls")),
    path("api/", include("api.urls")),
    path("admin/", admin.site.urls),
]
