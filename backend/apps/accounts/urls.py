from django.urls import path
from rest_framework.routers import DefaultRouter
from .views import RegisterView, LoginView, RefreshView, LogoutView, MeView, ProfileView
from .api import CollectorViewSet

r=DefaultRouter(); r.register('collectors',CollectorViewSet,basename='collector')
urlpatterns=r.urls+[path('auth/register/',RegisterView.as_view()),path('auth/login/',LoginView.as_view()),path('auth/refresh/',RefreshView.as_view()),path('auth/logout/',LogoutView.as_view()),path('auth/me/',MeView.as_view()),path('auth/profile/',ProfileView.as_view())]
