from collections.abc import Mapping

from django.http import QueryDict
from rest_framework import serializers


class StrictStringFields:
    """Reject undeclared fields and implicit numeric-to-string coercion."""

    def to_internal_value(self, data):
        if not isinstance(data, Mapping):
            raise serializers.ValidationError({"non_field_errors": ["Expected an object."]})
        if isinstance(data, QueryDict):
            if any(len(values) != 1 for _, values in data.lists()):
                raise serializers.ValidationError(
                    {"non_field_errors": ["Repeated parameters are not allowed."]}
                )
            data = data.dict()
        if data.keys() - self.fields.keys():
            raise serializers.ValidationError({"non_field_errors": ["Unknown field."]})
        if any(not isinstance(value, str) for value in data.values()):
            raise serializers.ValidationError({"non_field_errors": ["Expected string values."]})
        return super().to_internal_value(data)


class LoginInput(StrictStringFields, serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(max_length=4096, trim_whitespace=False, write_only=True)


def validated(serializer_type, data, **kwargs):
    serializer = serializer_type(data=data, **kwargs)
    serializer.is_valid(raise_exception=True)
    return serializer.validated_data
