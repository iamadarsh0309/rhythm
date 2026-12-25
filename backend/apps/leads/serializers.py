from datetime import UTC

from rest_framework import serializers

from apps.core.serializers import StrictStringFields, validated
from services.leads import MAX_PAGE_SIZE, SORTS

from .models import LEAD_FIELDS, Call, Lead, Status


class LeadQuery(StrictStringFields, serializers.Serializer):
    q = serializers.CharField(max_length=200, allow_blank=True, default="")
    status = serializers.ChoiceField(choices=Status.values, allow_blank=True, default="")
    page = serializers.IntegerField(min_value=1, max_value=2_147_483_647, default=1)
    page_size = serializers.IntegerField(min_value=1, max_value=MAX_PAGE_SIZE, default=25)
    sort = serializers.ChoiceField(choices=SORTS, default="-created_at")


class LeadInput(StrictStringFields, serializers.ModelSerializer):
    class Meta:
        model = Lead
        fields = LEAD_FIELDS

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError("Provide at least one lead field.")
        return attrs


def validated_patch(data):
    # The version is a precondition, not a writable field. Keep the existing
    # strict string and nonempty checks for the rest of the payload.
    if not isinstance(data, dict):
        raise serializers.ValidationError("Expected an object.")
    fields = data.copy()
    version = fields.pop("version", None)
    if type(version) is not int or version < 1:
        raise serializers.ValidationError({"version": "Expected a positive integer."})
    return {"version": version, **validated(LeadInput, fields, partial=True)}


class LeadOutput(serializers.ModelSerializer):
    owner = serializers.CharField(source="owner.display_name", default="Former member")
    created_at = serializers.DateTimeField(default_timezone=UTC)
    updated_at = serializers.DateTimeField(default_timezone=UTC)

    class Meta:
        model = Lead
        fields = ("id", *LEAD_FIELDS, "version", "owner", "created_at", "updated_at")


class CallInput(StrictStringFields, serializers.ModelSerializer):
    class Meta:
        model = Call
        fields = ("outcome", "note")
        extra_kwargs = {"note": {"required": True}}


class CallOutput(serializers.ModelSerializer):
    actor = serializers.CharField(source="actor.display_name", default="Former member")
    created_at = serializers.DateTimeField(default_timezone=UTC)

    class Meta:
        model = Call
        fields = ("id", "outcome", "note", "actor", "created_at")
