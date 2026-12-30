#!/usr/bin/env python3
"""Hakee revontuliennusteen ja kirjoittaa assets/aurora.json.

Lähteet:
- NOAA SWPC: Kp-indeksin ennuste kolmen tunnin jaksoissa (noin 3 vrk eteenpäin)
- Ilmatieteen laitoksen avoin data (CC BY 4.0): kokonaispilvisyys Ylläksellä tunneittain

Tiedostoon tulee enintään kolme seuraavaa yötä. Yöhön lasketaan vain pimeät tunnit,
joten kesällä lista on tyhjä ja sivusto piilottaa ennusteen. Jos jompikumpi haku
epäonnistuu, vanha tiedosto jää paikalleen, ja sivu piilottaa sen, kun se vanhenee.
"""
import json
import math
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fetch_availability import LOCAL

OUT = Path(__file__).resolve().parent.parent / "assets" / "aurora.json"
LAT, LON = 67.55, 24.22  # Ylläsjärven puoli Ylläksestä
UTC = timezone.utc
HOUR = timedelta(hours=1)
MIN_AGE = timedelta(hours=2, minutes=30)  # tuoreempaa ennustetta ei haeta uudelleen (ohitus: --force)

KP_URL = "https://services.swpc.noaa.gov/products/noaa-planetary-k-index-forecast.json"
FMI_URL = "https://opendata.fmi.fi/wfs"
# Harmonie on tarkin mutta ulottuu vain 2–3 vuorokautta; toimitettu ennuste täydentää loput.
# Jälkimmäinen korvaa edellisen arvot. (ECMWF-kysely palauttaa pilvisyydestä tyhjää.)
FMI_QUERIES = ("fmi::forecast::edited::weather::scandinavia::point::simple",
               "fmi::forecast::harmonie::surface::point::simple")

# Arvion rajat. Ylläs on revontuliovaalin alla, joten jo pieni Kp riittää kirkkaalla säällä.
SUN_DARK = -8            # auringon korkeus (astetta), jota alempana taivas on tarpeeksi pimeä
KP_MODERATE, KP_HIGH = 1.5, 3
CLOUD_CLEAR, CLOUD_PARTLY = 40, 75   # pilvisyys-% yön selkeimmässä kolmen tunnin jaksossa
WINDOW = 3


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "aurora-forecast/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def parse_kp(raw):
    """{jakson alku (UTC): Kp}"""
    return {datetime.fromisoformat(r["time_tag"]).replace(tzinfo=UTC): float(r["kp"]) for r in json.loads(raw)}


def parse_clouds(raw):
    """{tunti (UTC): pilvisyys-%}"""
    ns = "{http://xml.fmi.fi/schema/wfs/2.0}"
    out = {}
    for el in ET.fromstring(raw).iter(ns + "BsWfsElement"):
        value = float(el.findtext(ns + "ParameterValue"))
        if not math.isnan(value):
            out[datetime.fromisoformat(el.findtext(ns + "Time").replace("Z", "+00:00"))] = value
    return out


def fetch_clouds(start, end):
    clouds, errors = {}, []
    for query in FMI_QUERIES:
        params = {"service": "WFS", "version": "2.0.0", "request": "getFeature", "storedquery_id": query,
                  "latlon": f"{LAT},{LON}", "parameters": "TotalCloudCover", "timestep": "60",
                  "starttime": start.strftime("%Y-%m-%dT%H:%M:%SZ"), "endtime": end.strftime("%Y-%m-%dT%H:%M:%SZ")}
        try:
            clouds.update(parse_clouds(get(FMI_URL + "?" + urllib.parse.urlencode(params))))
        except (OSError, ET.ParseError, TypeError, ValueError) as e:
            errors.append(f"{query}: {e}")
            print("Varoitus:", errors[-1])
    if not clouds:
        raise SystemExit("Pilvisyysennustetta ei saatu: " + "; ".join(errors))
    return clouds


def sun_elevation(t):
    """Auringon korkeus asteina (tarkkuus noin puoli astetta)."""
    d = (t - datetime(2000, 1, 1, 12, tzinfo=UTC)).total_seconds() / 86400
    g = math.radians(357.529 + 0.98560028 * d)
    q = 280.459 + 0.98564736 * d
    lam = math.radians(q + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g))
    eps = math.radians(23.439)
    ra = math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam))
    dec = math.asin(math.sin(eps) * math.sin(lam))
    ha = math.radians((18.697374558 + 24.06570982441908 * d) * 15 + LON) - ra
    lat = math.radians(LAT)
    return math.degrees(math.asin(math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.cos(ha)))


def assess(kp, cloud):
    activity = "high" if kp >= KP_HIGH else "moderate" if kp >= KP_MODERATE else "low"
    sky = "clear" if cloud <= CLOUD_CLEAR else "partly" if cloud <= CLOUD_PARTLY else "cloudy"
    if sky == "cloudy" or (sky == "partly" and activity == "low"):
        level = "low"
    elif sky == "clear" and activity != "low":
        level = "good"
    else:
        level = "moderate"
    return {"level": level, "activity": activity, "sky": sky}


def build_nights(kp, clouds, now):
    """Yö = pimeät tunnit klo 17–07 paikallista aikaa; menneet tunnit jätetään pois."""
    hour = now.replace(minute=0, second=0, microsecond=0)
    evening = hour.astimezone(LOCAL).date()
    if hour.astimezone(LOCAL).hour < 7:
        evening -= timedelta(days=1)
    nights = []
    for i in range(3):
        day = evening + timedelta(days=i)
        start = datetime(day.year, day.month, day.day, 17, tzinfo=LOCAL).astimezone(UTC)
        hours = [h for h in (start + HOUR * k for k in range(14))
                 if h >= hour and sun_elevation(h + HOUR / 2) < SUN_DARK]
        kps = [kp[p] for p in kp if any(p <= h < p + 3 * HOUR for h in hours)]
        spans = [hours[k:k + WINDOW] for k in range(max(1, len(hours) - WINDOW + 1))]
        spans = [s for s in spans if s and all(h in clouds for h in s)]
        # Yö näytetään vain, kun molemmat ennusteet kattavat siitä valtaosan.
        if not kps or not spans or sum(h in clouds for h in hours) < 0.8 * len(hours):
            continue
        best = min(spans, key=lambda s: sum(clouds[h] for h in s))
        cloud = sum(clouds[h] for h in best) / len(best)
        iso = lambda t: t.strftime("%Y-%m-%dT%H:%M:%SZ")
        nights.append({"date": day.isoformat(), "end": iso(hours[-1] + HOUR),
                       "kp": round(max(kps), 1), "cloud": round(cloud),
                       "best": [iso(best[0]), iso(best[-1] + HOUR)], **assess(max(kps), cloud)})
    return nights


def main():
    now = datetime.now(UTC)
    old = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else None
    if old and "--force" not in sys.argv:
        age = now - datetime.fromisoformat(old["updated"].replace("Z", "+00:00"))
        if age < MIN_AGE:
            print("Ennuste on tuore, ei haeta uudelleen")
            return
    kp = parse_kp(get(KP_URL))
    clouds = fetch_clouds(now.replace(minute=0, second=0, microsecond=0), now + timedelta(hours=87))
    nights = build_nights(kp, clouds, now)
    if not nights and old and not old["nights"]:
        print("Ei pimeitä öitä, ei muutoksia")
        return
    data = {"updated": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "nights": nights}
    OUT.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(data, indent=1))


if __name__ == "__main__":
    main()
