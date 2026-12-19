"""Uji alur halaman Kuis. Jalankan: python tests/cek_kuis.py"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
from streamlit.testing.v1 import AppTest  # noqa: E402

from utils import soal as modul_soal  # noqa: E402

bank = modul_soal.muat_bank()
soal_df = modul_soal.ambil_soal(bank, "diagnostik").sort_values(["topik", "id"]).reset_index(drop=True)


SOAL_TERAKHIR = len(soal_df) - 1  # sebelum soal terakhir dijawab, tombol Kirim harus nonaktif


def tombol(at, label):
    return [b for b in at.button if b.label == label][0]


def jalankan(salah_topik=None):
    """Mengerjakan 25 soal. Semua benar, kecuali topik tertentu sengaja dijawab salah."""
    at = AppTest.from_file(str(BASE / "app.py"), default_timeout=60)
    at.session_state["nama"] = "SISWA-014"
    at.run()
    at.switch_page("halaman/kuis.py").run()
    assert not at.exception, at.exception
    assert at.title[0].value.startswith("Kuis"), "Judul halaman Kuis tidak tampil"
    for i, s in soal_df.iterrows():
        pilih = s["kunci"]
        if salah_topik is not None and s["topik"] == salah_topik:
            pilih = "A" if s["kunci"] != "A" else "B"
        if i == SOAL_TERAKHIR:
            assert tombol(at, "Kirim Semua Jawaban").disabled, "Tombol Kirim harus nonaktif sebelum semua terjawab"
        at.radio[0].set_value(pilih).run()
        if i < len(soal_df) - 1:
            tombol(at, "Berikutnya").click().run()
    assert not tombol(at, "Kirim Semua Jawaban").disabled, "Tombol Kirim harus aktif setelah semua terjawab"
    tombol(at, "Kirim Semua Jawaban").click().run()
    return at


at = jalankan()
assert at.session_state["skor_diagnostik"] == [100.0] * 5, at.session_state["skor_diagnostik"]
assert at.session_state["rekomendasi"]["topik_prioritas"] is None
print("LULUS Semua soal benar -> skor 100 di semua topik, tanpa topik prioritas")
print("LULUS Tombol Kirim nonaktif sebelum semua terjawab dan aktif sesudahnya")

at = jalankan(salah_topik=3)
skor = at.session_state["skor_diagnostik"]
assert skor == [100.0, 100.0, 0.0, 100.0, 100.0], skor
rek = at.session_state["rekomendasi"]
assert rek["topik_prioritas"] == 3 and rek["urutan"][0]["topik"] == 3, rek
print("LULUS Topik 3 dijawab salah semua -> skor", skor, "-> prioritas topik 3, pola", rek["pola"])

# Tanpa nama -> peringatan, bukan kuis
at = AppTest.from_file(str(BASE / "app.py"), default_timeout=30).run()
at.switch_page("halaman/kuis.py").run()
assert any("Isi nama" in w.value for w in at.warning)
print("LULUS Tanpa nama siswa -> muncul peringatan")