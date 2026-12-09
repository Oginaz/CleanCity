from rest_framework.routers import DefaultRouter
from .api import AddressViewSet,AreaViewSet
r=DefaultRouter(); r.register('addresses',AddressViewSet,basename='address'); r.register('service-areas',AreaViewSet,basename='service-area'); urlpatterns=r.urls
