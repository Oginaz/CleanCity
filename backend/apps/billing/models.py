from django.conf import settings
from django.db import models
from apps.waste.models import Service
from apps.collection_management.models import CollectionRequest
class PricingRule(models.Model): service=models.ForeignKey(Service,on_delete=models.PROTECT,related_name='pricing_rules'); name=models.CharField(max_length=120); amount=models.DecimalField(max_digits=12,decimal_places=2); unit_amount=models.DecimalField(max_digits=12,decimal_places=2,null=True,blank=True); effective_from=models.DateTimeField(); effective_to=models.DateTimeField(null=True,blank=True); is_active=models.BooleanField(default=True)
class SubscriptionPlan(models.Model): name=models.CharField(max_length=120); service=models.ForeignKey(Service,on_delete=models.PROTECT); amount=models.DecimalField(max_digits=12,decimal_places=2); interval=models.CharField(max_length=30,default='MONTHLY'); is_active=models.BooleanField(default=True)
class Invoice(models.Model):
    class Status(models.TextChoices): ISSUED='ISSUED'; PARTIALLY_PAID='PARTIALLY_PAID'; PAID='PAID'; VOID='VOID'
    customer=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name='invoices'); request=models.ForeignKey(CollectionRequest,on_delete=models.PROTECT,related_name='invoices',null=True,blank=True); number=models.CharField(max_length=40,unique=True); subtotal=models.DecimalField(max_digits=12,decimal_places=2); total=models.DecimalField(max_digits=12,decimal_places=2); status=models.CharField(max_length=20,choices=Status.choices,default=Status.ISSUED); issued_at=models.DateTimeField(auto_now_add=True)
class InvoiceLine(models.Model): invoice=models.ForeignKey(Invoice,on_delete=models.CASCADE,related_name='lines'); description=models.CharField(max_length=255); quantity=models.DecimalField(max_digits=10,decimal_places=3); unit_price=models.DecimalField(max_digits=12,decimal_places=2); amount=models.DecimalField(max_digits=12,decimal_places=2); pricing_snapshot=models.JSONField(default=dict)
class Payment(models.Model):
    class Status(models.TextChoices): PENDING='PENDING'; CONFIRMED='CONFIRMED'; FAILED='FAILED'; RECONCILED='RECONCILED'
    invoice=models.ForeignKey(Invoice,on_delete=models.PROTECT,related_name='payments'); provider=models.CharField(max_length=40,default='MPESA'); provider_reference=models.CharField(max_length=120,unique=True); amount=models.DecimalField(max_digits=12,decimal_places=2); status=models.CharField(max_length=20,choices=Status.choices,default=Status.PENDING); confirmed_at=models.DateTimeField(null=True,blank=True); raw_response=models.JSONField(default=dict)
