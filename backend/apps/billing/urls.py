from rest_framework.routers import DefaultRouter
from .api import InvoiceViewSet,PaymentViewSet
r=DefaultRouter(); r.register('invoices',InvoiceViewSet,basename='invoice'); r.register('payments',PaymentViewSet,basename='payment'); urlpatterns=r.urls
