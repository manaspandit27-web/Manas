#!/usr/bin/env python3
"""Next Green Line C trains at Washington Square (to Government Center) and
St. Mary's Street (to Cleveland Circle), and the next 66 (to Nubian) and 86
(to Reservoir) buses at Harvard's Science and Engineering Complex.
Shows only the stop nearest this Mac when CoreLocationCLI can say where that
is; every stop otherwise. Standard library only.

    MBTA_API_KEY=... ./greenline.py          # print once
    MBTA_API_KEY=... ./greenline.py --watch  # refresh every 30s, alert at 5 min
    ./greenline.py --line                    # one line, for a status bar
    ./greenline.py --all                     # every stop, wherever you are
"""
import math
import json
import subprocess
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

API = "https://api-v3.mbta.com"
ALERT_MINUTES = 5
# Both buses board at N Harvard St @ S Campus Dr (stop 2553), the stop nearest
# Harvard's Science and Engineering Complex (SEC) heading away from Harvard Square.
SEC = "N Harvard St @ S Campus Dr"
WATCHES = [
    # label, route, train or bus, stop (parent station for a train), destination to match,
    # fallback direction_id, note for the detailed view, where you board (only the nearest is shown)
    ("Wash Sq → Gov Ctr", "Green-C", "train", "place-bcnwa", "Government Center", 1, "Green Line C", "Washington Square"),
    ("St Mary's → Clev Cir", "Green-C", "train", "place-smary", "Cleveland Circle", 0, "Green Line C", "St. Mary's Street"),
    ("66 SEC → Nubian", "66", "bus", "2553", "Nubian", 1, SEC, "SEC"),
    ("86 SEC → Reservoir", "86", "bus", "2553", "Reservoir", 1, SEC, "SEC"),
]
ROUTES = sorted({w[1] for w in WATCHES}, key=[w[1] for w in WATCHES].index)
ICON = {"train": "🚋", "bus": "🚌"}
PLURAL = {"train": "trains", "bus": "buses"}


def get(path, params=None):
    url = API + path + ("?" + urllib.parse.urlencode(params) if params else "")
    req = urllib.request.Request(url, headers={"accept": "application/vnd.api+json"})
    key = os.environ.get("MBTA_API_KEY", "").strip()
    if key:
        req.add_header("x-api-key", key)
    try:
        with urllib.request.urlopen(req, timeout=10) as res:
            return json.load(res)
    except urllib.error.HTTPError as e:
        hint = {403: " (check MBTA_API_KEY)", 429: " (rate limited)"}.get(e.code, "")
        raise SystemExit(f"MBTA API {e.code}{hint}")


def rel(resource, name):
    data = (resource.get("relationships") or {}).get(name, {}).get("data")
    return data["id"] if data else None


def load_layout():
    destinations = {}
    for route in ROUTES:
        try:
            destinations[route] = get(f"/routes/{route}")["data"]["attributes"]["direction_destinations"]
        except Exception:
            destinations[route] = []
    directions = []
    for _, route, _, _, towards, fallback, *_ in WATCHES:
        match = [i for i, d in enumerate(destinations[route]) if towards.lower() in d.lower()]
        directions.append(match[0] if match else fallback)
    order, names, at = {}, {}, {}
    for (_, route, *_), d in zip(WATCHES, directions):
        if (route, d) in order:
            continue
        stops = get("/stops", {"filter[route]": route, "filter[direction_id]": d})["data"]
        order[route, d] = [s["id"] for s in stops]
        names.update({s["id"]: s["attributes"]["name"] for s in stops})
        at.update({s["id"]: (s["attributes"]["latitude"], s["attributes"]["longitude"]) for s in stops})
    return directions, order, names, at


def locate():
    """This Mac's (latitude, longitude) from CoreLocationCLI, or None if it can't say."""
    try:
        out = subprocess.run(
            ["CoreLocationCLI", "--format", "%latitude %longitude"], capture_output=True, text=True, timeout=10
        )
        lat, lon = map(float, out.stdout.split())
        return (lat, lon) if out.returncode == 0 else None
    except (OSError, ValueError, subprocess.SubprocessError):
        return None


def place_near(here, layout):
    """The place of the watched stop nearest `here`."""
    at = layout[3]
    def distance(watch):
        lat, lon = at[watch[3]]
        return math.hypot(lat - here[0], (lon - here[1]) * math.cos(math.radians(here[0])))
    known = [w for w in WATCHES if w[3] in at]
    return min(known, key=distance)[7] if known else None


def positions(routes):
    doc = get("/vehicles", {"filter[route]": ",".join(routes), "include": "stop"})
    parents = {s["id"]: rel(s, "parent_station") or s["id"] for s in doc.get("included", []) if s["type"] == "stop"}
    out = {}
    for v in doc["data"]:
        stop = rel(v, "stop")
        if stop:
            out[v["id"]] = (parents.get(stop, stop), v["attributes"].get("current_status") or "")
    return out


def boards(layout, place=None):
    """The boards of the watches at `place`, or of every watch when there is none."""
    directions, order, names, _ = layout
    shown = [(w, d) for w, d in zip(WATCHES, directions) if place is None or w[7] == place]
    where_now = positions([r for r in ROUTES if any(w[1] == r for w, _ in shown)])
    now = datetime.now(timezone.utc)
    result = []
    for watch, d in shown:
        _, route, _, stop, *_ = watch
        doc = get("/predictions", {"filter[stop]": stop, "filter[route]": route, "filter[direction_id]": d})
        line = order.get((route, d), [])
        target = line.index(stop) if stop in line else -1
        arrivals = []
        for p in doc["data"]:
            a = p["attributes"]
            t = a.get("arrival_time") or a.get("departure_time")
            if not t:
                continue
            minutes = round((datetime.fromisoformat(t) - now).total_seconds() / 60)
            if minutes < 0:
                continue
            arrival = {"id": p["id"], "minutes": minutes, "status": a.get("status")}
            pos = where_now.get(rel(p, "vehicle"))
            if pos and pos[0] in line and target >= 0 and line.index(pos[0]) <= target:
                arrival["stops"] = target - line.index(pos[0])
                name = names.get(pos[0], pos[0])
                arrival["where"] = f"at {name}" if pos[1] == "STOPPED_AT" else f"→ {name}"
            arrivals.append(arrival)
        result.append((watch, sorted(arrivals, key=lambda x: x["minutes"])))
    return result


def one_line(bs):
    parts = []
    for (label, _, vehicle, *_), arrivals in bs:
        label = f"{ICON[vehicle]} {label}"
        if not arrivals:
            parts.append(f"{label}: none")
            continue
        first = arrivals[0]
        text = f"{label} {'now' if first['minutes'] == 0 else str(first['minutes']) + 'm'}"
        if "stops" in first:
            s = first["stops"]
            text += " (arriving)" if s == 0 else f" ({s} stop{'' if s == 1 else 's'})"
        if len(arrivals) > 1:
            text += f", {arrivals[1]['minutes']}m"
        parts.append(text)
    return " · ".join(parts)


def due_alerts(bs, alerted):
    """Trains and buses newly within ALERT_MINUTES of their stop; each one once."""
    live, out = set(), []
    for (label, _, vehicle, *_), arrivals in bs:
        for a in arrivals:
            live.add(a["id"])
            if a["minutes"] > ALERT_MINUTES or a["id"] in alerted:
                continue
            alerted.add(a["id"])
            when = "now" if a["minutes"] == 0 else f"in {a['minutes']} min"
            where = f" ({a['stops']} stop{'' if a['stops'] == 1 else 's'} away)" if "stops" in a else ""
            out.append(f"{label}: {vehicle} {when}{where}")
    alerted &= live
    return out


def notify(message):
    print("\a", end="", flush=True)
    text = message.replace('"', "").replace("\\", "")
    try:
        subprocess.run(
            ["osascript", "-e", f'display notification "{text}" with title "MBTA" sound name "Glass"'],
            check=False, capture_output=True, timeout=10,
        )
    except (OSError, subprocess.SubprocessError):
        pass  # not a Mac


def detail(bs):
    out = []
    for (label, _, vehicle, _, _, _, note, _), arrivals in bs:
        out.append(f"{label} ({note})")
        if not arrivals:
            out.append(f"  no {PLURAL[vehicle]} predicted")
        for a in arrivals[:3]:
            bits = ["now" if a["minutes"] == 0 else f"{a['minutes']} min"]
            if "stops" in a:
                bits.append(f"{a['stops']} stop{'' if a['stops'] == 1 else 's'} away")
            if a.get("where"):
                bits.append(a["where"])
            if a.get("status"):
                bits.append(a["status"])
            out.append("  " + " · ".join(bits))
        out.append("")
    return "\n".join(out).rstrip()


def main():
    args = sys.argv[1:]
    layout = load_layout()
    here = None if "--all" in args else locate()
    place = place_near(here, layout) if here else None
    if "--watch" in args:
        alerted = set()
        while True:
            bs = boards(layout, place)
            print("\033[2J\033[H" + detail(bs) + f"\n\nupdated {time.strftime('%-I:%M:%S %p')}", flush=True)
            for message in due_alerts(bs, alerted):
                notify(message)
            time.sleep(30)
    bs = boards(layout, place)
    print(one_line(bs) if "--line" in args else detail(bs))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
