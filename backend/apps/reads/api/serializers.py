from typing import Any

from rest_framework import serializers

# A day in milliseconds. Anything longer is not a real reading time.
LONGEST_MS = 24 * 60 * 60 * 1000


def milliseconds() -> serializers.IntegerField:
    return serializers.IntegerField(required=False, allow_null=True, default=None, min_value=0, max_value=LONGEST_MS)


class FindingSerializer(serializers.Serializer[dict[str, Any]]):
    id = serializers.CharField()
    name = serializers.CharField()


class NextScanSerializer(serializers.Serializer[dict[str, Any]]):
    """What a radiologist is allowed to receive: an id, images and the list of findings to answer.

    No report, indication, importance tag or other reader's answer is ever part of this payload.
    """

    scan_id = serializers.UUIDField()
    images = serializers.ListField(child=serializers.CharField())
    findings = FindingSerializer(many=True)


class AnswerSerializer(serializers.Serializer[dict[str, Any]]):
    finding_id = serializers.CharField(max_length=100)
    answer = serializers.CharField(max_length=10)
    confidence = serializers.IntegerField(required=False, allow_null=True, default=None)
    time_ms = milliseconds()


class SubmitReadSerializer(serializers.Serializer[dict[str, Any]]):
    scan_id = serializers.UUIDField()
    answers = AnswerSerializer(many=True)
    notes = serializers.CharField(required=False, allow_blank=True, default="", max_length=5000)
    duration_ms = milliseconds()
