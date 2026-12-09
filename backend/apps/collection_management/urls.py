from rest_framework.routers import DefaultRouter
from .api import RequestViewSet
r=DefaultRouter(); r.register('collection-requests',RequestViewSet,basename='collection-request'); urlpatterns=r.urls
