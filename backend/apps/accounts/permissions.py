from rest_framework.permissions import BasePermission
class HasRole(BasePermission):
    roles=()
    def has_permission(self,request,view): return bool(request.user and request.user.is_authenticated and (request.user.is_superuser or any(request.user.has_role(r) for r in self.roles)))
class StaffOnly(HasRole): roles=('ADMIN','OPS_MANAGER')
class CollectorOnly(HasRole): roles=('COLLECTOR',)
