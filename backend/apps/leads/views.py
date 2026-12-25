from rest_framework.response import Response

from apps.core.api import WorkspaceView
from apps.core.serializers import validated
from services.leads import create_lead, lead_detail, lead_page, log_call, update_lead

from .serializers import CallInput, CallOutput, LeadInput, LeadOutput, LeadQuery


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
        lead = create_lead(self.member, **validated(LeadInput, request.data))
        return Response(LeadOutput(lead).data, status=201)


class LeadDetailView(WorkspaceView):
    def get(self, request, lead_id):
        lead, calls = lead_detail(self.member, lead_id)
        data = LeadOutput(lead).data
        data["calls"] = CallOutput(calls, many=True).data
        return Response(data)

    def patch(self, request, lead_id):
        changes = validated(LeadInput, request.data, partial=True)
        return Response(LeadOutput(update_lead(self.member, lead_id, **changes)).data)


class CallCreateView(WorkspaceView):
    def post(self, request, lead_id):
        call = log_call(self.member, lead_id, **validated(CallInput, request.data))
        return Response(CallOutput(call).data, status=201)
