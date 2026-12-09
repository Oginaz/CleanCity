from django.urls import path
from .api import SummaryView
urlpatterns=[path('analytics/summary/',SummaryView.as_view())]
