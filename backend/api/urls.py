from django.urls import path
from .views import SiteInfo, ContactAPIView

urlpatterns = [
    path('site/', SiteInfo.as_view(), name='site-info'),
    path('contact/', ContactAPIView.as_view(), name='contact'),
]
