from rest_framework.views import APIView
from rest_framework import serializers
from rest_framework.response import Response
from django.db.models import Count
from apps.accounts.permissions import StaffOnly
from apps.collection_management.models import CollectionRequest
class SummarySerializer(serializers.Serializer): collection_requests=serializers.DictField(); total=serializers.IntegerField()
class SummaryView(APIView):
 serializer_class=SummarySerializer
 permission_classes=[StaffOnly]
 def get(self,request):
  counts={row['status']:row['count'] for row in CollectionRequest.objects.values('status').annotate(count=Count('id'))}
  return Response({'collection_requests':counts,'total':sum(counts.values())})
