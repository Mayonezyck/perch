"""Windows location consent and coarse fixes, scheduled on the GTK UI thread."""
from datetime import timedelta
import time

from gi.repository import GLib

from src.services.places import from_fix

UNAVAILABLE = "Windows location is unavailable. Choose a city or check Location in Windows Settings."


class Locator:
    def __init__(self, on_city, on_error, on_ready=None):
        self.on_city, self.on_error, self.on_ready = on_city, on_error, on_ready
        self.live = True
        self.op = self.timer = self.device = self.last = None

    def start(self, parent=""):
        try:
            # The request must start in the foreground, on the UI thread.
            from winrt.windows.devices.geolocation import Geolocator, GeolocationAccessStatus
            self.geolocator = Geolocator
            self.allowed = GeolocationAccessStatus.ALLOWED
            self._watch(Geolocator.request_access_async(), self._permission, 60)
        except Exception:
            self._fail(UNAVAILABLE)

    def _watch(self, operation, done, limit):
        self.op = operation
        until = time.monotonic() + limit

        def check():
            if not self.live:
                return False
            try:
                if int(operation.status) == 0 and time.monotonic() < until:
                    return True
                self.timer = None
                if int(operation.status) == 0:
                    self._fail("No location received. Choose a city or try again.")
                else:
                    self.op = None
                    done(operation.get_results())
            except Exception:
                self._fail(UNAVAILABLE)
            return False

        self.timer = GLib.timeout_add(180, check)

    def _permission(self, access):
        if access != self.allowed:
            self._fail("Windows did not grant location access. You can choose a city instead.")
            return
        if self.on_ready:
            self.on_ready()
        self.device = self.geolocator()
        self.device.desired_accuracy_in_meters = 5000
        self._fix()

    def _fix(self):
        self.timer = None
        if self.live:
            try:
                op = self.device.get_geoposition_async(timedelta(minutes=2), timedelta(seconds=15))
                self._watch(op, self._received, 15)
            except Exception:
                self._fail(UNAVAILABLE)
        return False

    def _received(self, position):
        coord = position.coordinate.point.position
        city = from_fix(coord.latitude, coord.longitude, self.last)
        if city != self.last:
            self.last = city
            self.on_city(city)
        if self.live:
            self.timer = GLib.timeout_add_seconds(180, self._fix)

    def _fail(self, message):
        if self.live:
            self.stop()
            self.on_error(message)

    def stop(self):
        self.live = False
        if self.timer:
            GLib.source_remove(self.timer)
            self.timer = None
        if self.op is not None:
            try:
                self.op.cancel()
            except Exception:
                pass
        self.op = self.device = self.last = None
