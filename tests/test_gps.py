import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from main import format_location_payload, format_status_payload, request_android_location_permissions


def test_format_location_payload():
    assert format_location_payload({}) == "No location coordinates received yet"
    out = format_location_payload({"lon": 85.82, "lat": 20.29})
    assert out == "lat=20.29\nlon=85.82"


def test_format_status_payload():
    assert format_status_payload("provider-enabled", "gps") == "type=provider-enabled\ngps"


def test_android_permissions_noop_outside_android():
    assert request_android_location_permissions() is False
