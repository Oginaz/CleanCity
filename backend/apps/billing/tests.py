from decimal import Decimal
from django.test import TestCase
from .models import Invoice,InvoiceLine
from apps.accounts.models import User
class BillingTests(TestCase):
 def test_invoice_line_uses_decimal_snapshot(self):
  user=User.objects.create_user('d@example.com','password123'); invoice=Invoice.objects.create(customer=user,number='INV-1',subtotal=Decimal('10.00'),total=Decimal('10.00')); line=InvoiceLine.objects.create(invoice=invoice,description='service',quantity=Decimal('1'),unit_price=Decimal('10.00'),amount=Decimal('10.00'),pricing_snapshot={'amount':'10.00'}); self.assertEqual(line.amount,Decimal('10.00')); self.assertEqual(line.pricing_snapshot['amount'],'10.00')
