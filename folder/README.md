# 🧭 Pencari Rute Cerdas Bali

Aplikasi web (Streamlit) dan program terminal untuk mencari rute di **Pulau Bali** sambil membandingkan tiga algoritma pencarian klasik dalam AI: **BFS**, **Dijkstra**, dan **A\*** (A-star). Inti algoritmanya ditulis dengan Python murni; library eksternal hanya dipakai untuk tampilan web.

Rute bisa dioptimalkan berdasarkan **jarak (km)** atau **waktu tempuh**, dan tersedia dua sumber data jalan:

| Mode | Isi | Butuh internet? | Akurasi |
|------|-----|-----------------|---------|
| **Kurasi** (bawaan) | 35 kota & destinasi, 60 ruas jalan utama | Tidak | Jarak ±10% (lihat bagian akurasi) |
| **OpenStreetMap lengkap** | Seluruh jalan kelas tersier ke atas, mengikuti bentuk jalan asli | Sekali, untuk mengunduh data | Jarak dihitung dari geometri jalan nyata |

![Tampilan peta](docs/tampilan-peta.png)

## Cara menjalankan

Butuh Python 3.9 atau lebih baru.

```bash
pip install -r requirements.txt
streamlit run app.py
```

Buka http://localhost:8501. Latar peta "Peta jalan" memuat tile OpenStreetMap dari internet; pilih "Polos" jika offline.

### Mengaktifkan jalan asli OpenStreetMap (disarankan)

```bash
python scripts/ambil_data_osm.py
```

Skrip mengunduh jaringan jalan Bali lewat Overpass API (sekitar 1-5 menit), membangun graf, dan menyimpannya ke `data/bali_osm.json`. Setelah itu aplikasi web otomatis menampilkan pilihan **"Jalan asli OpenStreetMap"**, dan rute digambar mengikuti kelokan jalan sebenarnya. Titik asal dan tujuan dipasangkan ke persimpangan jalan terdekat.

> Catatan jujur: skrip dan pembangun graf OSM sudah diuji dengan data buatan kecil dan graf sintetis 90.000 simpul (rute dihitung < 1 detik), tetapi **belum pernah dijalankan terhadap data OSM Bali yang sebenarnya** karena pembuat proyek tidak punya akses internet saat menyusunnya. Jika ada error saat mengunduh, buka issue atau periksa koneksi ke `overpass-api.de`.

### Versi terminal

```bash
python main.py --daftar                                  # daftar tempat
python main.py "Bandara Ngurah Rai" Ubud                 # rute terpendek (A*)
python main.py Kuta Tulamben -k waktu                    # rute tercepat
python main.py "Bandara Ngurah Rai" Tulamben -b          # bandingkan 3 algoritma
python main.py --validasi                                # cek akurasi model
```

Opsi: `-k {jarak,waktu}`, `-a {bfs,dijkstra,astar}`, `-b`, `-d file.json`.

## Seberapa akurat?

Jawaban singkat: **cukup untuk belajar dan demo, tidak untuk navigasi sungguhan.**

**Mode kurasi.** Jarak antar tempat bukan hasil pengukuran sendiri:
- 4 ruas memakai angka dari sumber publik (Denpasar-Ubud, Padang Bai-Candidasa, Candidasa-Amlapura, Amed-Tulamben).
- Sisanya (56 ruas) adalah **estimasi** yang dikalibrasi supaya total rute sesuai 15 jarak referensi dari Rome2Rio, Trip.com, Villa-Bali.com, Wikivoyage, dan Pergub Bali 22/2008 (`data/referensi_jarak.json`).
- Hasil validasi: rata-rata selisih **3,2%**, terbesar **13%** (`python main.py --validasi`).
- **Peringatan:** karena referensi itu juga dipakai untuk kalibrasi, angka 3,2% bukan bukti independen. Anggap jarak akurat sekitar ±10%.
- Beberapa angka referensi sengaja dibuang karena titik geokodenya ambigu atau tidak konsisten dengan jarak garis lurus (daftarnya ada di file referensi).
- Koordinat tempat adalah titik pusat kota/destinasi (±1-2 km).

**Waktu tempuh** selalu lebih tidak pasti daripada jarak: kecepatan rata-rata tiap ruas (25-55 km/jam) adalah asumsi, bukan data lalu lintas. Kemacetan Kuta-Seminyak-Canggu, jalan tertutup, dan upacara adat tidak diperhitungkan.

**Tidak dimodelkan:** jalan tol Bali Mandara dan tol Gilimanuk-Mengwi, penyeberangan ke Nusa Penida/Lembongan/Lombok, dan jalan kecil di luar jaringan utama (pada mode OSM, jalan di bawah kelas tersier).

## Bagaimana cara kerjanya

| Algoritma | Strategi | Hasil optimal? | Catatan |
|-----------|----------|----------------|---------|
| BFS | Menjelajah per lapisan | Hanya untuk jumlah ruas paling sedikit | Mengabaikan jarak dan waktu |
| Dijkstra | Selalu perluas simpul dengan biaya terkecil | Ya | Menjelajah ke segala arah |
| A\* | Dijkstra + tebakan sisa biaya (heuristik) | Ya | Lebih sedikit simpul diperiksa |

**Heuristik A\*** memakai jarak garis lurus (haversine) ke tujuan; untuk kriteria waktu, garis lurus dibagi kecepatan tertinggi di peta. Heuristik ini *admissible* sehingga A\* dijamin seoptimal Dijkstra. Ini diverifikasi di unit test, termasuk bahwa tidak ada ruas jalan yang lebih pendek dari garis lurusnya.

Contoh (`python main.py "Bandara Ngurah Rai" Tulamben -b`): BFS memilih lewat Kintamani (197 km) karena ruasnya paling sedikit, sedangkan Dijkstra dan A\* memilih jalur timur 113 km. A\* memeriksa 25 simpul, Dijkstra 33.

## Struktur proyek

```
pencari-rute-cerdas/
├── app.py                    # antarmuka web (Streamlit)
├── main.py                   # titik masuk CLI
├── requirements.txt          # streamlit, plotly (hanya untuk web)
├── rute_cerdas/
│   ├── graf.py               # graf berarah, haversine, geometri rute
│   ├── algoritma.py          # BFS, Dijkstra, A*
│   ├── validasi.py           # perbandingan dengan jarak referensi
│   ├── osm.py                # pembangun graf dari data OpenStreetMap
│   └── cli.py
├── scripts/ambil_data_osm.py # unduh jalan Bali dari OSM
├── data/
│   ├── bali.json             # 35 tempat + 60 ruas jalan
│   └── referensi_jarak.json  # jarak pembanding dari sumber publik
├── tests/                    # 22 unit test
├── docs/                     # screenshot
└── .github/workflows/        # CI otomatis
```

## Menjalankan tes

```bash
python -m unittest discover -s tests -v
```

Mencakup: A\* seoptimal Dijkstra untuk semua pasangan tempat (jarak dan waktu), heuristik admissible, kewajaran rasio jalan/garis lurus, graf terhubung, galat terhadap referensi, jalan searah, dan seluruh pipeline pembangun graf OSM.

## Lisensi dan atribusi

Kode: MIT (lihat [LICENSE](LICENSE)). Data jalan hasil `ambil_data_osm.py` berasal dari **OpenStreetMap contributors** dan berlisensi [ODbL](https://www.openstreetmap.org/copyright); tampilkan atribusi jika dipublikasikan.

## Ide pengembangan

- Tambah tol dan penyeberangan ke Nusa Penida/Lembongan
- Kriteria biaya tol atau BBM, atau waktu berbeda menurut jam (macet Kuta-Canggu)
- Rute melewati beberapa titik (Traveling Salesman untuk itinerari wisata)
