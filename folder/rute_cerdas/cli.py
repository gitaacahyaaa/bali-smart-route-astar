"""Antarmuka baris perintah."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .algoritma import ALGORITMA, Hasil
from .graf import Graf, KotaTidakDitemukan
from .validasi import muat_referensi, ringkasan, validasi

DATA_BAWAAN = Path(__file__).resolve().parent.parent / "data" / "bali.json"


def format_waktu(menit: float) -> str:
    total = round(menit)
    return f"{total // 60} jam {total % 60:02d} menit"


def cetak_hasil(h: Hasil) -> None:
    if not h.ditemukan:
        print(f"[{h.algoritma}] Tidak ada rute.")
        return
    print(f"[{h.algoritma}] {' -> '.join(h.rute)}")
    print(f"    jarak {h.total_km:.1f} km | waktu {format_waktu(h.total_menit)} "
          f"| simpul diperiksa: {h.simpul_diperiksa}")


def cetak_validasi(graf: Graf) -> None:
    ref = muat_referensi()["referensi"]
    baris = validasi(graf, ref)
    print(f"{'Asal':<20}{'Tujuan':<12}{'Ref (km)':>9}{'Model':>8}{'Galat':>8}")
    for b in baris:
        print(f"{b['asal']:<20}{b['tujuan']:<12}{b['referensi_km']:>9}{b['model_km']:>8}{b['galat_persen']:>+7.1f}%")
    r = ringkasan(baris)
    print(f"\n{r['n']} pasangan | rata-rata galat {r['rata_rata']:.1f}% | galat terbesar {r['maks']:.1f}%")


def buat_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Pencari rute cerdas antar kota dan destinasi di Pulau Bali.")
    p.add_argument("asal", nargs="?", help="tempat asal")
    p.add_argument("tujuan", nargs="?", help="tempat tujuan")
    p.add_argument("-k", "--kriteria", choices=["jarak", "waktu"], default="jarak",
                   help="yang dioptimalkan (bawaan: jarak)")
    p.add_argument("-a", "--algoritma", choices=list(ALGORITMA), default="astar",
                   help="algoritma pencarian (bawaan: astar)")
    p.add_argument("-b", "--bandingkan", action="store_true",
                   help="jalankan ketiga algoritma dan bandingkan")
    p.add_argument("-d", "--data", default=str(DATA_BAWAAN), help="file peta JSON")
    p.add_argument("--daftar", action="store_true", help="tampilkan daftar tempat")
    p.add_argument("--validasi", action="store_true",
                   help="bandingkan jarak model dengan jarak referensi dari sumber publik")
    return p


def main(argv: list[str] | None = None) -> int:
    args = buat_parser().parse_args(argv)
    graf = Graf.dari_json(args.data)

    if args.daftar:
        print("Tempat tersedia:", ", ".join(sorted(graf.kota)))
        return 0
    if args.validasi:
        cetak_validasi(graf)
        return 0
    if not (args.asal and args.tujuan):
        print('Isi tempat asal dan tujuan, contoh: python main.py "Bandara Ngurah Rai" Ubud\n'
              "Atau pakai --daftar untuk melihat tempat yang tersedia.")
        return 2

    try:
        if args.bandingkan:
            print(f"Optimasi: {args.kriteria}\n")
            for fungsi in ALGORITMA.values():
                cetak_hasil(fungsi(graf, args.asal, args.tujuan, args.kriteria))
        else:
            cetak_hasil(ALGORITMA[args.algoritma](graf, args.asal, args.tujuan, args.kriteria))
    except KotaTidakDitemukan as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    return 0
