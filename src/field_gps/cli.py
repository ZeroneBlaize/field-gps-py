"""CLI & plotting entrypoint for field-gps-py (works without Android hardware)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from field_gps.telemetry import (
    TrackPoint,
    compute_track_stats,
    export_csv,
    export_geojson,
    export_gpx,
    generate_demo_track,
    load_track,
)


def save_track_plot(points: list[TrackPoint], plot_out: Path) -> None:
    """Render a side-by-side planimetric GPS loop & elevation profile PNG."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    stats = compute_track_stats(points)
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2))
    fig.patch.set_facecolor("#fafaf9")

    lons = [p.lon for p in points]
    lats = [p.lat for p in points]
    alts = [p.alt_m for p in points]
    idx = list(range(1, len(points) + 1))

    axes[0].plot(lons, lats, color="#2e6b5e", linewidth=2, marker="o", markersize=4)
    axes[0].scatter([lons[0]], [lats[0]], color="#c85a32", s=80, zorder=5, label="Start/End")
    axes[0].set_title(f"GPS Loop ({stats['distance_km']} km)")
    axes[0].set_xlabel("Longitude (°E)")
    axes[0].set_ylabel("Latitude (°N)")
    axes[0].legend(fontsize=8)
    axes[0].grid(alpha=0.3)

    axes[1].fill_between(idx, alts, min(alts) - 2, color="#4338ca", alpha=0.18)
    axes[1].plot(idx, alts, color="#4338ca", linewidth=2)
    axes[1].set_title(f"Elevation Profile (+{stats['elevation_gain_m']} m gain)")
    axes[1].set_xlabel("Track Point #")
    axes[1].set_ylabel("Altitude (m)")
    axes[1].grid(alpha=0.3)

    fig.tight_layout()
    plot_out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(plot_out, dpi=160)
    plt.close(fig)


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Field GPS track loader, analyzer, replay, and GPX/GeoJSON/CSV exporter"
    )
    ap.add_argument(
        "--input", type=Path, default=None, help="Optional .gpx, .geojson, or .csv track file"
    )
    ap.add_argument("--points", type=int, default=18, help="Simulated track point count")
    ap.add_argument("--out-dir", type=Path, default=None, help="Optional export directory")
    ap.add_argument("--plot-out", type=Path, default=None, help="Save track & elevation PNG plot")
    ap.add_argument("--json", action="store_true", help="Output JSON stats summary")
    args = ap.parse_args()

    if args.input is not None:
        raw = args.input.read_text(encoding="utf-8")
        track = load_track(args.input.suffix, raw)
    else:
        track = generate_demo_track(num_points=args.points)
    stats = compute_track_stats(track)

    if args.out_dir is not None:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        (args.out_dir / "track.gpx").write_text(export_gpx(track), encoding="utf-8")
        (args.out_dir / "track.geojson").write_text(export_geojson(track), encoding="utf-8")
        (args.out_dir / "track.csv").write_text(export_csv(track), encoding="utf-8")

    if args.plot_out is not None:
        save_track_plot(track, args.plot_out)

    if args.json:
        print(json.dumps(stats, indent=2))
    else:
        print(
            f"Track: {stats['points']} pts | {stats['distance_km']} km | "
            f"+{stats['elevation_gain_m']} m / -{stats['elevation_loss_m']} m"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
