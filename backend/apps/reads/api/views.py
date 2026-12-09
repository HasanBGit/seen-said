from drf_spectacular.utils import extend_schema
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts import public as accounts
from apps.assignments import public as assignments
from apps.catalogue import public as catalogue
from apps.common.http import current_user_id, error_response
from apps.common.result import Err
from apps.studies import public as studies

from ..services import AnswerInput, submit_read
from .serializers import NextScanSerializer, SubmitReadSerializer


class NextScanView(APIView):
    permission_classes = [accounts.IsRadiologist]

    @extend_schema(responses={200: NextScanSerializer(allow_null=True)})
    def get(self, request: Request) -> Response:
        scan_id = assignments.next_scan_for(current_user_id(request))
        if scan_id is None:
            return Response({"scan": None})
        dataset = studies.dataset_slug_for_scan(scan_id) or ""
        payload = {
            "scan_id": scan_id,
            "images": studies.image_urls_for_scan(scan_id),
            "findings": [{"id": f.id, "name": f.name} for f in catalogue.findings_for_dataset(dataset)],
        }
        return Response({"scan": NextScanSerializer(payload).data})


class SubmitReadView(APIView):
    permission_classes = [accounts.IsRadiologist]

    @extend_schema(request=SubmitReadSerializer, responses={201: None})
    def post(self, request: Request) -> Response:
        data = SubmitReadSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        answers = [AnswerInput(**a) for a in data.validated_data["answers"]]
        scan_id, notes = data.validated_data["scan_id"], data.validated_data["notes"]
        result = submit_read(current_user_id(request), scan_id, answers, notes)
        if isinstance(result, Err):
            return error_response(result)
        return Response({"read_id": result.value}, status=201)
