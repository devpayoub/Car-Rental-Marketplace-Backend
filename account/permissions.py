from rest_framework import permissions


class IsAdmin(permissions.BasePermission):
    """
    Permission class to check if user is an admin.
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'ADMIN'


class IsAgency(permissions.BasePermission):
    """
    Permission class to check if user is an agency.
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'AGENCY'


class IsCustomer(permissions.BasePermission):
    """
    Permission class to check if user is a customer.
    """
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == 'CUSTOMER'


class IsAgencyOwner(permissions.BasePermission):
    """
    Permission class to check if agency user owns the resource.
    """
    def has_object_permission(self, request, view, obj):
        # Check if user is authenticated and is an agency
        if not (request.user and request.user.is_authenticated and request.user.role == 'AGENCY'):
            return False
        
        # Check if the object has an agency attribute and it belongs to the user
        if hasattr(obj, 'agency'):
            return obj.agency.user == request.user
        
        # For Agency objects themselves
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        return False


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow owners of an object to edit it.
    """
    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request
        if request.method in permissions.SAFE_METHODS:
            return True

        # Write permissions are only allowed to the owner
        if hasattr(obj, 'user'):
            return obj.user == request.user
        
        return False
