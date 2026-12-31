from drf_spectacular.utils import extend_schema
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts import public as accounts
from apps.common.http import error_response
from apps.common.result import Err

from .. import selectors
from ..services import assign_scans
from .serializers import AssignmentsSerializer, AssignScansSerializer


def _assignments() -> Response:
    ids = accounts.radiologist_ids()
    names = accounts.usernames(ids)
    counts = selectors.assigned_counts()
    radiologists = [{"id": i, "name": names[i], "assigned": counts.get(i, 0)} for i in ids]
    return Response(AssignmentsSerializer({"radiologists": radiologists, "scans": selectors.scan_assignments()}).data)


class AssignmentsView(APIView):
    permission_classes = [accounts.IsStudyAdmin]

    @extend_schema(responses={200: AssignmentsSerializer})
    def get(self, request: Request) -> Response:
        return _assignments()

    @extend_schema(request=AssignScansSerializer, responses={200: AssignmentsSerializer})
    def post(self, request: Request) -> Response:
        """Give the scans to two radiologists. Answers with the new state, so the screen needs no second call."""
        data = AssignScansSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        result = assign_scans(data.validated_data["scan_ids"], data.validated_data["reader_ids"])
        if isinstance(result, Err):
            return error_response(result)
        return _assignments()
