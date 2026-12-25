from django.http import JsonResponse
from django.urls import include, path

urlpatterns = [path("api/v1/", include("apps.core.urls"))]


def csrf_failure(request, reason=""):
    return JsonResponse({"code": "csrf", "message": "Refresh the page and try again."}, status=403)
