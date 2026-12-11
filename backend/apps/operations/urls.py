from rest_framework.routers import DefaultRouter
from .api import TeamViewSet,VehicleViewSet,AssignmentViewSet,CollectorAssignmentViewSet
r=DefaultRouter(); r.register('teams',TeamViewSet); r.register('vehicles',VehicleViewSet); r.register('assignments',AssignmentViewSet); r.register('collector/assignments',CollectorAssignmentViewSet,basename='collector-assignment'); urlpatterns=r.urls
