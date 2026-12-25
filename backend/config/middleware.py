from django.conf import settings
from django.http import JsonResponse


class LimitRequestSize:
    """Bound JSON writes before DRF starts reading the request stream."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.method in {"POST", "PATCH", "PUT"}:
            try:
                length = int(request.META.get("CONTENT_LENGTH") or 0)
            except ValueError:
                length = -1
            if length < 0:
                return JsonResponse(
                    {"code": "bad_request", "message": "Invalid content length."}, status=400
                )
            if length > settings.DATA_UPLOAD_MAX_MEMORY_SIZE:
                return JsonResponse(
                    {"code": "too_large", "message": "The request exceeds 64 KiB."}, status=413
                )
        return self.get_response(request)
