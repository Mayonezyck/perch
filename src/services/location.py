"""City accuracy only, through the desktop permission portal, on explicit opt-in."""

from gi.repository import Gio, GLib
import secrets

from src.services.places import from_fix

BUS = "org.freedesktop.portal.Desktop"
PATH = "/org/freedesktop/portal/desktop"
LOC = "org.freedesktop.portal.Location"
REQUEST = "org.freedesktop.portal.Request"
SESSION = "org.freedesktop.portal.Session"


class Locator:
    def __init__(self, on_city, on_error, on_ready=None):
        self.on_city = on_city
        self.on_error = on_error
        self.on_ready = on_ready
        self.granted = False
        self.handle = None
        self.pending = None
        self.ids = []
        self.wait = None
        self.live = True
        self.last = None
        self.settings = None
        self.hook = None

    def start(self, parent=""):
        try:
            source = Gio.SettingsSchemaSource.get_default()
            if source.lookup("org.gnome.system.location", True):
                self.settings = Gio.Settings.new("org.gnome.system.location")
                if not self.settings.get_boolean("enabled"):
                    return self.fail(
                        "Location is off in Settings → Privacy & Security. Choose a city or enable location and try again."
                    )
                self.hook = self.settings.connect("changed::enabled", self.enabled)
            self.bus = Gio.bus_get_sync(Gio.BusType.SESSION)
            token = "perch" + secrets.token_hex(9)
            opts = {
                "accuracy": GLib.Variant("u", 2),
                "distance-threshold": GLib.Variant("u", 4000),
                "time-threshold": GLib.Variant("u", 120),
                "session_handle_token": GLib.Variant("s", token),
            }
            self.handle = self.bus.call_sync(
                BUS,
                PATH,
                LOC,
                "CreateSession",
                GLib.Variant("(a{sv})", (opts,)),
                None,
                Gio.DBusCallFlags.NONE,
                3000,
                None,
            ).unpack()[0]
            for interface, member, path, fn in [
                (LOC, "LocationUpdated", PATH, self.update),
                (SESSION, "Closed", self.handle, self.closed),
                (REQUEST, "Response", None, self.respond),
            ]:
                self.ids.append(
                    self.bus.signal_subscribe(
                        BUS, interface, member, path, None, Gio.DBusSignalFlags.NONE, fn, None
                    )
                )
            options = {"handle_token": GLib.Variant("s", token)}
            self.pending = self.bus.call_sync(
                BUS,
                PATH,
                LOC,
                "Start",
                GLib.Variant("(osa{sv})", (self.handle, parent, options)),
                None,
                Gio.DBusCallFlags.NONE,
                3000,
                None,
            ).unpack()[0]
            self.wait = GLib.timeout_add_seconds(45, self.timeout)
        except GLib.Error:
            self.fail("Desktop location is unavailable. You can still choose a city.")

    def enabled(self, settings, key):
        if not settings.get_boolean(key):
            self.fail("Location was turned off. Choose a city to continue.")

    def timeout(self):
        self.wait = None
        if self.granted:
            self.fail("Ubuntu allowed access but returned no location. Pick a city below to start watching.")
        else:
            self.fail("Ubuntu didn’t respond to the location request. You can try again or choose a city.")
        return False

    def respond(self, conn, sender, path, interface, member, args, data):
        if self.live and path == self.pending:
            self.pending = None
            code = args.unpack()[0]
            if code == 1:
                self.fail("Location permission was declined. You can choose a city instead.")
            elif code != 0:
                self.fail("Ubuntu couldn’t start its location service. You can choose a city instead.")
            else:
                self.granted = True
                # The desktop can approve host apps silently. A fix is a separate signal.
                if self.last is None:
                    if self.wait:
                        GLib.source_remove(self.wait)
                    self.wait = GLib.timeout_add_seconds(15, self.timeout)
                    if self.on_ready:
                        self.on_ready()

    def closed(self, *args):
        self.handle = None
        self.fail("Location sharing stopped. Choose a city or reconnect.")

    def update(self, conn, sender, path, interface, member, args, data):
        handle, values = args.unpack()
        if not self.live or handle != self.handle:
            return
        if self.wait:
            GLib.source_remove(self.wait)
            self.wait = None
        lat, lon = values.get("Latitude"), values.get("Longitude")
        if lat is None or lon is None or not -90 <= lat <= 90 or not -180 <= lon <= 180:
            return self.fail("No valid city fix. Choose a city to continue.")
        city = from_fix(lat, lon, self.last)
        if city != self.last:
            self.last = city
            self.on_city(city)

    def fail(self, message):
        if not self.live:
            return
        self.stop()
        self.on_error(message)

    def stop(self):
        self.live = False
        if self.wait:
            GLib.source_remove(self.wait)
            self.wait = None
        if self.hook:
            self.settings.disconnect(self.hook)
            self.hook = None
        for ident in self.ids:
            self.bus.signal_unsubscribe(ident)
        self.ids.clear()
        for path, iface in ((self.pending, REQUEST), (self.handle, SESSION)):
            if path:
                self.bus.call(BUS, path, iface, "Close", None, None, Gio.DBusCallFlags.NONE, 2000, None, None)
        self.handle = self.pending = None
