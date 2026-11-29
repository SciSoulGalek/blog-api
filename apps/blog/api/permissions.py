from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsPostAuthorOrStaff(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True

        if request.method == 'DELETE':
            return obj.author == request.user or request.user.is_staff

        return obj.author == request.user