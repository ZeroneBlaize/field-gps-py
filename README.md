![field-gps-py social banner](docs/figures/social-preview.png)

# field-gps-py

Cross-platform field GPS logger and telemetry package (`pyproject.toml`, `src/field_gps/`) with **GPX 1.1**, **GeoJSON**, and **CSV** export, Haversine distance/elevation stats, desktop replay simulation, and a safe Kivy/Plyer Android wrapper.

![field-gps-py simulated loop and elevation profile](docs/figures/track.png)

*Planimetric loop uses latitude-corrected equal aspect ratio (`1 / cos(lat)`); color highlights only the Start/End marker while the single-variable elevation profile stays monochrome.*

Sample CLI outputs: [`docs/examples/track.gpx`](docs/examples/track.gpx) · [`docs/examples/track.geojson`](docs/examples/track.geojson) · [`docs/examples/track.csv`](docs/examples/track.csv)

## Key Features
- **Load real tracks (`--input`):** Parse and convert existing **GPX 1.1** (with DTD/XXE rejection), **GeoJSON** (`LineString` / `Point`), and **CSV** files right from the CLI (`field-gps --input hike.gpx --out-dir out --plot-out track.png --json`).
- **Zero-hardware desktop replay (`field-gps`):** Generates deterministic loop tracks, prints track stats (`18` pts, `3.2601 km`, `+37.19 m / -37.19 m` elevation gain/loss), and writes `track.gpx`, `track.geojson`, and `track.csv`.
- **Safe exports & validation:** Validates WGS84 latitude/longitude bounds and XML-escapes GPX metadata.
- **Kivy/Plyer Android wrapper:** Requests fine/coarse Android location permissions and guards desktop platforms against `NotImplementedError` crashes.

## Quickstart

```bash
pip install -e ".[dev]"
field-gps --points 18 --out-dir out --plot-out docs/figures/track.png --json

# Optional mobile UI:
pip install -e ".[mobile]"
python -c "from field_gps.mobile_app import build_app; build_app().run()"
```

## Verification

```bash
ruff check src tests
mypy src tests
pytest -v
```

## Docs & Contact
- [`SECURITY.md`](SECURITY.md) · [`CREDITS.md`](CREDITS.md) · [`AGENTS.md`](AGENTS.md) · [`CLAUDE.md`](CLAUDE.md)
- Contact: [zeroneblaize+github@gmail.com](mailto:zeroneblaize+github@gmail.com)
- License: MIT — see [`LICENSE`](LICENSE).
