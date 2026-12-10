from django.db import models

class WasteCategory(models.Model):
    name=models.CharField(max_length=120, unique=True);
    unit=models.CharField(max_length=30, default='container');
    is_active=models.BooleanField(default=True)

    class Meta:
         verbose_name_plural = "Waste Categories"

    def __str__(self):
         return self.name

class Service(models.Model):
    class Pricing(models.TextChoices): FIXED='FIXED','Fixed'; QUANTITY='QUANTITY','Quantity'; SUBSCRIPTION='SUBSCRIPTION','Subscription'
    name=models.CharField(max_length=160);
    description=models.TextField(blank=True);
    pricing_type=models.CharField(max_length=20, choices=Pricing.choices);
    categories=models.ManyToManyField(WasteCategory, related_name='services');
    is_active=models.BooleanField(default=True)


    def __str__(self):
         return self.name
