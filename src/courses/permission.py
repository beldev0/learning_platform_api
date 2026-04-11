from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsOwner(BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated or request.user.is_suspend :
            return False

        if request.method in SAFE_METHODS :
            return True
        
        if request.user.is_superuser :
            return True

        return request.user.groups.filter(name="Teacher").exists()

    def has_object_permission(self, request, view, obj):
        if not request.user.is_authenticated:
            return False

        if request.user.is_suspend :
            return False

        if request.method in SAFE_METHODS :
            return True
        
        if request.method in ['PUT', 'PATCH'] :
            return request.user.groups.filter(name="Teacher").exists()
        
        else :
            return request.user == obj.owner