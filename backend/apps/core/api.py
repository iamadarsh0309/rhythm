from django.db import transaction
from django.utils.decorators import method_decorator
from rest_framework.authentication import SessionAuthentication
from rest_framework.exceptions import PermissionDenied
from rest_framework.parsers import JSONParser
from rest_framework.permissions import SAFE_METHODS, AllowAny, IsAuthenticated
from rest_framework.renderers import JSONRenderer
from rest_framework.response import Response
from rest_framework.views import APIView

from services.usage import PlanLimit, RateLimited, consume_request


class CsrfSessionAuthentication(SessionAuthentication):
    def authenticate(self, request):
        result = super().authenticate(request)
        # DRF's session authenticator normally skips anonymous requests, including login.
        if result is None and request.method not in SAFE_METHODS:
            self.enforce_csrf(request)
        return result

    def enforce_csrf(self, request):
        try:
            super().enforce_csrf(request)
        except PermissionDenied:
            raise PermissionDenied("CSRF verification failed.", code="csrf_failed") from None


def _validation_message(data):
    if isinstance(data, dict):
        field, detail = next(iter(data.items()))
        message = _validation_message(detail)
        return message if field in ("non_field_errors", "detail") else f"{field}: {message}"
    if isinstance(data, list):
        return _validation_message(data[0])
    return str(data)


class JSONView(APIView):
    authentication_classes = (CsrfSessionAuthentication,)
    permission_classes = (AllowAny,)
    parser_classes = (JSONParser,)
    renderer_classes = (JSONRenderer,)

    def handle_exception(self, exc):
        if isinstance(exc, PlanLimit):
            return Response({"code": "plan_limit", "message": str(exc)}, status=409)
        if isinstance(exc, RateLimited):
            return Response(
                {"code": "rate_limited", "message": "Request limit reached."},
                headers={"Retry-After": str(exc.retry_after)},
                status=429,
            )
        response = super().handle_exception(exc)
        if response.status_code == 400:
            code, message = "validation", _validation_message(response.data)
        elif response.status_code == 404:
            code, message = "not_found", "Not found."
        else:
            detail = response.data["detail"]
            code, message = detail.code, str(detail)
        response.data = {"code": code, "message": message[:240]}
        return response


@method_decorator(transaction.non_atomic_requests, name="dispatch")
class WorkspaceView(JSONView):
    permission_classes = (IsAuthenticated,)

    def initial(self, request, *args, **kwargs):
        super().initial(request, *args, **kwargs)
        # WorkspaceBackend loads this relation with the active user's session.
        self.member = request.user.membership
        # Rate accounting commits independently of the business transaction.
        consume_request(self.member)
