"""Membangun graf jalan nyata Bali dari OpenStreetMap (Overpass API).

Data OpenStreetMap (c) kontributor OpenStreetMap, lisensi ODbL.
Fungsi `bangun_graf_dict` murni (tanpa jaringan) sehingga bisa diuji; hanya
`unduh_overpass` yang butuh internet.
"""
from __future__ import annotations

import json
import math
import re
import time
import urllib.parse
import urllib.request
from collections import Counter, defaultdict

from .graf import haversine

KELAS_JALAN = ("motorway", "trunk", "primary", "secondary", "tertiary")

# Kecepatan rata-rata realistis (km/jam), bukan batas kecepatan resmi.
KECEPATAN_BAWAAN = {
    "motorway": 70, "motorway_link": 45,
    "trunk": 50, "trunk_link": 35,
    "primary": 42, "primary_link": 30,
    "secondary": 36, "secondary_link": 28,
    "tertiary": 30, "tertiary_link": 24,
}

ENDPOINTS = ("https://overpass-api.de/api/interpreter",
             "https://overpass.kumi.systems/api/interpreter")

QUERY = """
[out:json][timeout:600];
area["ISO3166-2"="ID-BA"][admin_level=4]->.bali;
way(area.bali)["highway"~"^(motorway|trunk|primary|secondary|tertiary)(_link)?$"];
out body;
>;
out skel qt;
"""


def unduh_overpass(query: str = QUERY, endpoints=ENDPOINTS, coba: int = 2) -> dict:
    """Unduh data jalan dari Overpass. Butuh koneksi internet."""
    terakhir = None
    for url in endpoints:
        for _ in range(coba):
            try:
                req = urllib.request.Request(
                    url, data=urllib.parse.urlencode({"data": query}).encode(),
                    headers={"User-Agent": "pencari-rute-cerdas/1.0 (proyek belajar)"})
                with urllib.request.urlopen(req, timeout=700) as r:
                    return json.load(r)
            except Exception as e:  # noqa: BLE001
                terakhir = e
                time.sleep(5)
    raise RuntimeError(f"Gagal mengunduh dari Overpass: {terakhir}")


def _kecepatan(tags: dict) -> float:
    dasar = KECEPATAN_BAWAAN.get(tags.get("highway", ""), 30)
    m = re.match(r"\s*(\d+)\s*(km/h)?\s*$", tags.get("maxspeed", ""))
    if m:
        return float(min(dasar, int(m.group(1))))
    return float(dasar)


def _searah(tags: dict) -> int:
    """1 = searah (sesuai urutan node), -1 = searah terbalik, 0 = dua arah."""
    o = tags.get("oneway", "")
    if o in ("yes", "true", "1"):
        return 1
    if o == "-1":
        return -1
    if tags.get("junction") in ("roundabout", "circular") or tags.get("highway") == "motorway":
        return 1 if o != "no" else 0
    return 0


def _bisa_dilalui(tags: dict) -> bool:
    return tags.get("access") not in ("no", "private") and tags.get("motor_vehicle") not in ("no", "private")


def bangun_graf_dict(elemen: list[dict], kelas=KELAS_JALAN) -> dict:
    """Ubah elemen Overpass (node + way) menjadi graf terkompresi.

    Simpul hanya persimpangan dan ujung jalan; titik tengah disimpan sebagai
    `geometri` agar rute tergambar mengikuti kelokan jalan. Panjang tiap ruas
    dihitung dari jumlah jarak antar titik, jadi selalu >= jarak garis lurus
    (heuristik A* tetap admissible). Hanya komponen terhubung terbesar yang disimpan.
    """
    koordinat: dict[int, tuple[float, float]] = {}
    jalur = []
    for e in elemen:
        if e["type"] == "node":
            koordinat[e["id"]] = (e["lat"], e["lon"])
        elif e["type"] == "way":
            tags = e.get("tags", {})
            dasar = tags.get("highway", "").replace("_link", "")
            if dasar in kelas and _bisa_dilalui(tags):
                jalur.append(e)

    pemakaian: Counter = Counter()
    for w in jalur:
        pemakaian.update(n for n in w["nodes"] if n in koordinat)
    sambungan = {n for n, c in pemakaian.items() if c > 1}
    for w in jalur:
        urutan = [n for n in w["nodes"] if n in koordinat]
        if len(urutan) >= 2:
            sambungan.update((urutan[0], urutan[-1]))

    terbaik: dict[tuple, tuple] = {}   # (u, v, searah) -> (menit, km, kec, geometri)

    def simpan(u, v, km, kec, searah, geom):
        if u == v or km <= 0:
            return
        if not searah and u > v:
            u, v, geom = v, u, geom[::-1]
        kunci = (u, v, searah)
        menit = km / kec
        if kunci not in terbaik or menit < terbaik[kunci][0]:
            terbaik[kunci] = (menit, km, kec, geom)

    for w in jalur:
        tags = w.get("tags", {})
        urutan = [n for n in w["nodes"] if n in koordinat]
        if len(urutan) < 2:
            continue
        arah = _searah(tags)
        if arah == -1:
            urutan.reverse()
        kec = _kecepatan(tags)
        awal, panjang, geom = urutan[0], 0.0, []
        for a, b in zip(urutan, urutan[1:]):
            panjang += haversine(*koordinat[a], *koordinat[b])
            if b in sambungan:
                simpan(awal, b, panjang, kec, 1 if arah else 0, geom)
                awal, panjang, geom = b, 0.0, []
            else:
                geom.append(koordinat[b])

    # komponen terhubung terbesar (graf dianggap tak berarah untuk pemeriksaan ini)
    tetangga = defaultdict(set)
    for u, v, _ in terbaik:
        tetangga[u].add(v)
        tetangga[v].add(u)
    terlihat, terbesar = set(), set()
    for mulai in tetangga:
        if mulai in terlihat:
            continue
        komp, tumpuk = set(), [mulai]
        while tumpuk:
            x = tumpuk.pop()
            if x in komp:
                continue
            komp.add(x)
            tumpuk.extend(tetangga[x] - komp)
        terlihat |= komp
        if len(komp) > len(terbesar):
            terbesar = komp

    simpul = sorted(terbesar)
    indeks = {n: i for i, n in enumerate(simpul)}
    jalan = []
    for (u, v, searah), (_, km, kec, geom) in terbaik.items():
        if u in indeks and v in indeks:
            jalan.append([indeks[u], indeks[v], math.ceil(km * 1e4) / 1e4, kec, searah,
                          [[round(p[0], 6), round(p[1], 6)] for p in geom]])
    return {
        "format": "osm",
        "sumber": "OpenStreetMap contributors (ODbL)",
        "simpul": [[round(koordinat[n][0], 6), round(koordinat[n][1], 6)] for n in simpul],
        "jalan": jalan,
    }
