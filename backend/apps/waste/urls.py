from rest_framework.routers import DefaultRouter
from .api import CategoryViewSet,ServiceViewSet
r=DefaultRouter(); r.register('waste-categories',CategoryViewSet,basename='waste-category'); r.register('services',ServiceViewSet,basename='service'); urlpatterns=r.urls
