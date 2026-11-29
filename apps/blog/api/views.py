from django.core.cache import cache
from django.db.models.aggregates import Count
from django.http import Http404
from django.utils.text import slugify

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.blog.api.serializers import (
    CategorySerializer, CommentCreateSerializer, CommentSerializer, PostSerializer, PostWriteSerializer, TagSerializer
)
from apps.blog.models import Category, Comment, Tag, Post
from apps.blog.api.pagination import PostPagination
from apps.blog.api.permissions import IsPostAuthorOrStaff
from apps.blog.tasks import send_new_comment_email


def generate_unique_slug(title):
    base_slug = slugify(title)
    slug = base_slug
    counter = 2

    while Post.objects.filter(slug=slug).exists():
        slug = f"{base_slug}-{counter}"
        counter += 1

    return slug


class BlogMetadataViewSet(viewsets.ViewSet):
    permission_classes = [AllowAny]

    @action(detail=False, methods=["get"], url_path="categories")
    def list_categories(self, request):
        data = cache.get("blog_categories")

        if data is None:
            data = Category.objects.all().order_by("name").values("id", "name", "slug")
            cache.set("blog_categories", data, 600)

        return Response(data)
    
    @action(detail=False, methods=["get"], url_path="tags")
    def list_tags(self, request):
        data = cache.get("blog_tags")
        
        if data is None:
            data = Tag.objects.all().order_by("name").values("id", "name", "slug")
            cache.set("blog_tags", data, 600)
        
        return Response(data)


class PostViewSet(viewsets.ViewSet):
    pagination_class = PostPagination
    permission_classes = [IsPostAuthorOrStaff]

    def get_queryset(self):
        return (
            Post.objects.select_related("author", "category")
            .prefetch_related("tags")
            .annotate(comments_count=Count("comments"))
        )

    def get_object(self, pk):
        try:
            post = self.get_queryset().get(pk=pk)
        except (Post.DoesNotExist, ValueError, TypeError):
            raise Http404

        self.check_object_permissions(self.request, post)
        return post

    def get_permissions(self):
        if self.action in ("list", "retrieve", "comments"):
            if self.action == "comments" and self.request.method == "POST":
                return [IsAuthenticated()]
            return [AllowAny()]

        return [IsAuthenticated(), IsPostAuthorOrStaff()]

    def list(self, request):
        queryset = self.get_queryset().filter(status="published")

        category_slug = request.query_params.get("category")
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)

        queryset = queryset.order_by("-created_at")

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(queryset, request, view=self)
        serializer = PostSerializer(page, many=True)

        return paginator.get_paginated_response(serializer.data)

    def retrieve(self,request, pk=None):
        post = self.get_object(pk)
        if post.status != "published" and post.author != request.user:
            raise Http404

        return Response(PostSerializer(post).data)

    def create(self, request):
        serializer = PostWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        post = serializer.save(
            author=request.user,
            slug=generate_unique_slug(serializer.validated_data["title"]),
        )

        return Response(
            PostSerializer(post).data,
            status=status.HTTP_201_CREATED
        )

    def partial_update(self, request, pk=None):
        post = self.get_object(pk)
        serializer = PostWriteSerializer(
            post,
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        post = self.get_queryset().get(pk=post.pk)
        return Response(PostSerializer(post).data)

    def destroy(self, request, pk=None):
        post = self.get_object(pk)
        post.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
    
    @action(detail=True, methods=["get", "post"], url_path="comments")
    def comments(self, request, pk=None):
        post = self.get_object(pk)

        if post.status != Post.Status.PUBLISHED:
            raise Http404

        if request.method == "GET":
            comments = Comment.objects.filter(
                post=post
            ).select_related("author").order_by("created_at")

            serializer = CommentSerializer(comments, many=True)
            return Response(serializer.data)
        
        serializer = CommentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        comment = serializer.save(
            post=post,
            author=request.user,
        )

        send_new_comment_email.delay(comment.id)

        return Response(
            CommentSerializer(comment).data,
            status=status.HTTP_201_CREATED
        )