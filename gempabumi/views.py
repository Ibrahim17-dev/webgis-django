import json
import re
from urllib.error import URLError
from urllib.request import Request, urlopen

from django.core.cache import cache
from django.shortcuts import render


BMKG_URL = "https://data.bmkg.go.id/DataMKG/TEWS/gempaterkini.json"
CACHE_KEY = "gempabumi_bmkg_m5_latest"
CACHE_SECONDS = 300


def _number(value):
    match = re.search(r"[-+]?\d+(?:\.\d+)?", str(value or ""))
    return float(match.group()) if match else None


def _normalize_earthquake(item):
    """Map BMKG fields to display fields; Coordinates is latitude,longitude."""
    coordinates = str(item.get("Coordinates", "")).split(",")
    if len(coordinates) != 2:
        return None
    latitude, longitude = (_number(part) for part in coordinates)
    magnitude = _number(item.get("Magnitude"))
    depth = _number(item.get("Kedalaman"))
    if latitude is None or longitude is None or magnitude is None or depth is None:
        return None
    if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
        return None
    if magnitude < 5.0:
        return None
    return {
        "latitude": latitude,
        "longitude": longitude,
        "magnitude": magnitude,
        "depth": depth,
        "date": item.get("Tanggal", "-"),
        "time": item.get("Jam", "-"),
        "region": item.get("Wilayah", "Wilayah tidak diketahui"),
    }


def _fetch_earthquakes():
    request = Request(BMKG_URL, headers={"User-Agent": "WebGIS Praktikum/1.0"})
    with urlopen(request, timeout=10) as response:
        payload = json.loads(response.read().decode("utf-8"))
    items = payload.get("Infogempa", {}).get("gempa", [])
    earthquakes = [normalized for item in items if (normalized := _normalize_earthquake(item))]
    # The BMKG feed is ordered newest first.
    earthquakes = earthquakes[:15]
    return earthquakes


def gempaterkini(request):
    error = ""
    if request.GET.get("refresh") == "1":
        cache.delete(CACHE_KEY)

    earthquakes = cache.get(CACHE_KEY)
    if earthquakes is None:
        try:
            earthquakes = _fetch_earthquakes()
            cache.set(CACHE_KEY, earthquakes, CACHE_SECONDS)
        except (URLError, TimeoutError, ValueError, TypeError, AttributeError, KeyError):
            earthquakes = []
            error = "Data BMKG sedang tidak dapat diakses. Silakan coba muat ulang beberapa saat lagi."

    if not earthquakes and not error:
        error = "BMKG belum menyediakan data gempa dengan magnitudo 5.0 ke atas."
    return render(request, "gempabumi/gempaterkini.html", {
        "earthquakes": earthquakes,
        "error": error,
        "earthquake_count": len(earthquakes),
    })
