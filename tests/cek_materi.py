"""Uji materi: pembacaan docx, simulator exposure, dan halaman Materi. Jalankan: python tests/cek_materi.py"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
from streamlit.testing.v1 import AppTest  # noqa: E402

from utils import ilustrasi  # noqa: E402
from utils.materi import baca_materi  # noqa: E402

# 1. Berkas Word terbaca lengkap
materi = baca_materi()["topik"]
assert sorted(materi) == [1, 2, 3, 4, 5], sorted(materi)
for n, d in materi.items():
    for k in ("tujuan", "inti", "dasar", "lanjutan", "kunci"):
        assert d[k].strip(), f"Topik {n} bagian {k} kosong"
print("LULUS Materi: 5 topik terbaca, tiap topik punya tujuan, inti, dasar, lanjutan, dan poin kunci")

# 2. Logika simulator exposure
siang = ilustrasi.SUASANA["Siang cerah di luar ruangan"]
assert ilustrasi.analisis_exposure(16, 1 / 100, 100, siang)["hasil"] == "Pas"
assert "over" in ilustrasi.analisis_exposure(1.4, 1 / 1000, 100, siang)["hasil"]
assert "under" in ilustrasi.analisis_exposure(22, 1 / 1000, 100, ilustrasi.SUASANA["Ruangan redup"])["hasil"]
bukaan_lebar = ilustrasi.analisis_exposure(2.8, 1 / 125, 100, siang)["blur_latar"]
bukaan_sempit = ilustrasi.analisis_exposure(16, 1 / 125, 100, siang)["blur_latar"]
assert bukaan_lebar > bukaan_sempit, "Bukaan lebar harus menghasilkan latar lebih blur"
assert ilustrasi.analisis_exposure(8, 1 / 15, 100, siang)["blur_gerak"] > ilustrasi.analisis_exposure(8, 1 / 500, 100, siang)["blur_gerak"]
assert ilustrasi.analisis_exposure(8, 1 / 125, 3200, siang)["noise"] > ilustrasi.analisis_exposure(8, 1 / 125, 100, siang)["noise"]
print("LULUS Simulator: pas, over, under, ruang tajam, blur gerak, dan noise bereaksi dengan benar")


# 3. Halaman Materi untuk tiap topik, dengan dan tanpa hasil diagnostik
def buka(skor=None, topik=None):
    at = AppTest.from_file(str(BASE / "app.py"), default_timeout=60)
    at.session_state["nama"] = "SISWA-014"
    if skor:
        from utils import adaptasi
        at.session_state["skor_diagnostik"] = skor
        at.session_state["skor_topik"] = list(skor)
        at.session_state["rekomendasi"] = adaptasi.rekomendasi_awal(adaptasi.muat_model(), skor)
    if topik:
        at.session_state["topik_aktif"] = topik
    at.run()
    at.switch_page("halaman/materi.py").run()
    assert not at.exception, at.exception
    return at


for n in range(1, 6):
    at = buka(topik=n)
    assert any(f"Topik {n} dari 5" in m.value for m in at.markdown), f"Topik {n} tidak tampil"
print("LULUS Halaman Materi tampil tanpa error untuk kelima topik")

at = buka(skor=[80.0, 60.0, 20.0, 40.0, 100.0], topik=3)
html = " ".join(m.value for m in at.markdown)
assert "Prioritas untukmu" in html or "Prioritas" in html
judul_expander = [e.label for e in at.expander]
assert judul_expander[0] == "Penjelasan Dasar", judul_expander  # skor 20 -> mulai dari penjelasan dasar
assert "diprioritaskan karena skormu 20" in html
print("LULUS Skor rendah: penjelasan dasar tampil lebih dulu dan banner menyebut alasan prioritas")

at = buka(skor=[100.0, 100.0, 100.0, 100.0, 100.0], topik=1)
assert at.expander[0].label == "Materi Inti" and at.expander[1].label == "Tantangan Lanjutan"
print("LULUS Skor tinggi: materi inti lalu tantangan lanjutan")

at = buka(topik=2)
[b for b in at.button if b.label == "Topik sebelumnya"][0].click().run()
assert any("Topik 1 dari 5" in m.value for m in at.markdown)
[b for b in at.button if b.label.startswith("3. ")][0].click().run()
assert any("Topik 3 dari 5" in m.value for m in at.markdown)
print("LULUS Tombol topik sebelumnya dan daftar topik berpindah dengan benar")

# 4. Tabel Word menjadi HTML berlabel (dipakai tampilan kartu di ponsel)
tabel_topik = {n: d["inti"] + d["dasar"] for n, d in materi.items()}
assert '<table class="tabel-materi">' in tabel_topik[1] and 'data-label="Contoh"' in tabel_topik[1]
assert 'data-label="Fungsi"' in tabel_topik[2] and 'data-label="Kesan"' in tabel_topik[5]
assert sum(t.count("<table") for t in tabel_topik.values()) == 6
print("LULUS Tabel materi: enam tabel Word berubah menjadi HTML berlabel untuk tampilan kartu di ponsel")
at = buka(topik=1)
assert any("tabel-materi" in m.value for m in at.markdown)
print("LULUS Tabel tampil di halaman Materi topik 1")