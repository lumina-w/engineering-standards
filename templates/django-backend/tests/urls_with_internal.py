from django.urls import include, path
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from config.urls import urlpatterns as service_urlpatterns


class PublicView(APIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        return Response({})


class InternalView(APIView):
    @extend_schema(responses=OpenApiTypes.OBJECT)
    def get(self, request):
        return Response({})


urlpatterns = [
    *service_urlpatterns,
    path("api/v1/things/", PublicView.as_view()),
    path("internal/", include([path("sync/", InternalView.as_view())])),
]
