"""Uji kewajaran data Bali dan akurasi terhadap jarak referensi."""
import unittest
from collections import deque
from pathlib import Path

from rute_cerdas import Graf
from rute_cerdas.validasi import muat_referensi, ringkasan, validasi

DATA = Path(__file__).resolve().parent.parent / "data" / "bali.json"


class TestDataBali(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.g = Graf.dari_json(DATA)

    def test_koordinat_di_pulau_bali(self):
        for k in self.g.kota.values():
            self.assertTrue(-8.9 <= k.lat <= -8.0 and 114.4 <= k.lon <= 115.8, k.nama)

    def test_graf_terhubung(self):
        mulai = next(iter(self.g.kota))
        lihat, antre = {mulai}, deque([mulai])
        while antre:
            for j in self.g.tetangga[antre.popleft()]:
                if j.tujuan not in lihat:
                    lihat.add(j.tujuan)
                    antre.append(j.tujuan)
        self.assertEqual(lihat, set(self.g.kota))

    def test_rasio_jalan_terhadap_garis_lurus_wajar(self):
        """Jalan nyata di Bali berkelok: rasionya sekitar 1.0-2.5 dari garis lurus."""
        for a, js in self.g.tetangga.items():
            for j in js:
                r = j.jarak_km / self.g.jarak_lurus(a, j.tujuan)
                self.assertTrue(1.0 <= r <= 2.5, f"{a}-{j.tujuan}: rasio {r:.2f}")

    def test_kecepatan_realistis(self):
        for js in self.g.tetangga.values():
            for j in js:
                self.assertTrue(15 <= j.kecepatan <= 80)


class TestAkurasi(unittest.TestCase):
    def test_galat_terhadap_referensi(self):
        g = Graf.dari_json(DATA)
        baris = validasi(g, muat_referensi()["referensi"])
        for b in baris:
            self.assertLessEqual(abs(b["galat_persen"]), 15,
                                 f"{b['asal']}->{b['tujuan']}: {b['galat_persen']}%")
        self.assertLessEqual(ringkasan(baris)["rata_rata"], 7)


if __name__ == "__main__":
    unittest.main()
