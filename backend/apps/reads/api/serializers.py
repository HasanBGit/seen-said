from typing import Any

from rest_framework import serializers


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
    severity = serializers.CharField(max_length=10, required=False, allow_blank=True, default="")
    confidence = serializers.IntegerField(required=False, allow_null=True, default=None)


class SubmitReadSerializer(serializers.Serializer[dict[str, Any]]):
    scan_id = serializers.UUIDField()
    answers = AnswerSerializer(many=True)
    notes = serializers.CharField(required=False, allow_blank=True, default="", max_length=5000)
