# Pencari Rute Cerdas Bali

**Pencari Rute Cerdas Bali** adalah aplikasi berbasis web untuk mencari dan membandingkan rute perjalanan di Pulau Bali menggunakan tiga algoritma pencarian, yaitu Breadth-First Search (BFS), Dijkstra, dan A* (A-Star).

Aplikasi ini dikembangkan menggunakan Python dan Streamlit sebagai media pembelajaran penerapan algoritma pencarian dalam bidang Artificial Intelligence.

## Live Demo

**[Buka Pencari Rute Cerdas Bali](https://bali-smart-route-astar.streamlit.app/)**

Aplikasi dapat diakses langsung melalui browser tanpa perlu melakukan instalasi.

## Fitur Utama

- **Pencarian Rute:** Menentukan rute perjalanan berdasarkan tempat asal dan tujuan.
- **Perbandingan Algoritma:** Membandingkan BFS, Dijkstra, dan A* dalam menemukan rute.
- **Optimasi Jarak:** Mencari rute berdasarkan jarak terpendek.
- **Optimasi Waktu:** Memperkirakan rute berdasarkan waktu tempuh tercepat.
- **Visualisasi Peta:** Menampilkan jalur perjalanan melalui peta interaktif.
- **Analisis Algoritma:** Menampilkan jarak, estimasi waktu, jumlah ruas, dan simpul yang diperiksa.
- **Validasi Data:** Menyediakan informasi akurasi dan keterbatasan data rute.

## Teknologi yang Digunakan

| Teknologi | Penggunaan |
|---|---|
| Python | Bahasa pemrograman utama |
| Streamlit | Framework antarmuka web |
| Plotly | Visualisasi peta dan grafik |
| Pandas | Pengolahan dan penyajian data |
| OpenStreetMap | Sumber data peta dan jaringan jalan |

## Algoritma yang Digunakan

### 1. Breadth-First Search (BFS)
Melakukan pencarian secara bertahap berdasarkan tingkat kedalaman. BFS mencari jalur dengan jumlah ruas paling sedikit, tetapi tidak mempertimbangkan jarak maupun waktu tempuh.

### 2. Dijkstra
Mencari jalur dengan total biaya terkecil berdasarkan jarak atau waktu. Algoritma ini menghasilkan rute optimal dengan bobot yang digunakan.

### 3. A* (A-Star)
Menggabungkan biaya perjalanan yang sudah ditempuh dengan estimasi biaya menuju tujuan menggunakan heuristik jarak garis lurus. Pencarian menjadi lebih terarah dan tetap optimal dengan heuristik yang sesuai.

## Tampilan Aplikasi

### Peta Rute
![Tampilan Peta](<img width="1399" height="805" alt="image" src="https://github.com/user-attachments/assets/20d0457f-d5a7-4d78-b413-08c48a9e5bcc" />)

### Perbandingan Algoritma
![Perbandingan Algoritma](<img width="1470" height="774" alt="image" src="https://github.com/user-attachments/assets/f36c310b-d47d-486a-b404-88be076d1a14" />)

### Akurasi Data
![Akurasi Data](<img width="1415" height="787" alt="image" src="https://github.com/user-attachments/assets/48e22651-e1cc-4f6b-8947-87cb55088137" />
)

## Cara Menjalankan Secara Lokal

Pastikan Python versi 3.9 atau lebih baru sudah terpasang.

**1. Clone repository**

```bash
git clone https://github.com/gitaacahyaaa/bali-smart-route-astar.git
```

**2. Masuk ke folder proyek**

```bash
cd bali-smart-route-astar
```

**3. Buat virtual environment**

```bash
python -m venv .venv
```

**4. Aktifkan virtual environment**

MacOS / Linux:

```bash
source .venv/bin/activate
```

Windows:

```bash
.venv\Scripts\activate
```

**5. Install dependencies**

```bash
pip install -r requirements.txt
```

**6. Jalankan aplikasi**

```bash
streamlit run app.py
```

Aplikasi akan berjalan pada:

```text
http://localhost:8501
```

## Struktur Proyek

```text
bali-smart-route-astar/
│
├── app.py
├── main.py
├── requirements.txt
├── README.md
├── LICENSE
│
├── data/
│   ├── bali.json
│   └── referensi_jarak.json
│
├── docs/
│   ├── tampilan-peta.png
│   ├── tampilan-perbandingan.png
│   └── tampilan-akurasi.png
│
├── rute_cerdas/
│   ├── algoritma.py
│   ├── graf.py
│   ├── osm.py
│   ├── validasi.py
│   └── cli.py
│
├── scripts/
│   └── ambil_data_osm.py
│
└── tests/
```

## Catatan Akurasi

Aplikasi menggunakan jaringan tempat dan ruas jalan yang telah dikurasi sebagai sumber data bawaan.

Estimasi jarak pada mode kurasi memiliki toleransi sekitar ±10%. Waktu perjalanan merupakan perkiraan berdasarkan kecepatan rata-rata, bukan data lalu lintas langsung.

Jaringan jalan OpenStreetMap lengkap dapat digunakan setelah data jalan berhasil diunduh melalui skrip yang tersedia.

Aplikasi ini ditujukan untuk pembelajaran dan demonstrasi algoritma pencarian rute, bukan sebagai pengganti aplikasi navigasi untuk perjalanan nyata.

## Pengujian

Pengujian algoritma dan fungsi pendukung dapat dijalankan menggunakan:

```bash
python -m unittest discover -s tests -v
```

## Lisensi

Proyek ini menggunakan lisensi MIT. Silakan lihat file [LICENSE](LICENSE) untuk informasi lebih lanjut.

Data OpenStreetMap mengikuti ketentuan lisensi Open Database License (ODbL).

---

**Developer:** Gita Cahya

**Project:** Pencari Rute Cerdas Bali

**Live Demo:** https://bali-smart-route-astar.streamlit.app/
