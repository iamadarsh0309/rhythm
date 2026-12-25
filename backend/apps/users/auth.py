from django.contrib.auth.backends import ModelBackend

from .models import User


class WorkspaceBackend(ModelBackend):
    """Load fresh membership and plan data with each session's user lookup."""

    def get_user(self, user_id):
        try:
            user = User.objects.select_related("membership__workspace__subscription").get(
                pk=user_id, membership__workspace__subscription__isnull=False
            )
        except User.DoesNotExist:
            return None
        return user if self.user_can_authenticate(user) else None
