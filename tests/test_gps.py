import json
from pathlib import Path

import pytest

from field_gps import (
    TrackPoint,
    compute_track_stats,
    export_csv,
    export_geojson,
    export_gpx,
    format_location_payload,
    format_status_payload,
    generate_demo_track,
    haversine_km,
)
from field_gps.cli import save_track_plot
from field_gps.mobile_app import request_android_location_permissions
from field_gps.telemetry import load_csv, load_geojson, load_gpx, load_track


def test_track_point_validation() -> None:
    with pytest.raises(ValueError, match="Latitude"):
        TrackPoint(lat=95.0, lon=0.0)
    with pytest.raises(ValueError, match="Longitude"):
        TrackPoint(lat=0.0, lon=200.0)


def test_haversine_and_stats() -> None:
    assert round(haversine_km(20.0, 85.0, 20.0, 85.0), 6) == 0.0
    track = generate_demo_track(12)
    stats = compute_track_stats(track)
    assert stats["points"] == 12
    assert float(stats["distance_km"]) > 1.0
    assert float(stats["elevation_gain_m"]) > 0.0


def test_exports_gpx_geojson_csv(tmp_path: Path) -> None:
    track = generate_demo_track(6)
    gpx = export_gpx(track, name="Campus <Test>")
    assert "<gpx version=\"1.1\"" in gpx
    assert "Campus &lt;Test&gt;" in gpx

    gj = json.loads(export_geojson(track, name="Loop"))
    assert gj["type"] == "FeatureCollection"
    assert gj["features"][0]["geometry"]["type"] == "LineString"
    assert len(gj["features"][0]["geometry"]["coordinates"]) == 6

    csv_text = export_csv(track)
    assert csv_text.startswith("timestamp,lat,lon,alt_m,accuracy_m")
    assert len(csv_text.strip().splitlines()) == 7

    plot_path = tmp_path / "track.png"
    save_track_plot(track, plot_path)
    assert plot_path.is_file() and plot_path.stat().st_size > 1000


def test_formatters_and_android_noop() -> None:
    assert format_location_payload({"lon": 85.82, "lat": 20.29}) == "lat=20.29\nlon=85.82"
    assert format_status_payload("provider-enabled", "gps") == "type=provider-enabled\ngps"
    assert request_android_location_permissions() is False


def test_roundtrip_loaders_and_xxe_rejection() -> None:
    track = generate_demo_track(5)
    assert len(load_gpx(export_gpx(track))) == 5
    assert len(load_geojson(export_geojson(track))) == 5
    assert len(load_csv(export_csv(track))) == 5
    assert len(load_track(".gpx", export_gpx(track))) == 5

    with pytest.raises(ValueError, match="Unsafe XML"):
        load_gpx('<?xml version="1.0"?><!DOCTYPE foo [<!ENTITY xxe "bad">]><gpx/>')

    with pytest.raises(ValueError, match="Unsupported track format"):
        load_track(".kml", "<kml/>")
