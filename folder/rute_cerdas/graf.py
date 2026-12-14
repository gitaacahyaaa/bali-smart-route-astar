"""Struktur graf jalan + utilitas jarak garis lurus (haversine)."""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from pathlib import Path

RADIUS_BUMI_KM = 6371.0088


def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Jarak garis lurus (km) antara dua titik koordinat."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * RADIUS_BUMI_KM * math.asin(math.sqrt(a))


class KotaTidakDitemukan(ValueError):
    """Dilempar saat nama tempat tidak ada di graf."""


@dataclass(frozen=True)
class Kota:
    nama: str
    lat: float
    lon: float
    jenis: str = "kota"


@dataclass(frozen=True)
class Jalan:
    tujuan: str
    jarak_km: float
    kecepatan: float            # rata-rata km/jam
    sumber: str = "est"         # "ref" = dari sumber terpublikasi, "est" = estimasi, "osm" = OpenStreetMap
    geometri: tuple = ()        # titik antara ((lat, lon), ...) mengikuti bentuk jalan; opsional

    @property
    def waktu_menit(self) -> float:
        return self.jarak_km / self.kecepatan * 60


class Graf:
    def __init__(self) -> None:
        self.kota: dict[str, Kota] = {}
        self.tetangga: dict[str, list[Jalan]] = {}
        self._vmax = 0.0

    # ---- membangun graf ----
    def tambah_kota(self, nama: str, lat: float, lon: float, jenis: str = "kota") -> None:
        self.kota[nama] = Kota(nama, lat, lon, jenis)
        self.tetangga.setdefault(nama, [])

    def tambah_jalan_searah(self, a: str, b: str, jarak_km: float, kecepatan: float,
                            sumber: str = "est", geometri: tuple = ()) -> None:
        a = a if a in self.kota else self.cari(a)
        b = b if b in self.kota else self.cari(b)
        self.tetangga[a].append(Jalan(b, jarak_km, kecepatan, sumber, tuple(geometri)))
        self._vmax = max(self._vmax, kecepatan)

    def tambah_jalan(self, a: str, b: str, jarak_km: float, kecepatan: float,
                     sumber: str = "est", geometri: tuple = ()) -> None:
        """Tambah jalan dua arah."""
        self.tambah_jalan_searah(a, b, jarak_km, kecepatan, sumber, geometri)
        self.tambah_jalan_searah(b, a, jarak_km, kecepatan, sumber, tuple(reversed(geometri)))

    @classmethod
    def dari_json(cls, path: str | Path) -> "Graf":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        return cls.dari_dict(data)

    @classmethod
    def dari_dict(cls, data: dict) -> "Graf":
        return cls._dari_osm(data) if data.get("format") == "osm" else cls._dari_kurasi(data)

    @classmethod
    def _dari_kurasi(cls, data: dict) -> "Graf":
        g = cls()
        for nama, v in data["kota"].items():
            g.tambah_kota(nama, v[0], v[1], v[2] if len(v) > 2 else "kota")
        for baris in data["jalan"]:
            a, b, km, kec = baris[:4]
            g.tambah_jalan(a, b, km, kec, baris[4] if len(baris) > 4 else "est")
        return g

    @classmethod
    def _dari_osm(cls, data: dict) -> "Graf":
        g = cls()
        for i, (lat, lon) in enumerate(data["simpul"]):
            g.tambah_kota(str(i), lat, lon, "simpul")
        for u, v, km, kec, searah, geom in data["jalan"]:
            geom = tuple(tuple(p) for p in geom)
            if searah:
                g.tambah_jalan_searah(str(u), str(v), km, kec, "osm", geom)
            else:
                g.tambah_jalan(str(u), str(v), km, kec, "osm", geom)
        return g

    # ---- query ----
    def cari(self, nama: str) -> str:
        """Cocokkan nama tempat tanpa peduli huruf besar/kecil."""
        if nama in self.kota:
            return nama
        for k in self.kota:
            if k.lower() == nama.strip().lower():
                return k
        raise KotaTidakDitemukan(f"Tempat '{nama}' tidak ada di peta.")

    def jarak_lurus(self, a: str, b: str) -> float:
        ka, kb = self.kota[a], self.kota[b]
        return haversine(ka.lat, ka.lon, kb.lat, kb.lon)

    @property
    def kecepatan_maks(self) -> float:
        return self._vmax

    def simpul_terdekat(self, lat: float, lon: float) -> tuple[str, float]:
        """Simpul graf terdekat dari sebuah koordinat -> (nama, jarak_km)."""
        terbaik, jarak = "", float("inf")
        for k in self.kota.values():
            d = haversine(lat, lon, k.lat, k.lon)
            if d < jarak:
                terbaik, jarak = k.nama, d
        return terbaik, jarak

    def garis_rute(self, rute: list[str], ruas: list[Jalan]) -> list[tuple[float, float]]:
        """Titik (lat, lon) berurutan sepanjang rute, mengikuti bentuk jalan bila ada."""
        if not rute:
            return []
        k0 = self.kota[rute[0]]
        titik = [(k0.lat, k0.lon)]
        for nama, jalan in zip(rute[1:], ruas):
            titik.extend(jalan.geometri)
            k = self.kota[nama]
            titik.append((k.lat, k.lon))
        return titik
