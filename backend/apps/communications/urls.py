from rest_framework.routers import DefaultRouter
from .api import NotificationViewSet
r=DefaultRouter(); r.register('notifications',NotificationViewSet,basename='notification'); urlpatterns=r.urls
