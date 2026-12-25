from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.db import DatabaseError, InterfaceError, connection
from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from rest_framework.exceptions import AuthenticationFailed
from rest_framework.response import Response

from services.usage import usage_for
from services.workspaces import membership_for

from .api import JSONView, WorkspaceView
from .serializers import LoginInput, validated


class HealthView(JSONView):
    authentication_classes = ()

    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        except (DatabaseError, InterfaceError):
            return Response({"code": "unavailable", "message": "Database unavailable."}, status=503)
        return Response({"status": "ok", "database": "ok"})


def _session(member=None):
    payload = {"demo": settings.DEMO_MODE, "user": None}
    if member is not None:
        payload["user"] = {
            "name": member.display_name,
            "username": member.user.get_username(),
            "role": member.role,
        }
        payload["workspace"] = {
            "name": member.workspace.name,
            "plan": member.workspace.subscription.plan,
        }
    return Response(payload)


class SessionView(JSONView):
    @method_decorator(ensure_csrf_cookie)
    def get(self, request):
        return _session(request.user.membership if request.user.is_authenticated else None)

    def post(self, request):
        credentials = validated(LoginInput, request.data)
        user = authenticate(request, **credentials)
        if user is None:
            raise AuthenticationFailed("Invalid username or password.")
        member = membership_for(user)
        login(request, user)
        return _session(member)

    def delete(self, request):
        logout(request)
        return Response(status=204)


class UsageView(WorkspaceView):
    def get(self, request):
        return Response(usage_for(self.member))


def not_found(request):
    return JsonResponse({"code": "not_found", "message": "Not found."}, status=404)
