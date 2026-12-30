"""Local-only HTTP transport and a field journal that stays on this computer."""

from datetime import datetime
import json, time, secrets
from urllib.request import build_opener, ProxyHandler, Request, HTTPRedirectHandler

from src.common import read, save, DATA, life_count, SHELTER_GOAL
from src.services import weather
from src.services.places import lookup


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


class Client:
    def __init__(self, port=None):
        self.daemon = None
        self.path = DATA / "perch.json"
        self.data = read(self.path, {}) or {}
        self.data.setdefault("session", secrets.token_hex(16))
        self.data.setdefault("journal", [])
        self.data.setdefault("size", 2)
        if not port:
            from src.services import server

            self.daemon = server.start()
            port = self.daemon.server_port
        self.url = f"http://127.0.0.1:{int(port)}/v1/watch"

    def save(self):
        save(self.path, self.data)

    def poll(self, city, offline, offer=None, habitat=None):
        args = dict(city=city.id, offline=offline)
        if city.grid:
            args["grid"] = city.grid
        if habitat:
            args["habitat"] = habitat
        if offer is not None:
            args["offer"] = offer
        req = Request(
            self.url,
            data=json.dumps(args).encode(),
            headers={"Content-Type": "application/json", "X-Perch-Session": self.data["session"]},
        )
        with build_opener(ProxyHandler({}), NoRedirect).open(req, timeout=36) as r:
            result = json.load(r)
        if result["city"] != city.id:
            raise ValueError()
        return result

    def log(self, state, mode, now=None):
        snapshot = state.get("visit")
        now = int(time.time() if now is None else now)
        if not snapshot or now >= snapshot["until"]:
            return "It flew away"
        visits = self.data["journal"]
        if any(r["id"] == snapshot["id"] for r in visits):
            return "Already logged"
        key = snapshot["key"]
        city = lookup(state["city"])
        stamp = datetime.fromtimestamp(now, city.tz)
        previous = [v for v in visits if v["key"] == key and (v["mode"] == "offline") == (mode == "offline")]
        result = (
            "New species"
            if not previous
            else ("First here" if not any(v["city"] == city.id for v in previous) else "Logged")
        )
        visits.append(
            dict(
                id=snapshot["id"],
                key=key,
                city=city.id,
                mode=mode,
                habitat=state.get("habitat", "yard"),
                day=stamp.strftime("%b %d, %Y"),
                time=("Practice" if mode == "offline" else stamp.strftime("%I:%M %p").lstrip("0")),
                at=now,
                feeding=snapshot["feeding"],
                food=snapshot["food"],
                records=snapshot["records"],
                temp=(state["weather"] or {}).get("c"),
                month=stamp.month,
                conditions=weather.kind(state["weather"]) if state.get("weather") else None,
                covered=state.get("shelter", {}).get("active", False),
            )
        )
        self.save()
        if mode != "offline" and result == "New species" and life_count(visits) == SHELTER_GOAL:
            return "Shelter unlocked"
        return result

    def close(self):
        if self.daemon:
            self.daemon.shutdown()
            self.daemon.server_close()
