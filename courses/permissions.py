from rest_framework import permissions

class IsOwnerOrReadOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        if request.method == "POST":
            return (
                request.user.is_authenticated 
                and hasattr(request.user, "profile") 
                and request.user.profile.role == "teacher"
            )
        return True

    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        # Only the owner can update/delete
        return obj.owner == request.user