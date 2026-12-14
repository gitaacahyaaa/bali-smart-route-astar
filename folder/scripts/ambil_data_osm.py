"""Unduh jaringan jalan Bali dari OpenStreetMap dan simpan ke data/bali_osm.json.

Jalankan dari folder utama proyek (butuh internet, sekitar 1-5 menit):
    python scripts/ambil_data_osm.py
"""
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from rute_cerdas.osm import bangun_graf_dict, unduh_overpass  # noqa: E402

KELUAR = Path(__file__).resolve().parent.parent / "data" / "bali_osm.json"


def main() -> None:
    print("Mengunduh jalan Bali dari Overpass API ...")
    data = unduh_overpass()
    elemen = data["elements"]
    print(f"  {len(elemen):,} elemen diterima. Membangun graf ...")
    graf = bangun_graf_dict(elemen)
    graf["diunduh"] = date.today().isoformat()
    KELUAR.write_text(json.dumps(graf, separators=(",", ":")), encoding="utf-8")
    mb = KELUAR.stat().st_size / 1e6
    print(f"Selesai: {len(graf['simpul']):,} simpul, {len(graf['jalan']):,} ruas, {mb:.1f} MB -> {KELUAR}")


if __name__ == "__main__":
    main()
