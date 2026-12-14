"""Antarmuka web (Streamlit) untuk Pencari Rute Cerdas Bali.

Jalankan:  streamlit run app.py
"""
import math
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from rute_cerdas import ALGORITMA, Graf
from rute_cerdas.cli import format_waktu
from rute_cerdas.validasi import muat_referensi, ringkasan, validasi

AKAR = Path(__file__).resolve().parent
DATA_KURASI = AKAR / "data" / "bali.json"
DATA_OSM = AKAR / "data" / "bali_osm.json"
LABEL = {"bfs": "BFS", "dijkstra": "Dijkstra", "astar": "A*"}
GAYA_PETA = {"Peta jalan (butuh internet)": "open-street-map", "Polos (tanpa latar)": "white-bg"}
MODE_OSM = "Jalan asli OpenStreetMap (lengkap)"
MODE_KURASI = "Jaringan kurasi (35 tempat)"

st.set_page_config(page_title="Pencari Rute Cerdas Bali", layout="wide")


@st.cache_resource
def muat_kurasi() -> Graf:
    return Graf.dari_json(DATA_KURASI)


@st.cache_resource(show_spinner="Memuat jaringan jalan OpenStreetMap...")
def muat_osm() -> Graf:
    return Graf.dari_json(DATA_OSM)


def atur_pandangan(titik: list[tuple[float, float]]) -> tuple[dict, float]:
    lat = [p[0] for p in titik]
    lon = [p[1] for p in titik]
    pusat = dict(lat=(min(lat) + max(lat)) / 2, lon=(min(lon) + max(lon)) / 2)
    rentang = max(max(lon) - min(lon), (max(lat) - min(lat)) / 0.5, 0.02)
    zoom = math.log2(632.0 / (1.8 * rentang))
    return pusat, max(7.5, min(12.0, zoom))


def gambar_peta(graf, hasil, tempat, asal, tujuan, gaya, gambar_semua_jalan):
    fig = go.Figure()

    if gambar_semua_jalan:  # jaringan kurasi: garis lurus antar tempat (skema, bukan bentuk jalan)
        lat, lon, terlihat = [], [], set()
        for a, jalan in graf.tetangga.items():
            for j in jalan:
                kunci = frozenset((a, j.tujuan))
                if kunci in terlihat:
                    continue
                terlihat.add(kunci)
                ka, kb = graf.kota[a], graf.kota[j.tujuan]
                lat += [ka.lat, kb.lat, None]
                lon += [ka.lon, kb.lon, None]
        fig.add_trace(go.Scattermap(lat=lat, lon=lon, mode="lines", hoverinfo="skip",
                                    line=dict(width=2, color="#8A94A6")))

    garis = graf.garis_rute(hasil.rute, hasil.ruas)
    if len(garis) > 1:
        fig.add_trace(go.Scattermap(lat=[p[0] for p in garis], lon=[p[1] for p in garis],
                                    mode="lines", hoverinfo="skip",
                                    line=dict(width=6, color="#E5484D")))

    # Tempat: semua sebagai titik (nama muncul saat disorot), label tetap hanya untuk asal & tujuan
    nama_rute = set(hasil.rute) if gambar_semua_jalan else set()
    daftar = []
    for nama, (lat, lon) in tempat.items():
        if nama == asal:
            daftar.append((nama, lat, lon, "#30A46C", 16, nama))
        elif nama == tujuan:
            daftar.append((nama, lat, lon, "#E5484D", 16, nama))
        elif nama in nama_rute:
            daftar.append((nama, lat, lon, "#F5A524", 11, nama))
        else:
            daftar.append((nama, lat, lon, "#3E63DD", 8, ""))
    fig.add_trace(go.Scattermap(
        lat=[d[1] for d in daftar], lon=[d[2] for d in daftar], mode="markers+text",
        marker=dict(size=[d[4] for d in daftar], color=[d[3] for d in daftar]),
        text=[d[5] for d in daftar], textposition="top right",
        hovertext=[d[0] for d in daftar], hoverinfo="text"))

    pusat, zoom = atur_pandangan(garis or [(t[0], t[1]) for t in tempat.values()])
    fig.update_layout(map=dict(style=gaya, center=pusat, zoom=zoom),
                      height=540, margin=dict(l=0, r=0, t=0, b=0), showlegend=False)
    return fig


kurasi = muat_kurasi()
tempat_kurasi = {k.nama: (k.lat, k.lon) for k in kurasi.kota.values()}
nama_tempat = sorted(tempat_kurasi)

# ---------- Sidebar ----------
with st.sidebar:
    st.header("Pengaturan")
    if DATA_OSM.exists():
        mode = st.radio("Sumber data jalan", [MODE_OSM, MODE_KURASI])
    else:
        mode = MODE_KURASI
    asal = st.selectbox("Tempat asal", nama_tempat, index=nama_tempat.index("Bandara Ngurah Rai"))
    tujuan = st.selectbox("Tempat tujuan", nama_tempat, index=nama_tempat.index("Tulamben"))
    kriteria = st.radio("Optimalkan berdasarkan", ["jarak", "waktu"],
                        format_func=lambda k: "Jarak terpendek" if k == "jarak" else "Waktu tercepat")
    algo = st.selectbox("Algoritma untuk peta", list(ALGORITMA), index=2, format_func=lambda k: LABEL[k])
    gaya_nama = st.radio("Latar peta", list(GAYA_PETA))

# ---------- Isi utama ----------
st.title("Pencari Rute Cerdas Bali")
st.write("Bandingkan **BFS**, **Dijkstra**, dan **A\\*** dalam mencari rute di Pulau Bali.")

if asal == tujuan:
    st.info("Pilih tempat asal dan tujuan yang berbeda.")
    st.stop()

pakai_osm = mode == MODE_OSM
if pakai_osm:
    graf = muat_osm()
    n_asal, d_asal = graf.simpul_terdekat(*tempat_kurasi[asal])
    n_tujuan, d_tujuan = graf.simpul_terdekat(*tempat_kurasi[tujuan])
    st.caption(f"Titik dipasangkan ke persimpangan jalan terdekat ({d_asal * 1000:.0f} m dari {asal}, "
               f"{d_tujuan * 1000:.0f} m dari {tujuan}).")
else:
    graf, n_asal, n_tujuan = kurasi, asal, tujuan

semua = {k: f(graf, n_asal, n_tujuan, kriteria) for k, f in ALGORITMA.items()}
hasil = semua[algo]

if not hasil.ditemukan:
    st.warning("Tidak ada rute yang menghubungkan kedua tempat (mungkin terhalang jalan searah).")
    st.stop()

jam, menit = divmod(round(hasil.total_menit), 60)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Jarak total", f"{hasil.total_km:.1f} km")
c2.metric("Waktu tempuh (perkiraan)", f"{jam}j {menit:02d}m")
c3.metric("Jumlah ruas", len(hasil.ruas))
c4.metric("Simpul diperiksa", hasil.simpul_diperiksa)

if pakai_osm:
    st.success(f"**{LABEL[algo]}**: rute mengikuti jalan asli OpenStreetMap ({len(hasil.ruas)} ruas).")
else:
    st.success(f"**{LABEL[algo]}**: " + " → ".join(hasil.rute))
    n_ref = sum(1 for j in hasil.ruas if j.sumber == "ref")
    st.caption(f"Dari {len(hasil.ruas)} ruas pada rute ini, {n_ref} memakai angka dari sumber publik dan "
               f"{len(hasil.ruas) - n_ref} adalah estimasi yang dikalibrasi. Lihat tab *Akurasi data*.")

tab_peta, tab_banding, tab_akurasi, tab_info = st.tabs(
    ["Peta", "Perbandingan algoritma", "Akurasi data", "Penjelasan"])

with tab_peta:
    st.plotly_chart(gambar_peta(graf, hasil, tempat_kurasi, asal, tujuan,
                                GAYA_PETA[gaya_nama], not pakai_osm), width="stretch")
    if pakai_osm:
        st.caption("Garis merah mengikuti bentuk jalan sebenarnya. Hijau = asal, merah = tujuan, biru = tempat lain.")
    else:
        st.caption("Garis lurus antar tempat hanyalah skema koneksi, bukan bentuk jalan asli. "
                   "Hijau = asal, merah = tujuan, kuning = tempat yang dilewati.")

with tab_banding:
    tabel = pd.DataFrame([{
        "Algoritma": LABEL[k],
        "Rute": " → ".join(h.rute) if not pakai_osm else f"{len(h.ruas)} ruas jalan",
        "Jarak (km)": round(h.total_km, 1),
        "Waktu": format_waktu(h.total_menit),
        "Simpul diperiksa": h.simpul_diperiksa,
    } for k, h in semua.items()])
    st.dataframe(tabel, hide_index=True, width="stretch")
    st.bar_chart(tabel.set_index("Algoritma")["Simpul diperiksa"], height=260, sort=False)
    d, a = semua["dijkstra"].simpul_diperiksa, semua["astar"].simpul_diperiksa
    if a < d:
        st.write(f"A\\* memeriksa **{a}** simpul, lebih hemat {100 * (d - a) / d:.0f}% "
                 f"dibanding Dijkstra (**{d}**), dengan hasil yang sama optimalnya.")
    else:
        st.write("Pada pasangan ini A\\* dan Dijkstra memeriksa jumlah simpul yang sama.")
    if semua["bfs"].biaya > semua["dijkstra"].biaya + 1e-9:
        st.write("BFS menghasilkan rute yang **lebih buruk**, karena hanya meminimalkan jumlah ruas, "
                 "bukan jarak atau waktu.")

with tab_akurasi:
    if pakai_osm:
        st.markdown("""
**Jarak** dihitung dari geometri jalan asli di OpenStreetMap (jumlah jarak antar titik), jadi mengikuti kelokan jalan.
**Waktu** adalah perkiraan: memakai kecepatan rata-rata per kelas jalan (misalnya jalan arteri 42 km/jam),
bukan data lalu lintas langsung. Kemacetan, jalan tertutup, dan upacara adat tidak diperhitungkan.
Hanya jalan kelas tersier ke atas yang dimuat, sehingga jalan kecil dan gang tidak ada.
""")
    else:
        ref = muat_referensi()
        baris = validasi(kurasi, ref["referensi"])
        r = ringkasan(baris)
        st.write(f"Jarak rute terpendek model dibandingkan dengan **{r['n']}** jarak tempuh dari sumber publik: "
                 f"rata-rata selisih **{r['rata_rata']:.1f}%**, selisih terbesar **{r['maks']:.1f}%**.")
        st.dataframe(pd.DataFrame([{
            "Asal": b["asal"], "Tujuan": b["tujuan"], "Referensi (km)": b["referensi_km"],
            "Model (km)": b["model_km"], "Selisih (%)": b["galat_persen"], "Sumber": b["sumber"],
        } for b in baris]), hide_index=True, width="stretch")
        st.warning(
            "Angka referensi ini juga dipakai untuk **mengkalibrasi** jarak estimasi, jadi selisih kecil di atas "
            "bukan bukti independen. Anggap jarak akurat sekitar ±10%, dan waktu tempuh kurang pasti karena "
            "kecepatan rata-rata adalah asumsi.")
        with st.expander("Data referensi yang sengaja dibuang"):
            for c in ref["dikecualikan"]:
                st.write("• " + c)

with tab_info:
    st.markdown("""
**BFS** menjelajah per lapisan dan menemukan rute dengan ruas paling sedikit. Ia tidak peduli jarak atau waktu.

**Dijkstra** selalu memperluas simpul dengan biaya terkecil lebih dulu. Hasilnya optimal, tetapi ia menjelajah ke segala arah.

**A\\*** = Dijkstra + heuristik. Ia memperkirakan sisa biaya ke tujuan dengan jarak garis lurus (haversine),
sehingga pencarian lebih terarah. Selama perkiraan itu tidak pernah melebih-lebihkan (*admissible*),
hasilnya dijamin optimal. Untuk kriteria waktu, garis lurus ditempuh dengan kecepatan tertinggi di peta.
""")
