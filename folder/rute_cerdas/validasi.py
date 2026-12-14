"""Validasi model terhadap jarak referensi dari sumber publik."""
from __future__ import annotations

import json
from pathlib import Path

from .algoritma import dijkstra
from .graf import Graf

REFERENSI_BAWAAN = Path(__file__).resolve().parent.parent / "data" / "referensi_jarak.json"


def muat_referensi(path: str | Path = REFERENSI_BAWAAN) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def validasi(graf: Graf, referensi: list[dict]) -> list[dict]:
    """Bandingkan jarak rute terpendek model dengan jarak referensi tiap pasangan."""
    baris = []
    for r in referensi:
        model = dijkstra(graf, r["asal"], r["tujuan"], "jarak").total_km
        baris.append({
            "asal": r["asal"], "tujuan": r["tujuan"], "referensi_km": r["km"],
            "model_km": round(model, 1),
            "galat_persen": round((model - r["km"]) / r["km"] * 100, 1),
            "sumber": r["sumber"],
        })
    return baris


def ringkasan(baris: list[dict]) -> dict:
    galat = [abs(b["galat_persen"]) for b in baris]
    return {"rata_rata": sum(galat) / len(galat), "maks": max(galat), "n": len(galat)}
