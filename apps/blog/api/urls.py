from rest_framework.routers import DefaultRouter

from apps.blog.api.views import BlogMetadataViewSet, PostViewSet

router = DefaultRouter(trailing_slash=False)

router.register("", BlogMetadataViewSet, basename="blog-metadata")
router.register("posts", PostViewSet, basename="posts")

urlpatterns = router.urls