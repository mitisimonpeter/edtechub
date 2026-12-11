from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .serializers import ContactSerializer
from core.models import SiteSetting


class SiteInfo(APIView):
    def get(self, request):
        data = {
            'brand': 'Edtech Hub Uganda',
            'tagline': 'Empowering Youth. Transforming Education.',
            'mission': 'Bridging the Digital Divide through Artificial Intelligence, Digital Learning and Youth Innovation.'
        }
        # allow override via SiteSetting entries
        for s in SiteSetting.objects.all():
            data[s.key] = s.value
        return Response(data)


class ContactAPIView(APIView):
    def post(self, request):
        serializer = ContactSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'detail': 'received'}, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
