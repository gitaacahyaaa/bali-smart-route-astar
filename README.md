<div align="center">

# Pencari Rute Cerdas Bali

Cari dan bandingkan rute perjalanan di Pulau Bali dengan **BFS**, **Dijkstra**, dan **A\***.

[![Live Demo](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://bali-smart-route-astar.streamlit.app/)
![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

[Live Demo](https://bali-smart-route-astar.streamlit.app/) · [Fitur](#fitur) · [Algoritma](#algoritma) · [Menjalankan Lokal](#menjalankan-secara-lokal)

</div>

---

## Tentang Proyek

**Pencari Rute Cerdas Bali** adalah aplikasi web untuk menentukan dan membandingkan rute antar tempat di Bali menggunakan tiga algoritma pencarian. Dibangun dengan Python dan Streamlit sebagai media belajar penerapan algoritma pencarian dalam bidang Artificial Intelligence.

Aplikasi bisa dibuka langsung di browser tanpa instalasi: **[bali-smart-route-astar.streamlit.app](https://bali-smart-route-astar.streamlit.app/)**

## Tampilan

| Peta Rute | Perbandingan Algoritma | Akurasi Data |
|---|---|---|
| ![Peta](docs/tampilan-peta.png) | ![Perbandingan](docs/tampilan-perbandingan.png) | ![Akurasi](docs/tampilan-akurasi.png) |

## Fitur

- **Pencarian rute** berdasarkan tempat asal dan tujuan
- **Perbandingan algoritma**: BFS, Dijkstra, dan A\* dalam satu tampilan
- **Optimasi jarak**: rute dengan jarak terpendek
- **Optimasi waktu**: rute dengan estimasi waktu tempuh tercepat
- **Peta interaktif** yang menampilkan jalur perjalanan
- **Analisis algoritma**: jarak, estimasi waktu, jumlah ruas, dan jumlah simpul yang diperiksa
- **Validasi data**: informasi akurasi dan keterbatasan data rute

## Algoritma

| Algoritma | Cara Kerja | Yang Dioptimalkan |
|---|---|---|
| **BFS** | Menjelajah per tingkat kedalaman | Jumlah ruas paling sedikit (tidak memperhitungkan jarak atau waktu) |
| **Dijkstra** | Memilih jalur dengan total biaya terkecil | Jarak atau waktu, menghasilkan rute optimal untuk bobot yang dipakai |
| **A\*** | Biaya yang sudah ditempuh + estimasi biaya ke tujuan (heuristik jarak garis lurus) | Jarak atau waktu, lebih terarah dan tetap optimal dengan heuristik yang sesuai |

## Teknologi

| Teknologi | Fungsi |
|---|---|
| Python | Bahasa pemrograman utama |
| Streamlit | Antarmuka web |
| Plotly | Visualisasi peta dan grafik |
| Pandas | Pengolahan dan penyajian data |
| OpenStreetMap | Sumber data peta dan jaringan jalan |

## Menjalankan Secara Lokal

Prasyarat: Python 3.9 atau lebih baru.

```bash
# 1. Clone repository
git clone https://github.com/gitaacahyaaa/bali-smart-route-astar.git
cd bali-smart-route-astar

# 2. Buat dan aktifkan virtual environment
python -m venv .venv
source .venv/bin/activate        # macOS / Linux
.venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Jalankan aplikasi
streamlit run app.py
```

Aplikasi berjalan di `http://localhost:8501`.

## Struktur Proyek

```text
bali-smart-route-astar/
├── app.py                  # Aplikasi Streamlit
├── main.py
├── requirements.txt
├── data/
│   ├── bali.json           # Data tempat dan ruas jalan (terkurasi)
│   └── referensi_jarak.json
├── docs/                   # Screenshot
├── rute_cerdas/
│   ├── algoritma.py        # BFS, Dijkstra, A*
│   ├── graf.py
│   ├── osm.py
│   ├── validasi.py
│   └── cli.py
├── scripts/
│   └── ambil_data_osm.py   # Unduh data jalan dari OpenStreetMap
└── tests/
```

## Pengujian

```bash
python -m unittest discover -s tests -v
```

## Catatan Akurasi

> Aplikasi ini untuk pembelajaran dan demonstrasi algoritma, **bukan pengganti aplikasi navigasi** untuk perjalanan nyata.

- Data bawaan berupa jaringan tempat dan ruas jalan yang **dikurasi**.
- Estimasi jarak pada mode kurasi memiliki toleransi sekitar **±10%**.
- Waktu tempuh adalah perkiraan berdasarkan kecepatan rata-rata, **bukan data lalu lintas langsung**.
- Jaringan jalan OpenStreetMap lengkap bisa dipakai setelah data diunduh dengan `scripts/ambil_data_osm.py`.

## Lisensi

Dirilis dengan lisensi [MIT](LICENSE). Data OpenStreetMap mengikuti [Open Database License (ODbL)](https://www.openstreetmap.org/copyright).

---

<div align="center">

Dibuat oleh **Gita Cahya**

</div>
