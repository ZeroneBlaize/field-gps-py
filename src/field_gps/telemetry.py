"""Pure-Python GPS track modeling, Haversine statistics, GPX/GeoJSON/CSV export, and replay."""

from __future__ import annotations

import csv
import io
import json
import math
from dataclasses import dataclass
from typing import Any
from xml.sax.saxutils import escape as xml_escape

EARTH_RADIUS_KM = 6371.0088


@dataclass(frozen=True)
class TrackPoint:
    lat: float
    lon: float
    alt_m: float = 0.0
    timestamp: str = ""
    accuracy_m: float = 5.0

    def __post_init__(self) -> None:
        if not (-90.0 <= self.lat <= 90.0):
            raise ValueError(f"Latitude out of range (-90..90): {self.lat}")
        if not (-180.0 <= self.lon <= 180.0):
            raise ValueError(f"Longitude out of range (-180..180): {self.lon}")


def format_location_payload(payload: dict[str, Any]) -> str:
    """Format GPS keyword payload into deterministic human-readable lines."""
    if not payload:
        return "No location coordinates received yet"
    return "\n".join(f"{key}={value}" for key, value in sorted(payload.items()))


def format_status_payload(stype: str, status: str) -> str:
    """Format GPS provider status update cleanly."""
    return f"type={stype}\n{status}"


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in kilometers between two WGS84 coordinates."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2.0) ** 2
    return 2.0 * EARTH_RADIUS_KM * math.asin(min(1.0, math.sqrt(a)))


def compute_track_stats(points: list[TrackPoint]) -> dict[str, float | int]:
    """Summarize total distance, elevation gain/loss, and bounds for a track."""
    if not points:
        return {
            "points": 0,
            "distance_km": 0.0,
            "elevation_gain_m": 0.0,
            "elevation_loss_m": 0.0,
            "min_alt_m": 0.0,
            "max_alt_m": 0.0,
        }
    dist = 0.0
    gain = 0.0
    loss = 0.0
    for prev, curr in zip(points, points[1:], strict=False):
        dist += haversine_km(prev.lat, prev.lon, curr.lat, curr.lon)
        delta_alt = curr.alt_m - prev.alt_m
        if delta_alt > 0:
            gain += delta_alt
        else:
            loss += abs(delta_alt)
    alts = [p.alt_m for p in points]
    return {
        "points": len(points),
        "distance_km": round(dist, 4),
        "elevation_gain_m": round(gain, 2),
        "elevation_loss_m": round(loss, 2),
        "min_alt_m": round(min(alts), 2),
        "max_alt_m": round(max(alts), 2),
    }


def generate_demo_track(num_points: int = 18) -> list[TrackPoint]:
    """Generate a deterministic campus/field loop track for desktop replay without hardware."""
    if num_points < 2:
        raise ValueError("num_points must be >= 2")
    base_lat, base_lon = 20.1490, 85.6710
    pts: list[TrackPoint] = []
    for i in range(num_points):
        angle = (2.0 * math.pi * i) / (num_points - 1)
        lat = round(base_lat + 0.0045 * math.sin(angle), 6)
        lon = round(base_lon + 0.0052 * math.cos(angle), 6)
        alt = round(42.0 + 9.5 * math.sin(angle * 2.0) + 2.0 * math.cos(angle), 2)
        ts = f"2026-12-20T07:{i * 2 % 60:02d}:00Z"
        pts.append(TrackPoint(lat=lat, lon=lon, alt_m=alt, timestamp=ts, accuracy_m=3.5))
    return pts


def export_csv(points: list[TrackPoint]) -> str:
    """Serialize track points into CSV text."""
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["timestamp", "lat", "lon", "alt_m", "accuracy_m"])
    for p in points:
        writer.writerow([p.timestamp, p.lat, p.lon, p.alt_m, p.accuracy_m])
    return buf.getvalue()


def export_geojson(points: list[TrackPoint], name: str = "Field GPS Track") -> str:
    """Serialize track points as a GeoJSON FeatureCollection with LineString geometry."""
    coords = [[p.lon, p.lat, p.alt_m] for p in points]
    payload = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {
                    "name": name,
                    **compute_track_stats(points),
                },
                "geometry": {
                    "type": "LineString",
                    "coordinates": coords,
                },
            }
        ],
    }
    return json.dumps(payload, indent=2)


def export_gpx(points: list[TrackPoint], name: str = "Field GPS Track") -> str:
    """Serialize track points as valid XML GPX 1.1 text."""
    safe_name = xml_escape(name)
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<gpx version="1.1" creator="field-gps-py" xmlns="http://www.topografix.com/GPX/1/1">',
        f"  <trk><name>{safe_name}</name><trkseg>",
    ]
    for p in points:
        time_el = f"<time>{xml_escape(p.timestamp)}</time>" if p.timestamp else ""
        lines.append(
            f'    <trkpt lat="{p.lat}" lon="{p.lon}"><ele>{p.alt_m}</ele>{time_el}</trkpt>'
        )
    lines.extend(["  </trkseg></trk>", "</gpx>"])
    return "\n".join(lines) + "\n"
