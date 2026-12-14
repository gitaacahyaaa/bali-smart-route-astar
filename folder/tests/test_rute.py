import itertools
import unittest
from pathlib import Path

from rute_cerdas import Graf, KotaTidakDitemukan, a_star, bfs, dijkstra

DATA = Path(__file__).resolve().parent.parent / "data" / "bali.json"


class TestRute(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = Graf.dari_json(DATA)

    def test_heuristik_admissible(self):
        """Jalan nyata tidak boleh lebih pendek dari garis lurus."""
        for a, js in self.g.tetangga.items():
            for j in js:
                self.assertGreaterEqual(j.jarak_km + 1e-9, self.g.jarak_lurus(a, j.tujuan),
                                        f"{a}-{j.tujuan} lebih pendek dari garis lurus")

    def test_astar_sama_optimal_dengan_dijkstra(self):
        for kriteria in ("jarak", "waktu"):
            for a, b in itertools.permutations(self.g.kota, 2):
                d = dijkstra(self.g, a, b, kriteria)
                s = a_star(self.g, a, b, kriteria)
                self.assertAlmostEqual(d.biaya, s.biaya, places=6, msg=f"{a}->{b} {kriteria}")

    def test_astar_lebih_hemat_simpul(self):
        total_d = total_a = 0
        for a, b in itertools.permutations(self.g.kota, 2):
            total_d += dijkstra(self.g, a, b).simpul_diperiksa
            total_a += a_star(self.g, a, b).simpul_diperiksa
        self.assertLess(total_a, total_d)

    def test_bfs_ruas_paling_sedikit(self):
        for a, b in itertools.permutations(self.g.kota, 2):
            self.assertLessEqual(len(bfs(self.g, a, b).rute), len(dijkstra(self.g, a, b).rute))

    def test_rute_valid_dan_berurutan(self):
        h = a_star(self.g, "Bandara Ngurah Rai", "Tulamben")
        self.assertEqual(h.rute[0], "Bandara Ngurah Rai")
        self.assertEqual(h.rute[-1], "Tulamben")
        self.assertEqual(len(h.ruas), len(h.rute) - 1)
        for a, b, j in zip(h.rute, h.rute[1:], h.ruas):
            self.assertEqual(j.tujuan, b)
            self.assertIn(j, self.g.tetangga[a])

    def test_nama_tidak_peka_huruf(self):
        self.assertEqual(a_star(self.g, "denpasar", "UBUD").rute, ["Denpasar", "Ubud"])

    def test_asal_sama_tujuan(self):
        h = a_star(self.g, "Kuta", "kuta")
        self.assertEqual(h.rute, ["Kuta"])
        self.assertEqual(h.total_km, 0)

    def test_tempat_tidak_ada(self):
        with self.assertRaises(KotaTidakDitemukan):
            a_star(self.g, "Denpasar", "Atlantis")

    def test_kriteria_tidak_valid(self):
        with self.assertRaises(ValueError):
            a_star(self.g, "Denpasar", "Ubud", "murah")

    def test_tidak_ada_rute(self):
        g = Graf()
        g.tambah_kota("A", 0, 0)
        g.tambah_kota("B", 1, 1)
        for fungsi in (bfs, dijkstra, a_star):
            self.assertFalse(fungsi(g, "A", "B").ditemukan)

    def test_jalan_searah_dihormati(self):
        g = Graf()
        for n, (lat, lon) in {"A": (0, 0), "B": (0, 0.1)}.items():
            g.tambah_kota(n, lat, lon)
        g.tambah_jalan_searah("A", "B", 12, 40)
        self.assertTrue(a_star(g, "A", "B").ditemukan)
        self.assertFalse(a_star(g, "B", "A").ditemukan)


if __name__ == "__main__":
    unittest.main()
