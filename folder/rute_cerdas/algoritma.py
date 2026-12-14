"""Tiga algoritma pencarian rute: BFS, Dijkstra, dan A*."""
from __future__ import annotations

import heapq
import itertools
from collections import deque
from dataclasses import dataclass, field

from .graf import Graf, Jalan, haversine

KRITERIA = ("jarak", "waktu")


@dataclass
class Hasil:
    algoritma: str
    kriteria: str
    rute: list[str] = field(default_factory=list)
    ruas: list[Jalan] = field(default_factory=list)   # ruas jalan yang benar-benar dipakai
    simpul_diperiksa: int = 0

    @property
    def ditemukan(self) -> bool:
        return bool(self.rute)

    @property
    def total_km(self) -> float:
        return sum(j.jarak_km for j in self.ruas)

    @property
    def total_menit(self) -> float:
        return sum(j.waktu_menit for j in self.ruas)

    @property
    def biaya(self) -> float:
        return self.total_km if self.kriteria == "jarak" else self.total_menit


def _biaya_jalan(jalan: Jalan, kriteria: str) -> float:
    return jalan.jarak_km if kriteria == "jarak" else jalan.waktu_menit


def _validasi(graf: Graf, asal: str, tujuan: str, kriteria: str) -> tuple[str, str]:
    if kriteria not in KRITERIA:
        raise ValueError(f"Kriteria harus salah satu dari {KRITERIA}")
    return graf.cari(asal), graf.cari(tujuan)


def _rekonstruksi(induk: dict, tujuan: str) -> tuple[list[str], list[Jalan]]:
    rute, ruas, s = [], [], tujuan
    while True:
        rute.append(s)
        p = induk[s]
        if p is None:
            break
        s, jalan = p
        ruas.append(jalan)
    return rute[::-1], ruas[::-1]


def _hasil(nama: str, kriteria: str, induk: dict | None, tujuan: str, diperiksa: int) -> Hasil:
    if induk is None:
        return Hasil(nama, kriteria, simpul_diperiksa=diperiksa)
    rute, ruas = _rekonstruksi(induk, tujuan)
    return Hasil(nama, kriteria, rute, ruas, diperiksa)


def bfs(graf: Graf, asal: str, tujuan: str, kriteria: str = "jarak") -> Hasil:
    """Rute dengan jumlah ruas paling sedikit (tidak memperhatikan jarak/waktu)."""
    asal, tujuan = _validasi(graf, asal, tujuan, kriteria)
    induk: dict = {asal: None}
    antrean = deque([asal])
    diperiksa = 0
    while antrean:
        s = antrean.popleft()
        diperiksa += 1
        if s == tujuan:
            return _hasil("BFS", kriteria, induk, tujuan, diperiksa)
        for j in graf.tetangga[s]:
            if j.tujuan not in induk:
                induk[j.tujuan] = (s, j)
                antrean.append(j.tujuan)
    return _hasil("BFS", kriteria, None, tujuan, diperiksa)


def _best_first(graf: Graf, asal: str, tujuan: str, kriteria: str,
                pakai_heuristik: bool, nama: str) -> Hasil:
    """Dijkstra (tanpa heuristik) dan A* (dengan heuristik) berbagi satu implementasi.

    Heuristik yang dipakai A* bersifat admissible (tidak pernah melebih-lebihkan):
    - jarak: garis lurus ke tujuan (jalan nyata tidak mungkin lebih pendek),
    - waktu: garis lurus ditempuh dengan kecepatan maksimum di peta.
    """
    asal, tujuan = _validasi(graf, asal, tujuan, kriteria)
    skala = 1.0 if kriteria == "jarak" else 60.0 / max(graf.kecepatan_maks, 1e-9)
    kt = graf.kota[tujuan]


    def h(s: str) -> float:
        if not pakai_heuristik:
            return 0.0
        k = graf.kota[s]
        return haversine(k.lat, k.lon, kt.lat, kt.lon) * skala

    g_terbaik = {asal: 0.0}
    induk: dict = {asal: None}
    tutup: set[str] = set()
    urut = itertools.count()  # pemecah seri agar heap tidak membandingkan string
    antrean = [(h(asal), next(urut), asal)]
    diperiksa = 0

    while antrean:
        _, _, s = heapq.heappop(antrean)
        if s in tutup:
            continue
        tutup.add(s)
        diperiksa += 1
        if s == tujuan:
            return _hasil(nama, kriteria, induk, tujuan, diperiksa)
        for j in graf.tetangga[s]:
            g_baru = g_terbaik[s] + _biaya_jalan(j, kriteria)
            if g_baru < g_terbaik.get(j.tujuan, float("inf")):
                g_terbaik[j.tujuan] = g_baru
                induk[j.tujuan] = (s, j)
                heapq.heappush(antrean, (g_baru + h(j.tujuan), next(urut), j.tujuan))
    return _hasil(nama, kriteria, None, tujuan, diperiksa)


def dijkstra(graf: Graf, asal: str, tujuan: str, kriteria: str = "jarak") -> Hasil:
    """Rute biaya minimum, menjelajah ke segala arah (tanpa heuristik)."""
    return _best_first(graf, asal, tujuan, kriteria, False, "Dijkstra")


def a_star(graf: Graf, asal: str, tujuan: str, kriteria: str = "jarak") -> Hasil:
    """Rute biaya minimum, diarahkan heuristik garis lurus ke tujuan."""
    return _best_first(graf, asal, tujuan, kriteria, True, "A*")


ALGORITMA = {"bfs": bfs, "dijkstra": dijkstra, "astar": a_star}
