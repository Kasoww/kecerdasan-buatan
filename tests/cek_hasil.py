"""Uji halaman Hasil Evaluasi. Jalankan: python tests/cek_hasil.py"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
from streamlit.testing.v1 import AppTest  # noqa: E402

from utils import adaptasi  # noqa: E402


def buka_hasil(skor, nama="SISWA-014"):
    at = AppTest.from_file(str(BASE / "app.py"), default_timeout=30)
    at.session_state["nama"] = nama
    if skor is not None:
        at.session_state["skor_diagnostik"] = skor
        at.session_state["skor_topik"] = list(skor)
    at.run()
    at.switch_page("halaman/hasil.py").run()
    assert not at.exception, at.exception
    return at


def semua_html(at):
    return " ".join(m.value for m in at.markdown)


# Skor campuran: topik 3 paling lemah
skor = [80.0, 60.0, 20.0, 40.0, 100.0]
at = buka_hasil(skor)
html = semua_html(at)
harapan = adaptasi.rekomendasi_awal(adaptasi.muat_model(), skor)
assert at.title[0].value == "Hasil kuis diagnostik"
assert harapan["kategori"] in html and harapan["nama_pola"] in html, "Kategori atau pola model tidak tampil"
assert adaptasi.NAMA_TOPIK[harapan["topik_prioritas"]] in html, "Topik prioritas tidak tampil"
for status in ("Ulang materi", "Latihan tambahan", "Pengayaan"):
    assert status in html, f"Status {status} tidak tampil"
assert "Masukan model" in html and "<b>100</b>" in html and "<b>20</b>" in html
print("LULUS Kartu kategori, pola, prioritas, tabel skor, dan masukan model tampil")
print("      kategori:", harapan["kategori"], "| pola:", harapan["pola"], "| prioritas: topik", harapan["topik_prioritas"])

# Semua benar -> tidak ada topik prioritas
at = buka_hasil([100.0] * 5)
assert "Semua topik sudah berada pada tingkat pengayaan" in semua_html(at)
print("LULUS Semua skor 100 -> keterangan tidak ada topik prioritas")

# Tombol menuju Rekomendasi
at = buka_hasil(skor)
[b for b in at.button if b.label == "Lihat Rekomendasi"][0].click().run()
assert any(t.value.startswith("Rekomendasi") for t in at.title)
print("LULUS Tombol Lihat Rekomendasi membuka halaman Rekomendasi")

# Belum mengerjakan kuis
at = buka_hasil(None)
assert any("belum dikerjakan" in i.value for i in at.info)
print("LULUS Belum mengerjakan kuis -> muncul arahan ke kuis diagnostik")