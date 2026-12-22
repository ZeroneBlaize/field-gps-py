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
    """Render a planimetric GPS loop (equal aspect) & monochrome elevation profile PNG."""
    import math

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import MaxNLocator

    stats = compute_track_stats(points)
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2))
    fig.patch.set_facecolor("#fafafa")
    for ax in axes:
        ax.set_facecolor("#ffffff")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color("#d4d4d8")
        ax.spines["bottom"].set_color("#d4d4d8")

    lons = [p.lon for p in points]
    lats = [p.lat for p in points]
    alts = [p.alt_m for p in points]
    idx = list(range(1, len(points) + 1))
    mean_lat = sum(lats) / len(lats) if lats else 0.0
    aspect = 1.0 / max(0.1, math.cos(math.radians(mean_lat)))

    axes[0].plot(lons, lats, color="#18181b", linewidth=2.0, marker="o", markersize=3.8)
    axes[0].scatter(
        [lons[0]], [lats[0]], color="#d55e00", s=85, zorder=5, edgecolor="#ffffff",
        linewidth=1.2, label="Start / End",
    )
    axes[0].set_aspect(aspect, adjustable="datalim")
    axes[0].set_title(
        f"GPS Loop ({stats['distance_km']} km, n={stats['points']})",
        fontsize=11,
        fontweight="bold",
    )
    axes[0].set_xlabel("Longitude (°E)")
    axes[0].set_ylabel("Latitude (°N)")
    axes[0].legend(fontsize=8, frameon=True, edgecolor="#e4e4e7")
    axes[0].grid(color="#e4e4e7", linewidth=0.8)
    axes[0].set_axisbelow(True)

    # Single-variable elevation series: monochrome charcoal with light neutral shading
    axes[1].fill_between(idx, alts, min(alts) - 2, color="#27272a", alpha=0.09)
    axes[1].plot(idx, alts, color="#18181b", linewidth=2.0)
    axes[1].set_title(
        f"Elevation Profile (+{stats['elevation_gain_m']} m / -{stats['elevation_loss_m']} m)",
        fontsize=11,
        fontweight="bold",
    )
    axes[1].set_xlabel("Track Point #")
    axes[1].set_ylabel("Altitude (m)")
    axes[1].xaxis.set_major_locator(MaxNLocator(integer=True))
    axes[1].grid(color="#e4e4e7", linewidth=0.8)
    axes[1].set_axisbelow(True)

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
