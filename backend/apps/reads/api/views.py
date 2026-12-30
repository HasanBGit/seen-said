import mimetypes
import re
from uuid import UUID

from django.http import FileResponse, Http404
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
        reader_id = current_user_id(request)
        scan_id = assignments.next_scan_for(reader_id)
        if scan_id is None:
            return Response({"scan": None, "remaining": 0})
        dataset = studies.dataset_slug_for_scan(scan_id) or ""
        payload = {
            "scan_id": scan_id,
            "images": studies.image_urls_for_scan(scan_id),
            "findings": [{"id": f.id, "name": f.name} for f in catalogue.findings_for_dataset(dataset)],
        }
        return Response({"scan": NextScanSerializer(payload).data, "remaining": assignments.open_count(reader_id)})


class SubmitReadView(APIView):
    permission_classes = [accounts.IsRadiologist]

    @extend_schema(request=SubmitReadSerializer, responses={201: None})
    def post(self, request: Request) -> Response:
        data = SubmitReadSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        answers = [AnswerInput(**a) for a in data.validated_data["answers"]]
        scan_id, notes = data.validated_data["scan_id"], data.validated_data["notes"]
        duration_ms = data.validated_data["duration_ms"]
        result = submit_read(current_user_id(request), scan_id, answers, notes, duration_ms)
        if isinstance(result, Err):
            return error_response(result)
        return Response({"read_id": result.value}, status=201)


SLICE_NAME = re.compile(r"\d{3}\.(?:png|jpe?g|webp)")


class ScanImageView(APIView):
    """One slice of a scan. A radiologist gets it only while the scan is open on their worklist.

    Admins may open any slice. The file name must look like a slice name, so nothing else on the disk can be asked for.
    """

    permission_classes = [accounts.IsRadiologist | accounts.IsStudyAdmin]

    @extend_schema(exclude=True)
    def get(self, request: Request, scan_id: UUID, filename: str) -> FileResponse:
        user_id = current_user_id(request)
        if not SLICE_NAME.fullmatch(filename):
            raise Http404
        if accounts.is_radiologist(user_id) and not assignments.can_read(user_id, scan_id):
            raise Http404
        image = studies.open_scan_image(scan_id, filename)
        if image is None:
            raise Http404
        content_type = mimetypes.guess_type(filename)[0] or "application/octet-stream"
        response = FileResponse(image, content_type=content_type)
        response["Cache-Control"] = "private, max-age=3600"
        return response
