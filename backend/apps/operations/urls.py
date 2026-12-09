from rest_framework.routers import DefaultRouter
from .api import TeamViewSet,VehicleViewSet,AssignmentViewSet
r=DefaultRouter(); r.register('teams',TeamViewSet); r.register('vehicles',VehicleViewSet); r.register('assignments',AssignmentViewSet); urlpatterns=r.urls
