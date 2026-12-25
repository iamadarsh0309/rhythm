import json

from django.conf import settings

PLAN_LIMITS = json.loads((settings.BASE_DIR / "usage-limits.json").read_text(encoding="utf-8"))
