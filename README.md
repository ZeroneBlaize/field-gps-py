# GPS Python (Kivy + Plyer)

Cross-platform GPS coordinate viewer built with **Kivy** and **Plyer**.

## What Was Fixed
- **Desktop crash guard:** Disables the Start/Stop toggle and guards `start()`, `stop()`, `on_pause()`, and `on_resume()` when `plyer.gps` raises `NotImplementedError`.
- **Android runtime permission support:** Requests `ACCESS_FINE_LOCATION` and `ACCESS_COARSE_LOCATION` when running under Android.
- **State hygiene:** `on_resume()` only restarts GPS if tracking was already active before pause.
- **Headless testability:** Extracted pure formatting helpers and lazy Kivy imports so tests run cleanly in CI.

## Quickstart

```bash
pip install -r requirements.txt
python main.py
```

## Tests

```bash
pytest -v
```

## License

MIT — see [`LICENSE`](LICENSE).
