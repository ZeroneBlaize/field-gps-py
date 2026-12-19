"""
Cross-platform Kivy + Plyer GPS tracker demo with safe desktop guards,
Android runtime permission request, and testable formatting helpers.
"""

from __future__ import annotations

from typing import Any


def format_location_payload(payload: dict[str, Any]) -> str:
    """Format GPS keyword payload into deterministic human-readable lines."""
    if not payload:
        return "No location coordinates received yet"
    return "\n".join(f"{key}={value}" for key, value in sorted(payload.items()))


def format_status_payload(stype: str, status: str) -> str:
    """Format GPS provider status update cleanly."""
    return f"type={stype}\n{status}"


def request_android_location_permissions() -> bool:
    """Request fine/coarse location permissions on Android; no-op elsewhere."""
    try:
        from android.permissions import Permission, request_permissions  # type: ignore[import-not-found]
    except ImportError:
        return False
    request_permissions([Permission.ACCESS_FINE_LOCATION, Permission.ACCESS_COARSE_LOCATION])
    return True


KV_LAYOUT = """
BoxLayout:
    orientation: 'vertical'
    padding: '12dp'
    spacing: '8dp'

    Label:
        text: app.gps_location or 'Waiting for GPS fix...'
        halign: 'center'
        valign: 'middle'

    Label:
        text: app.gps_status
        halign: 'center'
        valign: 'middle'

    BoxLayout:
        size_hint_y: None
        height: '48dp'
        padding: '4dp'

        ToggleButton:
            id: toggle_gps
            text: 'Start' if self.state == 'normal' else 'Stop'
            disabled: not app.gps_supported
            on_state:
                app.start(1000, 0) if self.state == 'down' else app.stop()
"""


def build_app():
    """Lazily import Kivy/Plyer so helper functions remain importable in headless CI."""
    from kivy.app import App
    from kivy.clock import mainthread
    from kivy.lang import Builder
    from kivy.properties import BooleanProperty, StringProperty
    from plyer import gps

    class GpsTest(App):
        gps_location = StringProperty("")
        gps_status = StringProperty("Click Start to get GPS location updates")
        gps_supported = BooleanProperty(False)
        _tracking = False

        def build(self):
            request_android_location_permissions()
            try:
                gps.configure(on_location=self.on_location, on_status=self.on_status)
                self.gps_supported = True
            except NotImplementedError:
                self.gps_supported = False
                self.gps_status = "GPS is not implemented for this platform"
            return Builder.load_string(KV_LAYOUT)

        def start(self, min_time: int = 1000, min_distance: int = 0) -> None:
            if not self.gps_supported:
                self.gps_status = "GPS is not implemented for this platform"
                return
            try:
                gps.start(min_time, min_distance)
                self._tracking = True
                self.gps_status = "GPS tracking active"
            except NotImplementedError:
                self.gps_supported = False
                self._tracking = False
                self.gps_status = "GPS is not implemented for this platform"

        def stop(self) -> None:
            if not self.gps_supported or not self._tracking:
                return
            gps.stop()
            self._tracking = False
            self.gps_status = "GPS tracking stopped"

        @mainthread
        def on_location(self, **kwargs):
            self.gps_location = format_location_payload(kwargs)

        @mainthread
        def on_status(self, stype, status):
            self.gps_status = format_status_payload(stype, status)

        def on_pause(self):
            if self.gps_supported and self._tracking:
                gps.stop()
            return True

        def on_resume(self):
            if self.gps_supported and self._tracking:
                gps.start(1000, 0)

    return GpsTest()


if __name__ == "__main__":
    build_app().run()
