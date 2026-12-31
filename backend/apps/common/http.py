"""Map a service error to an HTTP response in one place."""

from rest_framework.exceptions import NotAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from .result import Err

_STATUS = {
    "not_found": 404,
    "not_assigned": 403,
    "already_submitted": 409,
    "already_assigned": 409,
}


def error_response(err: Err) -> Response:
    return Response({"error": err.code, "message": err.message}, status=_STATUS.get(err.code, 400))


def current_user_id(request: Request) -> int:
    """The id of the logged-in user. Raises 401/403 handling in DRF if there is none."""
    user_id = getattr(request.user, "id", None)
    if not isinstance(user_id, int):
        raise NotAuthenticated()
    return user_id
