"""Uji pembangun graf OSM memakai data buatan kecil (tanpa internet)."""
import unittest

from rute_cerdas import Graf, a_star, dijkstra, haversine
from rute_cerdas.osm import bangun_graf_dict


def node(i, lat, lon):
    return {"type": "node", "id": i, "lat": lat, "lon": lon}


def way(i, nodes, **tags):
    return {"type": "way", "id": i, "nodes": nodes, "tags": tags}


ELEMEN = [
    node(1, -8.50, 115.00), node(2, -8.50, 115.01), node(3, -8.50, 115.02), node(4, -8.50, 115.03),
    node(5, -8.49, 115.02), node(6, -8.51, 115.02), node(7, -8.50, 115.04),
    node(8, -8.60, 115.20), node(9, -8.60, 115.21), node(10, -8.55, 115.00),
    way(100, [1, 2, 3, 4], highway="primary"),                    # 1-2-3-4, simpul 2 hanya titik tengah
    way(101, [5, 3, 6], highway="secondary", maxspeed="40"),       # memotong di simpul 3
    way(102, [4, 7], highway="tertiary", oneway="yes"),            # searah 4 -> 7
    way(103, [8, 9], highway="primary"),                           # pulau terpisah -> harus dibuang
    way(104, [1, 10], highway="residential"),                      # kelas tidak diambil
]


class TestOSM(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = bangun_graf_dict(ELEMEN)
        cls.g = Graf.dari_dict(cls.d)

    def test_hanya_komponen_terbesar_dan_kelas_terpilih(self):
        self.assertEqual(len(self.d["simpul"]), 6)   # 1,3,4,5,6,7
        self.assertEqual(len(self.d["jalan"]), 5)    # 1-3, 3-4, 3-5, 3-6, 4->7

    def test_panjang_ruas_dan_geometri(self):
        ruas = [r for r in self.d["jalan"] if len(r[5]) == 1]
        self.assertEqual(len(ruas), 1)               # ruas 1-3 lewat titik tengah node 2
        km = ruas[0][2]
        self.assertAlmostEqual(km, haversine(-8.50, 115.00, -8.50, 115.01) +
                               haversine(-8.50, 115.01, -8.50, 115.02), places=3)

    def test_panjang_tidak_kurang_dari_garis_lurus(self):
        for a, js in self.g.tetangga.items():
            for j in js:
                self.assertGreaterEqual(j.jarak_km + 1e-3, self.g.jarak_lurus(a, j.tujuan))

    def test_astar_sama_dengan_dijkstra_dan_menghormati_searah(self):
        ujung, tujuan = self._cari(-8.50, 115.00), self._cari(-8.50, 115.04)
        h = a_star(self.g, ujung, tujuan)
        self.assertTrue(h.ditemukan)
        self.assertAlmostEqual(h.total_km, dijkstra(self.g, ujung, tujuan).total_km, places=6)
        self.assertFalse(a_star(self.g, tujuan, ujung).ditemukan)   # jalan searah 4 -> 7

    def test_garis_rute_mengikuti_geometri(self):
        awal, tengah = self._cari(-8.50, 115.00), self._cari(-8.50, 115.02)
        h = a_star(self.g, awal, tengah)
        garis = self.g.garis_rute(h.rute, h.ruas)
        self.assertEqual(garis, [(-8.5, 115.0), (-8.5, 115.01), (-8.5, 115.02)])

    def test_simpul_terdekat(self):
        nama, jarak = self.g.simpul_terdekat(-8.5001, 115.0001)
        self.assertEqual(nama, self._cari(-8.50, 115.00))
        self.assertLess(jarak, 0.02)

    def _cari(self, lat, lon):
        return self.g.simpul_terdekat(lat, lon)[0]


if __name__ == "__main__":
    unittest.main()
