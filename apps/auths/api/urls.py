from rest_framework.routers import DefaultRouter

from apps.auths.api.views import UserViewSet

router = DefaultRouter(trailing_slash=False)
router.register("users", UserViewSet, basename="users")

urlpatterns = router.urls