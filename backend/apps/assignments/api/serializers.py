from typing import Any

from rest_framework import serializers


class RadiologistSerializer(serializers.Serializer[dict[str, Any]]):
    id = serializers.IntegerField()
    name = serializers.CharField()
    assigned = serializers.IntegerField()


class ScanReaderSerializer(serializers.Serializer[dict[str, Any]]):
    name = serializers.CharField()
    done = serializers.BooleanField()


class ScanAssignmentSerializer(serializers.Serializer[dict[str, Any]]):
    """The scan's own name in its dataset is left out: it leads to the report."""

    scan_id = serializers.UUIDField()
    dataset = serializers.CharField()
    slices = serializers.IntegerField()
    readers = ScanReaderSerializer(many=True)


class AssignmentsSerializer(serializers.Serializer[dict[str, Any]]):
    radiologists = RadiologistSerializer(many=True)
    scans = ScanAssignmentSerializer(many=True)


class AssignScansSerializer(serializers.Serializer[dict[str, Any]]):
    scan_ids = serializers.ListField(child=serializers.UUIDField(), allow_empty=False, max_length=500)
    reader_ids = serializers.ListField(child=serializers.IntegerField(min_value=1), max_length=10)
