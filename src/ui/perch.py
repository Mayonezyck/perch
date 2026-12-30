#!/usr/bin/python3
"""Perch — a small, transparent, always-on-top bird feeder."""

import sys

sys.dont_write_bytecode = True
import argparse, math, time, threading
from datetime import datetime
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("PangoCairo", "1.0")
from gi.repository import Gtk, Gdk, GLib, GdkPixbuf, Pango

from src import ASSETS
from src.common import life_count, SHELTER_GOAL
from src.rendering import art, atmosphere, scenes
from src.services import places, weather
from src.services.client import Client
from src.services.places import ROCHESTER
from src.simulation import habitats
from src.simulation.birds import BIRDS, FOODS, NOCTURNAL
from src.ui import hitarea

if sys.platform == "win32":
    from src.services.win_location import Locator
else:
    from src.services.location import Locator

PREVIEW = "Cardinalis cardinalis"
FOOD_HINTS = {
    "s": "Cardinals, chickadees and finches",
    "n": "Goldfinches, redpolls and siskins",
    "t": "Woodpeckers, wrens and nuthatches",
    "m": "Bluebirds, robins and wrens",
    "-": "Leave only the perch",
}


def pix(im):
    return GdkPixbuf.Pixbuf.new_from_bytes(
        GLib.Bytes.new(im.tobytes()), GdkPixbuf.Colorspace.RGB, True, 8, *im.size, 4 * im.width
    )


def sprite(k, width=60, winter=False):
    im = scenes.portrait(k, winter)
    return Gtk.Image.new_from_pixbuf(pix(art.at_size(im, width)))


def food_icon(code):
    im = art.tray(code, 3).crop((51, 33, 78, 52))
    return Gtk.Image.new_from_pixbuf(pix(art.at_size(im, 36)))


def style(w, classes):
    for name in classes.split():
        w.get_style_context().add_class(name)
    return w


def icon(name, size=16):
    im = Gtk.Image.new_from_icon_name(name + "-symbolic", Gtk.IconSize.BUTTON)
    im.set_pixel_size(size)
    return im


def row(gap=6, equal=False):
    return Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=gap, homogeneous=equal)


def col(gap=7):
    return Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=gap)


def put(box, child, expand=False):
    box.pack_start(child, expand, expand, 0)
    return child


def label(txt, css="", wrap=False, center=False):
    w = Gtk.Label(label=str(txt), xalign=0.5 if center else 0)
    if wrap:
        w.set_line_wrap(True)
        w.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
        w.set_max_width_chars(32)
        w.set_size_request(263, -1)
    else:
        w.set_ellipsize(Pango.EllipsizeMode.END)
    if center:
        w.set_justify(Gtk.Justification.CENTER)
    return style(w, css)


def btn(title, fn, css="", symbol=None, tip=None):
    w = style(Gtk.Button(), css)
    if symbol and title:
        b = row(7)
        b.set_halign(Gtk.Align.CENTER)
        put(b, icon(symbol))
        put(b, label(title))
        w.add(b)
    elif symbol:
        w.add(icon(symbol))
    elif isinstance(title, str):
        w.add(label(title, center=True))
    else:
        w.add(title)
    if tip:
        w.set_tooltip_text(tip)
    if isinstance(title, str):
        w.get_accessible().set_name(title or tip or "Close")
    w.connect("clicked", lambda *_: fn())
    return w


def lines(x, y):
    b = col(1)
    put(b, label(x))
    put(b, label(y, "small"))
    return b


def rule():
    return style(Gtk.Separator(), "rule")


def scroll(content, height=215):
    w = Gtk.ScrolledWindow()
    w.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    w.set_min_content_height(height)
    w.set_max_content_height(height)
    w.add(content)
    return w


def temp(c):
    return "%.0f°F" % (32 + c * 1.8)


def localtime(t, city):
    return datetime.fromtimestamp(t, city.tz).strftime("%I:%M %p").lstrip("0")


def conditions(d):
    w = d.get("weather") if d else None
    if not w:
        return "No weather data"
    cond = weather.kind(w)
    return f"{temp(w['c'])}  ·  {cond}" + (" (cached)" if d["weather_status"] == "cached" else "")


def transparent(win):
    win.set_decorated(False)
    win.set_resizable(False)
    win.set_keep_above(True)
    win.set_app_paintable(False)
    win.set_skip_taskbar_hint(True)
    win.set_skip_pager_hint(True)
    visual = win.get_screen().get_rgba_visual()
    if visual:
        win.set_visual(visual)
    win.set_position(Gtk.WindowPosition.NONE)
    win.set_type_hint(Gdk.WindowTypeHint.UTILITY)


def bounds(win=None):
    display = Gdk.Display.get_default()
    mon = (
        display.get_monitor_at_window(win.get_window())
        if win and win.get_window()
        else display.get_primary_monitor()
    )
    return (mon or display.get_monitor(0)).get_workarea()


def style_setup():
    css = Gtk.CssProvider()
    css.load_from_path(str(ASSETS / "style.css"))
    Gtk.StyleContext.add_provider_for_screen(
        Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
    )


class Perch:
    def __init__(self, port=None):
        self.client = Client(port)
        self.data = self.client.data
        self.mode = self.data.get("mode")
        self.city = None
        self.state = None
        self.desired = None
        self.previous_site = None
        self.list_filter = "All"
        self.locator = None
        self.busy = False
        self.generation = 0
        self.due = 0
        self.failure = ""
        self.notice = ""
        self.notice_until = 0
        self.tab = None
        self.here = None
        self.modal_key = None
        self.hover = False
        self.pressed = None
        self.drag = False
        self.frame = None
        self.last_frame = None
        self.last_effect = None
        self.preview_mode = "Shelter"
        self.current = None
        self.previous = None
        self.changed = 0
        self.size = int(self.data["size"])
        self.win = Gtk.Window(title="Perch")
        transparent(self.win)
        self.win.set_accept_focus(False)
        self.win.stick()
        self.win.set_icon(pix(art.at_size(art.bird(PREVIEW).crop((4, 4, 54, 54)), 96)))
        self.win.add_events(
            Gdk.EventMask.BUTTON_PRESS_MASK
            | Gdk.EventMask.BUTTON_RELEASE_MASK
            | Gdk.EventMask.POINTER_MOTION_MASK
            | Gdk.EventMask.ENTER_NOTIFY_MASK
            | Gdk.EventMask.LEAVE_NOTIFY_MASK
        )
        stack = col(0)
        self.win.add(stack)
        self.header = put(stack, Gtk.Box())
        self.header.set_size_request(-1, 36)
        self.bubble = label("", center=True)
        self.bubble.set_name("bubble")
        self.bubble.set_halign(Gtk.Align.CENTER)
        self.bubble.set_valign(Gtk.Align.CENTER)
        self.bubble.set_no_show_all(True)
        put(self.header, self.bubble, True)
        self.canvas = put(stack, Gtk.Image())
        self.win.connect("button-press-event", self.press)
        self.win.connect("button-release-event", self.release)
        self.win.connect("motion-notify-event", self.motion)
        self.win.connect("enter-notify-event", self.enter)
        self.win.connect("leave-notify-event", self.leave)
        self.win.connect("delete-event", lambda *_: self.quit())
        self.panel = Gtk.Window(title="Perch · Field notes")
        transparent(self.panel)
        self.panel.set_transient_for(self.win)
        self.panel.set_position(Gtk.WindowPosition.NONE)

        self.panel.connect("delete-event", lambda *_: self.hide())
        self.panel.connect("key-press-event", self.key)
        self.panel.connect("size-allocate", lambda *_: self.position_panel())
        if sys.platform == "win32":
            self.panel.connect("size-allocate", hitarea.round_panel)
        self.panel.connect("focus-out-event", self.unfocus)
        self.focus_hold = 0
        g = bounds()
        self.measure()
        x, y = self.data.get("point", [g.x + g.width - self.width - 34, g.y + g.height - self.height - 32])
        display = Gdk.Display.get_default()
        g = display.get_monitor_at_point(x + self.width // 2, y + self.height // 2).get_workarea()
        self.win.move(
            max(g.x, min(x, g.x + g.width - self.width)), max(g.y, min(y, g.y + g.height - self.height))
        )
        self.win.show_all()
        self.tick()
        GLib.timeout_add(125, self.tick)
        GLib.idle_add(self.boot)

    def measure(self):
        self.width = max(228, 96 * self.size)
        # The natural width of a long species name must never move the habitat.
        self.bubble.set_max_width_chars((self.width - 24) // 9)
        self.height = 60 * self.size + 36
        self.offset = (self.width - 96 * self.size) // 2
        self.win.set_size_request(self.width, self.height)
        self.win.resize(self.width, self.height)
        self.last_frame = None

    def boot(self):
        if self.mode == "follow" and self.data.get("location_version") == 2:
            self.follow()
        elif self.mode in ("manual", "offline") and self.data.get("city"):
            self.set_city(places.station(self.data["city"], self.data.get("grid")), self.mode)
        else:
            self.mode = None
            self.show("location")
        return False

    def position_panel(self):
        if not self.tab:
            return
        g = bounds(self.win)
        x, y = self.win.get_position()
        w, h = self.panel.get_size()
        w = max(w, 342)
        left = min(max(g.x, x + (self.width - w) // 2), g.x + g.width - w)
        y_top = y + 36 if self.mode is None or self.visitor() else y + 36 + 24 * self.size
        top = y_top - h + 6
        if top < g.y + 3:
            top = y + self.height - 6
        self.panel.move(left, min(max(top, g.y + 3), g.y + g.height - h - 2))

    def hide(self):
        if self.tab == "waiting" and self.city is None and self.locator:
            self.stop_location()
            self.mode = None
            self.data.pop("mode", None)
            self.data.pop("city", None)
            self.client.save()
        self.tab = None
        self.panel.hide()
        self.last_frame = None
        return True

    def unfocus(self, *_):
        if (
            self.tab
            and self.mode
            and self.tab not in ("waiting", "location")
            and time.monotonic() > self.focus_hold
        ):
            self.hide()
        return False

    def key(self, w, e):
        if e.keyval == Gdk.KEY_Escape:
            self.hide()
            return True
        return False

    def enter(self, w, e):
        self.hover = True
        w.get_window().set_cursor(Gdk.Cursor.new_from_name(w.get_display(), "pointer"))
        self.win.queue_draw()

    def leave(self, *_):
        self.hover = False
        self.win.queue_draw()

    def press(self, w, e):
        if e.button == 3:
            self.show("feeder" if self.city else "location")
        elif e.button == 1:
            self.pressed = (e.x_root, e.y_root, *w.get_position(), e.y)
            self.drag = False
        return True

    def motion(self, w, e):
        if not self.pressed:
            return
        x, y, a, b, _ = self.pressed
        dx, dy = round(e.x_root - x), round(e.y_root - y)
        if abs(dx) + abs(dy) > 5 or self.drag:
            if not self.drag:
                self.hide()
            self.drag = True
            scr = w.get_display().get_monitor_at_point(int(e.x_root), int(e.y_root)).get_workarea()
            w.move(
                max(scr.x - 14, min(a + dx, scr.x + scr.width - self.width + 14)),
                max(scr.y - 25, min(b + dy, scr.y + scr.height - self.height)),
            )

    def release(self, w, e):
        if not self.pressed or e.button != 1:
            return
        *_, yy = self.pressed
        self.pressed = None
        if self.drag:
            self.data["point"] = list(w.get_position())
            self.client.save()
            self.drag = False
        elif not self.city:
            self.show("location")
        elif (
            self.visitor()
            and yy < 36 + 44 * self.size
            and self.offset + 17 * self.size < e.x < self.offset + 85 * self.size
        ):
            self.record()
        elif self.tab:
            self.hide()
        else:
            self.show("feeder")
        return True

    def visitor(self):
        v = (self.state or {}).get("visit")
        return v if v and time.time() < v["until"] else None

    def record(self):
        v = self.visitor()
        if not v:
            return
        status = self.client.log(self.state, self.mode)
        if status == "Already logged":
            self.detail(v["key"])
            return
        if status == "Shelter unlocked":
            self.toast(f"{SHELTER_GOAL} species  ·  Shelter unlocked", 6)
            self.due = 0
        else:
            if status == "New species":
                status = "New"
            self.toast(status + "  ·  " + BIRDS[v["key"]].name, 3.4)
        if self.tab in ("journal", "feeder", "cities", "local"):
            self.show(self.tab, focus=False)

    def toast(self, msg, delay=3):
        self.notice = msg
        self.notice_until = time.monotonic() + delay
        self.win.queue_draw()

    def caption(self):
        if self.tab:
            return ""
        if time.monotonic() < self.notice_until:
            return self.notice
        if self.hover and not self.tab:
            if self.visitor():
                v = self.visitor()
                logged = any(r["id"] == v["id"] for r in self.data["journal"][-3:])
                return ("✓  " if logged else "Log  ·  ") + BIRDS[v["key"]].name
            if not self.city:
                return "Choose a location"
            return "Practice  ·  Offline" if self.mode == "offline" else self.status()
        return ""

    def tick(self):
        now = time.monotonic()
        if self.city and not self.busy and time.time() >= self.due:
            self.request()
        v = self.visitor()
        preview = self.mode is None and not self.city and self.tab in ("location", "choose", "waiting")
        species = v["key"] if v else (PREVIEW if preview else None)
        site = (self.state or {}).get("habitat", "yard" if preview or not self.city else None)
        if site != self.previous_site:
            self.current = self.previous = None
            self.previous_site = site
        if species != self.current:
            self.previous = self.current
            self.current = species
            self.changed = now
            if self.tab == "feeder" and not species and (self.state or {}).get("visit"):
                self.show("feeder", focus=False)
        dt = now - self.changed
        pose = "still"
        dx = dy = 0
        if species:
            if dt < 0.52 and not preview:
                pose = "up" if int(dt * 10) % 2 else "down"
                dx, dy = -int(55 * (1 - dt / 0.52) ** 2), -int(25 * (1 - dt / 0.52))
            elif BIRDS[species].look == "hummer" and site == "yard":
                pose = "hover1" if int(now * 8) % 2 else "hover2"
                dx = round(5 * math.sin(3 * dt))
                dy = -10 + round(2 * math.sin(4 * dt))
            elif dt % 4.7 < 0.17:
                pose = "blink"
            elif v and v["feeding"] and 1.3 < dt % 3.8 < 1.72:
                pose = "peck"
            elif 3 < dt % 6.8 < 3.95:
                pose = "look"
            elif 2.2 < dt % 3.31 < 2.55:
                pose = "flick"
        elif self.previous and dt < 0.54 and self.mode and self.city:
            species = self.previous
            pose = "up" if int(dt * 10) % 2 else "down"
            dx, dy = int(65 * (dt / 0.54) ** 1.6), -int(30 * dt / 0.54)
        st = self.state or {}
        sky = st.get("sky", {}) if site and self.data.get("effects", True) else {}
        covered = st.get("shelter", {}).get("active", False) and site in atmosphere.LAND
        snow = sky.get("effect") in ("snow", "mix")
        cold = st.get("month") in [10, 11, 12, 1, 2, 3] and self.city and self.city.lat > 0
        feeder_key = (
            species,
            st.get("food", "s"),
            math.ceil(st.get("servings", 24) / 8),
            pose,
            bool(cold),
            "snow" if snow else "normal",
            dx,
            dy,
            self.size,
            covered,
        )
        if site == "yard":
            key = feeder_key
        else:
            if site in ("pond", "shore", "sea"):
                # Swimmers glide on the surface. Do not reuse the songbird flight path.
                dy = 0
                enter_t = 1.35
                if species and self.current and dt < enter_t:
                    dx = -round(77 * (1 - dt / enter_t) ** 2)
                elif species and not self.current:
                    dx = round(78 * (dt / 0.54) ** 2)
                else:
                    dx = 0
            if site is None:
                species = None
            phase = int(now * (8 if species else 3)) % 64 if site and (species or site != "woods") else 0
            if site == "field" and not species:
                phase = round(phase / 8) * 8 % 64
            key = (site, species, phase, pose, bool(cold), snow, dx, dy, self.size, covered)
        if key != self.last_frame:
            self.last_frame = key
            base = art.scene(*key) if site == "yard" else scenes.render(*key)
            self.base = atmosphere.structure(base, covered, snow)
            # Rain, fog, stars and leaves must never intercept desktop clicks.
            hitarea.apply(self.win, self.base, self.offset, 36)
            self.last_effect = None
        tick = atmosphere.step(sky, now)
        if self.last_effect != (sky, tick):
            self.last_effect = (sky, tick)
            self.frame = pix(atmosphere.render(self.base, site, sky, tick, covered))
            self.canvas.set_from_pixbuf(self.frame)
        if self.tab == "weather":
            self.animate_preview(now)
        text = self.caption()
        if text != self.bubble.get_text():
            self.bubble.set_text(text)
            self.bubble.set_tooltip_text(text or None)
            self.bubble.set_visible(bool(text))
        if self.notice and now >= self.notice_until:
            self.notice = ""
            self.win.queue_draw()
        if self.tab == "feeder" and getattr(self, "clock", None) and self.city:
            if self.clock.get_text() != self.sky():
                self.clock.set_text(self.sky())
            if self.line.get_text() != self.status():
                self.line.set_text(self.status())
        return True

    def set_city(self, city, mode):
        if mode != "follow":
            self.stop_location()
        self.generation += 1
        self.busy = False
        self.state = None
        self.city = city
        self.mode = mode
        self.desired = self.data.get("spots", {}).get(self.spot_id())
        # Only an explicit manual map selection is restored from its grid.
        self.data.pop("grid", None)
        if mode == "manual" and city.grid:
            self.data["grid"] = list(city.grid)
        if mode == "follow":
            self.data["location_version"] = 2
        self.failure = ""
        self.data.update(city=city.id, mode=mode)
        self.client.save()
        self.hide()
        self.toast("Practice  ·  Offline" if mode == "offline" else city.label + "  ·  Watching", 4)
        self.request()

    def stop_location(self):
        if self.locator:
            self.locator.stop()
            self.locator = None

    def follow(self):
        self.stop_location()
        self.generation += 1
        self.busy = False
        self.city = None
        self.state = None
        self.show("waiting")
        self.locator = Locator(lambda c: self.set_city(c, "follow"), self.location_error, self.location_ready)
        window = self.panel.get_window()
        parent = f"x11:{window.get_xid():x}" if hasattr(window, "get_xid") else ""
        self.locator.start(parent)

    def location_ready(self):
        if self.tab == "waiting":
            self.location_status.set_text(
                "Access granted. Waiting up to 15 seconds for your device to return a city. "
                "You can choose a city instead."
            )

    def city_choices(self, sheet):
        def use_suggested():
            self.set_city(places.cities()[ROCHESTER], "manual")

        put(sheet, btn("Use Rochester, NY", use_suggested, "secondary", "mark-location"))
        put(sheet, btn("Choose another city", lambda: self.show("choose"), "slim"))

    def location_error(self, msg):
        self.stop_location()
        self.generation += 1
        self.city = None
        self.state = None
        self.mode = None
        self.data.pop("mode", None)
        self.data.pop("city", None)
        self.data.pop("grid", None)
        self.client.save()
        self.show("location", message=msg)

    def spot_id(self):
        return ("practice:" if self.mode == "offline" else "live:") + str(self.city.id)

    def switch(self, site):
        if not self.state or site not in self.state["habitats"]:
            return
        if site == self.state["habitat"]:
            self.show("feeder")
            return
        self.desired = site
        self.generation += 1
        self.state = None
        self.current = None
        self.previous = None
        self.hide()
        self.toast(habitats.NAMES[site] + "  ·  " + self.city.label, 3)
        self.request()

    def request(self, offer=None):
        if not self.city:
            return
        if offer is not None:
            self.generation += 1
        token = self.generation
        city = self.city
        offline = self.mode == "offline"
        wanted = self.desired
        self.busy = True

        def work():
            try:
                received = self.client.poll(city, offline, offer, wanted)
            except Exception:
                received = None
            GLib.idle_add(self.receive, token, received, offer)

        threading.Thread(target=work, daemon=True).start()

    def receive(self, token, result, offer):
        if token != self.generation:
            return False
        self.busy = False
        previous = self.state
        self.state = result
        if result and result.get("habitat"):
            self.desired = result["habitat"]
            if self.data.setdefault("spots", {}).get(self.spot_id()) != self.desired:
                self.data["spots"][self.spot_id()] = self.desired
                self.client.save()
        self.failure = "" if result else "Server unavailable"
        self.due = time.time() + (result["poll"] if result else 20)
        if offer is not None:
            self.toast(
                "Tray cleared" if offer == "-" else "Filled  ·  " + FOODS[offer]
            ) if result else self.toast("Could not change food")
        elif result and result["status"] in ("no_habitat", "map_offline") and not previous:
            self.toast(self.status(), 6)
        elif result and result["status"] == "no_records" and not previous:
            self.toast("No matching species here", 5)
        elif result and result["status"] == "night" and not previous:
            self.toast(self.status(), 6)
        elif (
            result
            and result["status"] == "visiting"
            and not self.entries(True)
            and not (previous or {}).get("visit")
        ):
            self.toast("Click the bird to log it", 4)
        if self.tab == "local" and any(
            (previous or {}).get(k) != (result or {}).get(k) for k in ("local", "month", "habitat", "records")
        ):
            self.show("local", focus=False)
        if self.tab == "weather" and any(
            (previous or {}).get(k) != (result or {}).get(k)
            for k in ("weather", "weather_status", "shelter", "habitat", "sunrise")
        ):
            self.show("weather", focus=False)
        if self.tab == "feeder" and (
            not result
            or any(
                (previous or {}).get(k) != (result or {}).get(k)
                for k in (
                    "status",
                    "visit",
                    "food",
                    "servings",
                    "weather_status",
                    "shelter",
                    "records",
                    "eligible",
                    "habitat",
                    "habitats",
                    "map_status",
                )
            )
        ):
            self.show("feeder", focus=False)
        return False

    def status(self):
        s = self.state
        if not s:
            return self.failure or "Checking local conditions…"
        status = s["status"]
        if self.visitor():
            v = s["visit"]
            return BIRDS[v["key"]].name
        if status == "night":
            return "Roosting" + (
                "  ·  Sunrise " + localtime(s["rise"], self.city) if s["rise"] else "  ·  Polar night"
            )
        if status == "quiet":
            return "Settling  ·  " + str(max(0, int(s["quiet"] - time.time()))) + "s"
        return {
            "no_habitat": "No mapped habitat nearby",
            "map_offline": "Habitat map unavailable",
            "no_records": "No matching birds this month",
            "unavailable": "Waiting for bird data",
            "storm": "Too rough for visits",
            "empty": "Empty tray",
        }.get(
            status,
            (
                "Under cover"
                if s.get("shelter", {}).get("active")
                else "Night watch"
                if s.get("night")
                else "Watching"
            )
            + "  ·  "
            + habitats.NAMES.get(s.get("habitat"), self.city.label),
        )

    def sky(self):
        if self.mode == "offline":
            return "Practice  ·  Morning  ·  Offline"
        return localtime(time.time(), self.city) + "  ·  " + conditions(self.state)

    def show(self, tab, focus=True, message=""):
        if tab != "waiting" and self.tab == "waiting" and self.city is None and self.locator:
            self.stop_location()
        self.tab = tab
        old = self.panel.get_child()
        if old:
            self.panel.remove(old)
        pad = col(0)
        pad.set_margin_start(12)
        pad.set_margin_end(12)
        pad.set_margin_top(11)
        pad.set_margin_bottom(14)
        sheet = put(pad, col(11))
        sheet.set_name("sheet")
        sheet.set_size_request(316, -1)
        self.panel.add(pad)
        head = put(sheet, row(5))
        if tab in ("location", "waiting", "choose"):
            put(head, sprite(PREVIEW, 35))
            put(head, label("PERCH", "brand"), True)
            if self.city and tab == "location":
                put(head, btn("Back", lambda: self.show("settings"), "slim"))
            put(head, btn("", self.hide, "close", "window-close", "Dismiss"))
        else:
            pin = row(5)
            put(pin, icon("mark-location", 16))
            put(pin, label(self.city.label if self.city else "Select a city", "subtitle"), True)
            put(pin, icon("pan-down", 12))
            put(head, btn(pin, lambda: self.show("location"), "slim", tip="Change location"), True)
            put(head, btn("", lambda: self.show("settings"), "slim", "emblem-system", "Settings"))
            put(head, btn("", self.hide, "close", "window-close", "Dismiss"))
            if tab not in ("settings", "detail", "food", "habitats", "weather", "local"):
                tabs = put(sheet, style(row(0, True), "tabs"))
                for k, name in [("feeder", "Watch"), ("journal", "Life list"), ("cities", "Cities")]:
                    put(
                        tabs,
                        btn(name, lambda k=k: self.navigate(k), "tab" + (" selected" if tab == k else "")),
                        True,
                    )
        self.clock = None
        if tab == "location":
            put(sheet, label("Allow city-level access?", "title", True))
            put(
                sheet,
                label(
                    "Perch can follow you while open. It sends a coarse map location to OpenStreetMap, iNaturalist and Open-Meteo. Pick a city to share its center instead.",
                    "body",
                    True,
                ),
            )
            if message:
                put(sheet, label(message, "warning", True))
            put(
                sheet,
                btn(
                    "Retry location" if message else "Allow while using Perch",
                    self.follow,
                    "primary",
                    "find-location",
                ),
            )
            self.city_choices(sheet)
            put(sheet, rule())
            foot = put(sheet, row(2))
            put(
                foot,
                btn("Practice offline", lambda: self.set_city(places.cities()[ROCHESTER], "offline"), "slim"),
                True,
            )
            put(foot, btn("Quit", self.quit, "slim"))
        elif tab == "waiting":
            put(sheet, label("Finding your city…", "subtitle"))
            self.location_status = put(
                sheet,
                label(
                    "Requesting approximate location from your device. Your desktop may approve it without a second prompt.",
                    "body",
                    True,
                ),
            )
            spin = put(sheet, Gtk.Spinner())
            spin.start()
            self.city_choices(sheet)
            put(sheet, btn("Cancel", lambda: self.location_error(""), "secondary"))
        elif tab == "choose":
            self.choose(sheet)
        elif tab == "settings":
            self.settings(sheet)
        elif tab == "feeder":
            self.feeder(sheet)
        elif tab == "local":
            self.local_list(sheet)
        elif tab == "weather":
            self.weather_page(sheet)
        elif tab == "habitats":
            self.habitat_picker(sheet)
        elif tab == "food":
            self.food(sheet)
        elif tab == "journal":
            self.journal(sheet)
        elif tab == "cities":
            self.city_list(sheet)
        elif tab == "detail":
            self.profile(sheet)
        self.panel.resize(1, 1)
        self.panel.show_all()
        self.position_panel()
        self.focus_hold = time.monotonic() + 0.35
        if focus:
            self.panel.present()
            if tab == "choose":
                self.searchbar.grab_focus()
            else:
                self.panel.set_focus(None)
        self.win.queue_draw()

    def navigate(self, tab):
        self.here = None
        self.show(tab)

    def choose(self, sheet):
        put(sheet, label("Choose a city", "title"))
        put(
            sheet,
            label(
                "Search the atlas, or enter latitude, longitude. Coordinates snap to a 0.05° grid before lookup.",
                "body",
                True,
            ),
        )
        entry = self.searchbar = put(sheet, Gtk.Entry())
        entry.set_placeholder_text("City or coordinates")
        entry.set_icon_from_icon_name(Gtk.EntryIconPosition.PRIMARY, "edit-find-symbolic")
        box = put(sheet, col(1))

        def refresh(*_):
            for w in box.get_children():
                w.destroy()
            value = entry.get_text().strip()
            if value:
                matches = places.search(value)
            else:
                ids = ([self.city.id] if self.city else []) + [
                    r["city"] for r in reversed(self.data["journal"])
                ]
                matches = [
                    places.cities()[i]
                    for i in list(dict.fromkeys(ids + [ROCHESTER]))[:4]
                    if i in places.cities()
                ]
            if not matches:
                put(box, label("No result. Try a larger nearby city.", "hint", True))
            for c in matches:
                info = row()
                put(info, icon("mark-location", 16))
                put(
                    info,
                    label(c.label if not c.grid or c.id < 0 else f"{c.label} · {c.lat:g}, {c.lon:g}"),
                    True,
                )
                put(info, label(localtime(time.time(), c), "small"))
                put(box, btn(info, lambda c=c: self.set_city(c, "manual"), "row"))
            box.show_all()

        entry.connect("changed", refresh)
        entry.connect(
            "activate",
            lambda *_: (
                box.get_children()[0].clicked()
                if len(box.get_children()) == 1
                and isinstance(box.get_children()[0], Gtk.Button)
                and entry.get_text()
                else None
            ),
        )
        refresh()
        put(sheet, rule())
        put(sheet, btn("Back", lambda: self.show("location"), "slim"))

    def settings(self, sheet):
        put(sheet, label("Perch", "title"))
        put(
            sheet,
            label(
                "Click a bird before it leaves to log it. Drag the scene to move it. Right-click to open controls.",
                "body",
                True,
            ),
        )
        put(sheet, label("Widget size", "accent"))
        choices = put(sheet, style(row(0, True), "tabs"))
        for z, title in [(1, "Tiny"), (2, "Small"), (3, "Large")]:
            put(
                choices,
                btn(title, lambda z=z: self.resize(z), "tab" + (" selected" if self.size == z else "")),
                True,
            )
        put(
            sheet,
            label(
                {
                    "follow": "Following device location",
                    "manual": "Watching a chosen city",
                    "offline": "Offline practice",
                }[self.mode],
                "accent",
            ),
        )
        put(sheet, btn("Change location", lambda: self.show("location"), "secondary", "mark-location"))
        if self.mode != "offline":
            put(
                sheet,
                btn(
                    "Stop sharing and go offline",
                    lambda: self.set_city(places.cities()[ROCHESTER], "offline"),
                    "slim",
                ),
            )
        put(sheet, rule())
        foot = put(sheet, row(6, True))
        put(foot, btn("Back", lambda: self.show("feeder"), "slim"), True)
        put(foot, btn("Quit Perch", self.quit, "slim", "application-exit"), True)

    def resize(self, z):
        x, y = self.win.get_position()
        x += self.width // 2
        y += self.height
        self.data["size"] = self.size = z
        self.measure()
        g = bounds(self.win)
        x = max(g.x, min(x - self.width // 2, g.x + g.width - self.width))
        y = max(g.y, min(y - self.height, g.y + g.height - self.height))
        self.win.move(x, y)
        self.data["point"] = [x, y]
        self.client.save()
        self.tick()
        self.show("settings")

    def feeder(self, sheet):
        s = self.state or {}
        block = put(sheet, style(col(3), "subcard"))
        self.line = put(block, label(self.status(), "subtitle", True))
        details = row(3)
        self.clock = put(details, label(self.sky(), "hint"), True)
        put(details, icon("go-next", 13))
        put(block, btn(details, lambda: self.show("weather"), "weatherlink", tip="Weather and shelter"))
        if self.visitor():
            v = self.visitor()
            done = any(r["id"] == v["id"] for r in self.data["journal"][-3:])
            put(block, btn("View entry" if done else "Log sighting", self.record, "primary"))
        if not s:
            put(
                sheet,
                label(
                    "Checking nearby records and daylight."
                    if not self.failure
                    else "The local encounter server did not respond.",
                    "hint",
                    True,
                ),
            )
            if self.failure:
                put(sheet, btn("Retry", self.request, "secondary"))
            return
        site = s["habitat"]
        number = len(s["habitats"])
        chooser = row(9)
        put(chooser, Gtk.Image.new_from_pixbuf(pix(scenes.miniature(site))))
        put(
            chooser,
            lines(
                habitats.NAMES.get(site, "Habitats"),
                f"{number} nearby  ·  Change habitat" if number else "Check map coverage",
            ),
            True,
        )
        put(chooser, icon("go-next", 14))
        put(sheet, btn(chooser, lambda: self.show("habitats"), "secondary", tip="Change habitat"))
        if site == "yard":
            f = s["food"]
            foodrow = row(10)
            put(foodrow, food_icon(f))
            txt = str(s["servings"]) + " of 24 portions" if f != "-" else "Choose food"
            put(foodrow, lines(FOODS[f], txt), True)
            put(foodrow, icon("go-next", 14))
            put(sheet, btn(foodrow, lambda: self.show("food"), "secondary", tip="Manage food"))
        elif not site:
            put(sheet, label("Choose a different location or wait for map coverage.", "hint", True))
            put(sheet, btn("Change location", lambda: self.show("location"), "slim"))
        if site and not self.entries(True):
            put(
                sheet,
                label("Click a bird to log it. Drag the scene to move it.", "hint", True),
            )
        put(sheet, rule())
        source = {
            "current": "iNaturalist",
            "cached": "iNaturalist · saved",
            "snapshot": "Rochester snapshot",
            "unavailable": "No local records",
        }[s["records"]]
        if site and s.get("local"):
            link = row(5)
            put(link, label(f"Local birds  ·  {s['eligible']} species", "accent"), True)
            put(link, icon("go-next", 14))
            put(sheet, btn(link, lambda: self.filter_local("All"), "weatherlink", tip="Local birds"))
            put(sheet, label("30 km  ·  " + source, "small", True))
        else:
            put(sheet, label(f"{s['eligible']} species  ·  30 km  ·  " + source, "small", True))
        if self.mode != "offline":
            put(sheet, label("Open-Meteo  ·  GeoNames  ·  © OpenStreetMap contributors", "small", True))

    def filter_local(self, which):
        self.list_filter = which
        self.show("local")

    def local_list(self, sheet):
        import calendar

        st = self.state or {}
        counts = st.get("local", {})
        head = put(sheet, row())
        put(head, label("Local birds", "title"), True)
        put(head, btn("Back to watch", lambda: self.show("feeder"), "slim"))
        if not counts:
            put(sheet, label("Waiting for local records.", "hint", True))
            return
        here = habitats.NAMES[st["habitat"]]
        put(sheet, label(f"{here}  ·  {calendar.month_name[st['month']]}  ·  30 km", "hint"))
        seen = {r["key"] for r in self.entries(True)}
        keys = sorted(counts, key=lambda k: (-counts[k], BIRDS[k].name))
        new = [k for k in keys if k not in seen]
        logged = [k for k in keys if k in seen]
        options = {"All": keys, "New": new, "Logged": logged}
        tabs = put(sheet, style(row(0, True), "tabs"))
        for name, group in options.items():
            put(
                tabs,
                btn(
                    f"{name} {len(group)}",
                    lambda n=name: self.filter_local(n),
                    "tab" + (" selected" if name == self.list_filter else ""),
                ),
                True,
            )
        rows = options[self.list_filter]
        if rows:
            book = col(6)
            for key in rows:
                line = put(book, row(7))
                bird = BIRDS[key]
                put(line, sprite(key, 50, self.city.lat > 0 and st["month"] in (10, 11, 12, 1, 2, 3)))
                n = counts[key]
                desc = f"{n:,} report" + ("s" if n != 1 else "") + ("  ·  Night" if key in NOCTURNAL else "")
                if here == habitats.NAMES["yard"] and bird.diet:
                    desc += "  ·  " + dict(s="Sunflower", n="Nyjer", t="Suet", m="Mealworms")[bird.diet[0]]
                info = put(line, lines(bird.name, desc), True)
                info.set_tooltip_text(bird.name + " · " + key)
                if key in seen:
                    put(line, icon("object-select", 15))
            put(sheet, scroll(book, min(242, 53 * len(rows))))
        else:
            put(
                sheet,
                label(
                    "All local species logged."
                    if self.list_filter == "New"
                    else "No matches in your list yet.",
                    "hint",
                    True,
                ),
            )
        who = "Practice list" if self.mode == "offline" else "Life list"
        total = str(len(seen)) if self.mode == "offline" else f"{len(seen)} of {len(BIRDS)}"
        put(sheet, label(f"{who}  ·  {total} species", "accent"))
        source = {
            "cached": "Saved iNaturalist reports",
            "current": "iNaturalist reports",
            "snapshot": "Rochester sample",
        }.get(st["records"], "Local records")
        put(
            sheet,
            label(
                f"{source} for this month across years. Only birds you log on the widget count.",
                "small",
                True,
            ),
        )

    def animate_preview(self, now):
        # The panel sampler never touches the watch, its timers or the life list.
        mode = self.preview_mode
        roof = mode == "Shelter"
        site = (self.state or {}).get("habitat") or "yard"
        if roof and site not in atmosphere.LAND:
            site = "yard"
        t = int(now * 8) % 64
        sky = dict(
            light="day",
            effect={"Shelter": "storm", "Snow": "snow", "Rain": "rain", "Fog": "fog", "Wind": "dry"}[mode],
            cover=3 if mode in ("Shelter", "Rain", "Snow") else 0,
            level=3 if roof else 2,
            wind=2 if mode == "Wind" else 0,
            drift=-1 if mode == "Snow" else 2,
        )
        k = {
            "yard": PREVIEW,
            "woods": "Bubo virginianus",
            "pond": "Cygnus olor",
            "shore": "Ardea herodias",
            "sea": "Larus delawarensis",
            "field": "Sturnella neglecta",
        }[site]
        snow = mode == "Snow"
        pose = "blink" if t == 33 else "look" if 12 <= t < 20 else "still"
        if site == "yard":
            base = art.scene(k, pose=pose, season="snow" if snow else "normal", covered=roof)
        else:
            base = scenes.render(site, k, t, pose, False, snow, 0, 0, 2, roof)
        frame = atmosphere.render(atmosphere.structure(base, roof, snow), site, sky, t, roof)
        self.demo.set_from_pixbuf(pix(frame))

    def choose_preview(self, mode):
        self.preview_mode = mode
        for name, button in self.preview_buttons.items():
            context = button.get_style_context()
            (context.add_class if name == mode else context.remove_class)("selected")
        self.animate_preview(time.monotonic())

    def toggle_effects(self, button, *_):
        self.data["effects"] = button.get_active()
        self.client.save()

    def roof_label(self):
        n = life_count(self.data["journal"])
        if n < SHELTER_GOAL:
            return f"Shelter  ·  {n} of {SHELTER_GOAL} species"
        if (self.state or {}).get("shelter", {}).get("active"):
            return "Shelter in use"
        return "Shelter unlocked"

    def weather_page(self, sheet):
        st = self.state or {}
        w = st.get("weather")
        head = put(sheet, row())
        put(head, label("Weather", "title"), True)
        put(head, btn("Back to watch", lambda: self.show("feeder"), "slim"))
        block = put(sheet, style(col(4), "subcard"))
        if w:
            put(block, label(conditions(st), "subtitle"))
            direction = w.get("direction")
            compass = (
                "N NE E SE S SW W NW".split()[int((direction + 22.5) / 45) % 8]
                if direction is not None and w["wind"]
                else ""
            )
            wind = f"Wind {w['wind'] / 1.609344:.0f} mph {compass}".strip()
            if w.get("gust") is not None:
                wind += f"  ·  Gusts {w['gust'] / 1.609344:.0f} mph"
            put(block, label(wind, "hint", True))
            amount = (
                f"{w['snow']:.2f} cm snow" if w.get("snow") and not w.get("liquid") else f"{w['rain']:.2f} mm"
            )
            put(block, label(f"{w['clouds']}% clouds  ·  {amount} in 15 min", "hint", True))
            rise, setting = st.get("sunrise"), st.get("sunset")
            if rise and setting and setting - rise <= 86400:
                put(
                    block,
                    label(
                        "Sunrise "
                        + localtime(rise, self.city)
                        + "  ·  Sunset "
                        + localtime(setting, self.city),
                        "hint",
                        True,
                    ),
                )
            put(block, label("Open-Meteo  ·  " + localtime(w["time"], self.city) + " local time", "small"))
        else:
            put(
                block,
                label(
                    "Practice uses a fixed morning without live weather."
                    if self.mode == "offline"
                    else "Weather is unavailable. Perch estimates daylight from your location."
                    if st
                    else "Waiting for local conditions…",
                    "body",
                    True,
                ),
            )
        toggle = put(sheet, row())
        put(toggle, label("Show weather on widget", "accent"), True)
        sw = put(toggle, Gtk.Switch())
        sw.set_active(self.data.get("effects", True))
        sw.set_tooltip_text("Weather still affects visits when hidden")
        sw.get_accessible().set_name("Weather effects")
        sw.connect("notify::active", self.toggle_effects)
        put(sheet, rule())
        header = put(sheet, row())
        put(header, label(self.roof_label(), "accent"), True)
        put(header, label("Preview only", "small"))
        self.demo = put(sheet, Gtk.Image())
        modes = put(sheet, style(row(0), "tabs"))
        self.preview_buttons = {}
        for name in ("Shelter", "Rain", "Snow", "Fog", "Wind"):
            self.preview_buttons[name] = put(
                modes, btn(name, lambda n=name: self.choose_preview(n), "tab"), True
            )
        self.choose_preview(self.preview_mode)
        unlocked = life_count(self.data["journal"]) >= SHELTER_GOAL
        help_text = (
            "Your roof opens in rain, snow and strong wind. Birds may take shelter even when the tray is empty."
            if unlocked
            else f"Log {SHELTER_GOAL} different species on live watches. A roof will draw birds to backyards and woods in rough weather."
        )
        if unlocked:
            help_text += " It works in backyards and woods."
        put(sheet, label(help_text, "hint", True))

    def habitat_picker(self, sheet):
        s = self.state or {}
        put(sheet, label("Nearby habitats", "title"))
        put(sheet, label("Within 30 km of " + self.city.label + ". One watch at a time.", "hint", True))
        options = s.get("habitats", {})
        box = put(sheet, col(3))
        for key, name in habitats.NAMES.items():
            if key == "sea" and key not in options:
                continue
            active = key == s.get("habitat")
            item = row(7)
            put(item, Gtk.Image.new_from_pixbuf(pix(scenes.miniature(key))))
            count = options.get(key)
            subtitle = (
                (str(count) + " species this month")
                if count is not None
                else (
                    "Map unavailable"
                    if s.get("map_status") == "unavailable"
                    else "No mapped "
                    + {
                        "yard": "homes",
                        "pond": "still water",
                        "woods": "woods",
                        "shore": "coast or beach",
                        "field": "grassland or scrub",
                    }[key]
                )
            )
            put(item, lines(name, subtitle), True)
            if active:
                put(item, icon("object-select", 16))
            elif count is not None:
                put(item, icon("go-next", 14))
            else:
                put(item, icon("changes-prevent", 13))
            choice = put(
                box,
                btn(
                    item,
                    lambda k=key: self.switch(k),
                    "row" + (" chosen" if active else ""),
                    tip=habitats.EVIDENCE[key],
                ),
            )
            choice.set_sensitive(count is not None)
            if count is None:
                choice.set_opacity(0.58)
        put(sheet, rule())
        status = {
            "current": "Map checked",
            "cached": "Saved map",
            "snapshot": "Rochester map sample",
            "unavailable": "Map offline · local atlas only",
        }.get(s.get("map_status"), "Waiting for map")
        put(sheet, label(status + "  ·  © OpenStreetMap contributors", "small", True))
        put(sheet, btn("Back to watch", lambda: self.show("feeder"), "secondary"))

    def food(self, sheet):
        s = self.state or {}
        if not s:
            put(sheet, label("Waiting for station data."))
            put(sheet, btn("Back", lambda: self.show("feeder"), "secondary"))
            return
        put(sheet, label("Fill the tray", "title"))
        put(
            sheet,
            label(
                "Each food slightly favors certain visitors. A refill lasts a day or 24 feedings.",
                "hint",
                True,
            ),
        )
        foods = put(sheet, col(1))
        for code, title in FOODS.items():
            chosen = code == s["food"]
            inner = row(7)
            put(inner, food_icon(code))
            put(inner, lines(title, FOOD_HINTS[code]), True)
            if chosen and code != "-":
                put(inner, label("Refill", "small"))
            put(foods, btn(inner, lambda code=code: self.offer(code), "row" + (" chosen" if chosen else "")))
        put(sheet, label("Changing or refilling the tray scares birds away for 90 seconds.", "hint", True))
        put(sheet, btn("Back to watch", lambda: self.show("feeder"), "secondary"))

    def offer(self, code):
        if not self.state or self.state["habitat"] != "yard" or code == self.state["food"] == "-":
            return
        self.request(code)
        self.hide()

    def entries(self, everywhere=False):
        return [
            r
            for r in reversed(self.data["journal"])
            if (self.mode == "offline") == (r["mode"] == "offline")
            and (everywhere or not self.here or r["city"] == self.here)
        ]

    def journal(self, sheet):
        entries = self.entries()
        birds = list(dict.fromkeys(r["key"] for r in entries))
        caption = "Practice list" if self.mode == "offline" else "Life list"
        put(sheet, label(places.lookup(self.here).label if self.here else caption, "title"))
        put(
            sheet,
            label(
                (
                    (
                        f"{len(birds)} of {len(BIRDS)} species"
                        if not self.here and self.mode != "offline"
                        else f"{len(birds)} species"
                    )
                    + f"  ·  {len(entries)} sighting"
                    + ("" if len(entries) == 1 else "s")
                ),
                "hint",
            ),
        )
        if not self.here and self.mode != "offline":
            link = row()
            put(link, label(self.roof_label(), "accent"), True)
            put(link, icon("go-next", 14))
            put(sheet, btn(link, lambda: self.show("weather"), "secondary", tip="Weather and shelter"))
        if not birds:
            put(sheet, sprite("Poecile atricapillus", 88))
            put(
                sheet,
                label(
                    "Click a visiting bird to record your first sighting. It may only stay a few seconds.",
                    "body",
                    True,
                    True,
                ),
            )
        else:
            book = col(3)
            for k in birds:
                items = [r for r in entries if r["key"] == k]
                first = items[-1]
                line = row(8)
                put(line, sprite(k, 53, self.winter(first)))
                put(
                    line,
                    lines(
                        BIRDS[k].name,
                        places.lookup(first["city"]).label + " · " + str(len(items)) + " seen",
                    ),
                    True,
                )
                put(line, icon("go-next", 14))
                put(book, btn(line, lambda k=k: self.detail(k), "row"))
            put(sheet, scroll(book, min(255, 61 * len(birds))))
        if self.here:
            put(sheet, btn("All cities", lambda: self.navigate("cities"), "slim"))
        elif self.mode == "offline":
            put(sheet, label("Practice birds stay separate from your life list.", "small", True))

    def winter(self, r):
        return places.lookup(r["city"]).lat > 0 and r["month"] in [10, 11, 12, 1, 2, 3]

    def city_list(self, sheet):
        entries = self.entries(True)
        ids = list(dict.fromkeys([self.city.id] + [r["city"] for r in entries]))
        put(sheet, label("City lists", "title"))
        put(
            sheet,
            label(
                "Practice sightings stay separate from your life list."
                if self.mode == "offline"
                else "Each species counts once per city and once on your life list.",
                "hint",
                True,
            ),
        )
        book = col(4)
        for i in ids:
            visits = [r for r in entries if r["city"] == i]
            count = len({r["key"] for r in visits})
            tile = row(9)
            put(tile, icon("mark-location", 18))
            put(
                tile,
                lines(
                    places.lookup(i).label,
                    f"{count} species" + ("  ·  Current" if i == self.city.id else ""),
                ),
                True,
            )
            if visits:
                put(tile, sprite(visits[-1]["key"], 43, self.winter(visits[-1])))
            put(tile, icon("go-next", 14))

            def inspect(i=i):
                self.here = i
                self.show("journal")

            put(book, btn(tile, inspect, "row" + (" chosen" if i == self.city.id else "")))
        put(sheet, scroll(book, min(250, 58 * len(ids))))
        put(sheet, btn("Change location", lambda: self.show("location"), "secondary", "mark-location"))

    def detail(self, k):
        self.modal_key = k
        if not self.tab or self.tab != "journal":
            self.here = None
        self.show("detail")

    def profile(self, sheet):
        k = self.modal_key
        info = BIRDS[k]
        rows = [r for r in self.entries() if r["key"] == k]
        if not rows:
            return
        r = rows[0]
        top = put(sheet, style(col(1), "subcard"))
        put(top, sprite(k, 105, self.winter(r)))
        put(top, label(info.name, "subtitle", True, True))
        put(top, label(k, "hint", True, True))
        where = habitats.NAMES[r.get("habitat", "yard")]
        if info.diet and r.get("habitat", "yard") == "yard":
            put(sheet, label("Takes " + ", ".join(FOODS[c].lower() for c in info.diet) + ".", "body", True))
        else:
            put(sheet, label("Last seen  ·  " + where, "accent", True))
        if self.mode != "offline":
            put(
                sheet,
                label(
                    f"{r['records']} iNaturalist reports within 30 km of {places.lookup(r['city']).label} for {r['day'][:3]} across all years.",
                    "hint",
                    True,
                ),
            )
        put(sheet, label("Recent sightings", "accent"))
        book = col(7)
        for v in rows[:40]:
            text = (
                places.lookup(v["city"]).label
                + "  ·  "
                + (FOODS[v["food"]] if v["feeding"] else habitats.NAMES[v.get("habitat", "yard")])
            )
            sub = (
                v["day"] + "  ·  " + v["time"] + ("  ·  " + temp(v["temp"]) if v["temp"] is not None else "")
            )
            if v.get("covered"):
                text += "  ·  Shelter"
            if v.get("conditions"):
                sub += "  ·  " + v["conditions"]
            put(book, lines(text, sub))
        put(sheet, scroll(book, min(137, 48 * len(rows))))
        put(sheet, btn("Back to list", lambda: self.show("journal"), "secondary"))

    def quit(self):
        self.stop_location()
        self.client.close()
        Gtk.main_quit()
        return True


def main():
    parser = argparse.ArgumentParser(description="Perch desktop feeder")
    parser.add_argument("--port", type=int, help="Use an existing loopback encounter server")
    args = parser.parse_args()
    GLib.set_prgname("perch")
    GLib.set_application_name("Perch")
    from src.common import DATA

    DATA.mkdir(parents=True, exist_ok=True, mode=0o700)
    lock = (DATA / "running").open("a+b")
    if sys.platform == "win32":
        import ctypes
        import msvcrt
        from ctypes import wintypes

        # The C runtime can report errno 0 on lock contention. Use the
        # Windows error code so a second launch reliably reopens Watch.
        claim = ctypes.WinDLL("kernel32", use_last_error=True).LockFile
        claim.argtypes = [wintypes.HANDLE] + [wintypes.DWORD] * 4
        claim.restype = wintypes.BOOL
        acquired = claim(msvcrt.get_osfhandle(lock.fileno()), 0, 0, 1, 0)
        if not acquired and ctypes.get_last_error() != 33:  # ERROR_LOCK_VIOLATION
            raise ctypes.WinError(ctypes.get_last_error())
    else:
        import fcntl
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            acquired = True
        except BlockingIOError:
            acquired = False
    if not acquired:
        (DATA / "show").touch()
        return
    style_setup()
    app = Perch(args.port)

    def reveal():
        flag = DATA / "show"
        if flag.exists():
            flag.unlink()
            app.show("feeder" if app.city else "location")
        return True

    GLib.timeout_add_seconds(1, reveal)
    Gtk.main()


if __name__ == "__main__":
    main()
