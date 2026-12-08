from django.contrib import admin
from django.urls import include, path
from django.http import JsonResponse
from django.db.models import Count
from rest_framework import serializers, viewsets, routers
from maintenance.models import Equipment, MaintenanceRequest

class EquipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Equipment
        fields = "__all__"

class RequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = MaintenanceRequest
        fields = "__all__"

class EquipmentView(viewsets.ModelViewSet):
    queryset = Equipment.objects.all().order_by("id")
    serializer_class = EquipmentSerializer

class RequestView(viewsets.ModelViewSet):
    queryset = MaintenanceRequest.objects.all().order_by("id")
    serializer_class = RequestSerializer

def statistics(request):
    return JsonResponse({"equipment":Equipment.objects.count(),"requests":list(MaintenanceRequest.objects.values("status").annotate(total=Count("id")))})
router = routers.DefaultRouter()
router.register("equipment",EquipmentView)
router.register("requests",RequestView)
urlpatterns = [path("admin/",admin.site.urls),path("api/",include(router.urls)),path("statistics/",statistics)]
