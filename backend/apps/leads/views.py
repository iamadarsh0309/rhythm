from rest_framework.response import Response
from rest_framework.serializers import UUIDField

from apps.core.api import WorkspaceView
from apps.core.serializers import validated
from services.leads import LeadWrite, create_lead, lead_detail, lead_page

from .serializers import CallInput, CallOutput, LeadInput, LeadOutput, LeadQuery, validated_patch


def _idempotency_key(request):
    value = request.headers.get("Idempotency-Key")
    return None if value is None else UUIDField().run_validation(value)


class LeadListView(WorkspaceView):
    def get(self, request):
        params = validated(LeadQuery, request.query_params)
        rows, count = lead_page(self.member, **params)
        return Response(
            {
                "results": LeadOutput(rows, many=True).data,
                "count": count,
                "page": params["page"],
                "page_size": params["page_size"],
            }
        )

    def post(self, request):
        lead = create_lead(
            self.member,
            idempotency_key=_idempotency_key(request),
            **validated(LeadInput, request.data),
        )
        return Response(LeadOutput(lead).data, status=201)


class LeadDetailView(WorkspaceView):
    def get(self, request, lead_id):
        lead, calls = lead_detail(self.member, lead_id)
        data = LeadOutput(lead).data
        data["calls"] = CallOutput(calls, many=True).data
        return Response(data)

    def patch(self, request, lead_id):
        target = LeadWrite(self.member, lead_id)
        lead = target.update(**validated_patch(request.data))
        return Response(LeadOutput(lead).data)


class CallCreateView(WorkspaceView):
    def post(self, request, lead_id):
        target = LeadWrite(self.member, lead_id)
        call = target.log_call(
            idempotency_key=_idempotency_key(request),
            **validated(CallInput, request.data),
        )
        return Response(CallOutput(call).data, status=201)
