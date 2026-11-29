from django.contrib import admin
from django.urls import include, path

from apps.auths.api.token_views import CustomTokenRefreshView

urlpatterns = [
    path('admin/', admin.site.urls),
    path("api/auths/v1/", include("apps.auths.api.urls")),
    path('api/auths/v1/token/refresh', CustomTokenRefreshView.as_view()),
    path("api/blog/v1/", include("apps.blog.api.urls"))
]
