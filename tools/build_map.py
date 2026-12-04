#!/usr/bin/env python3
"""Turn the CAD KMZ into a compact Leaflet data file.

Usage:
    python3 tools/build_map.py

Source: sources/LY_11.10.2021.kmz
Output: assets/map-data.js
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import unicodedata
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "sources" / "LY_11.10.2021.kmz"
OUT = ROOT / "assets" / "map-data.js"
NS = {"k": "http://www.opengis.net/kml/2.2"}

LAYER_META = {
    "zone": {"label": "Uslovno zabranjene zone", "color": "#B94A27", "fill": "#E9B7A8", "order": 1},
    "radius5": {"label": "Krug 5 km od ARP", "color": "#9A7A22", "fill": "#F3E4B8", "order": 2},
    "radius1_5": {"label": "Krug 1,5 km od ARP", "color": "#9A7A22", "fill": None, "order": 3},
    "ctr": {"label": "Kontrolisane zone (CTR)", "color": "#1E5F8A", "fill": "#D7E6F2", "order": 4},
    "airport": {"label": "Aerodromi i ARP", "color": "#123F63", "fill": "#FBFCFE", "order": 5},
    "airspace": {"label": "Oznake klasa prostora", "color": "#4B6277", "fill": "#FBFCFE", "order": 6},
    "other": {"label": "Ostalo", "color": "#4B6277", "fill": "#E7EDF5", "order": 7},
}


def clean(value: str | None) -> str:
    return re.sub(r"\s+", " ", value or "").strip()


def coords_of(el: ET.Element) -> list[list[float]]:
    text = el.findtext(".//k:coordinates", default="", namespaces=NS)
    out: list[list[float]] = []
    for raw in text.split():
        parts = raw.split(",")
        if len(parts) < 2:
            continue
        try:
            out.append([round(float(parts[0]), 7), round(float(parts[1]), 7)])
        except ValueError:
            continue
    return out


def distance(a: list[float], b: list[float]) -> float:
    lon1, lat1 = a
    lon2, lat2 = b
    r = 6371000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def slug(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    value = re.sub(r"[^a-zA-Z0-9]+", "-", value).strip("-").lower()
    return value or "feature"


def main() -> None:
    with zipfile.ZipFile(SOURCE) as zf:
        kml_name = next(n for n in zf.namelist() if n.lower().endswith(".kml"))
        root = ET.fromstring(zf.read(kml_name))

    placemarks = root.findall(".//k:Placemark", NS)

    # First pass: points that can anchor the 1.5 km circles.
    anchors = []
    for pm in placemarks:
        name = clean(pm.findtext("k:name", default="", namespaces=NS))
        point = pm.find(".//k:Point", NS)
        if point is None:
            continue
        c = coords_of(point)
        if not c:
            continue
        if name.startswith("Uslovno zabranjena") or name.startswith("Prostor u "):
            continue
        anchors.append((name, c[0]))

    # Zone labels from the companion points.
    zone_labels = {}
    for pm in placemarks:
        name = clean(pm.findtext("k:name", default="", namespaces=NS))
        if not name.startswith("Uslovno zabranjena"):
            continue
        point = pm.find(".//k:Point", NS)
        if point is None:
            continue
        m = re.search(r"LYR?-?(\d+)", name, re.I)
        if m:
            zone_labels[f"LYR-{m.group(1)}"] = name

    features = []
    seen = set()

    def add_feature(name: str, layer: str, coords: list[list[float]], kind: str, **extra) -> None:
        if not coords:
            return
        digest = hashlib.md5(json.dumps([layer, kind, coords], separators=(",", ":")).encode()).hexdigest()
        if digest in seen:
            return
        seen.add(digest)
        base = {"layer": layer, "name": name, "kind": kind, **extra}
        if kind == "point":
            geometry = {"type": "Point", "coordinates": coords[0]}
        elif kind == "line":
            geometry = {"type": "LineString", "coordinates": coords}
        else:
            ring = coords[:]
            if ring[0] != ring[-1]:
                ring.append(ring[0])
            geometry = {"type": "Polygon", "coordinates": [ring]}
        base["id"] = slug(f"{layer}-{name}-{digest[:6]}")
        features.append({"type": "Feature", "properties": base, "geometry": geometry})

    for pm in placemarks:
        name = clean(pm.findtext("k:name", default="", namespaces=NS))
        if not name or name.startswith("Uslovno zabranjena"):
            continue

        point = pm.find(".//k:Point", NS)
        line = pm.find(".//k:LineString", NS)
        polygon = pm.find(".//k:Polygon", NS)

        if point is not None:
            c = coords_of(point)
            if not c:
                continue
            if name.startswith("Prostor u "):
                add_feature(name, "airspace", c, "point")
            elif name.endswith("ARP") or name in {a[0] for a in anchors}:
                add_feature(name, "airport", c, "point")
            else:
                add_feature(name, "other", c, "point")
            continue

        if polygon is not None:
            c = coords_of(polygon)
            if not c:
                continue
            if name.startswith("5"):
                code = name[1:]
                label = f"Krug 5 km — {code}"
                add_feature(label, "radius5", c, "polygon", radius=5000, code=code)
            elif "CTR" in name.upper():
                add_feature(name, "ctr", c, "polygon")
            elif name.startswith("LYR-") or name.startswith("LY-R") or name.startswith("LYD-"):
                m = re.search(r"(?:LYR|LY-R|LYD)-?(\d+)", name, re.I)
                code = f"LYR-{m.group(1)}" if m else name
                add_feature(zone_labels.get(code, name), "zone", c, "polygon", code=code)
            else:
                add_feature(name, "other", c, "polygon")
            continue

        if line is not None:
            c = coords_of(line)
            if not c:
                continue
            if name in {"Мера круга", "mera kruga"}:
                if not anchors:
                    continue
                anchor = min(anchors, key=lambda a: distance(a[1], c[0]))
                add_feature(f"Krug 1,5 km — {anchor[0]}", "radius1_5", c, "line", radius=1500, anchor=anchor[0])
            elif "CTR" in name.upper():
                add_feature(name, "ctr", c, "line")
            elif name.startswith("LYR-") or name.startswith("LY-R") or name.startswith("LYD-"):
                m = re.search(r"(?:LYR|LY-R|LYD)-?(\d+)", name, re.I)
                code = f"LYR-{m.group(1)}" if m else name
                ring = c[:]
                if ring[0] != ring[-1]:
                    ring.append(ring[0])
                add_feature(zone_labels.get(code, name), "zone", ring, "polygon", code=code)
            else:
                add_feature(name, "other", c, "line")

    # Sort by layer order, then name; zones first.
    features.sort(key=lambda f: (LAYER_META[f["properties"]["layer"]]["order"], f["properties"]["name"]))

    boundary_path = ROOT / "sources" / "serbia-boundary.geojson"
    boundary = json.loads(boundary_path.read_text(encoding="utf-8"))
    boundary_geometry = boundary["features"][0]["geometry"] if boundary.get("features") else None

    payload = {
        "boundary": boundary_geometry,
        "source": "LY_11.10.2021.kmz",
        "sourceUrl": "https://cad.gov.rs/upload/Bespilotni%20vazduhoplovi/2021/LY_11.10.2021.kmz",
        "date": "2021-10-11",
        "layers": LAYER_META,
        "features": features,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("window.DRON_MAP = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")

    counts: dict[str, int] = {}
    for f in features:
        counts[f["properties"]["layer"]] = counts.get(f["properties"]["layer"], 0) + 1
    print(f"Wrote {len(features)} features to {OUT.relative_to(ROOT)}")
    print(counts)


if __name__ == "__main__":
    main()
