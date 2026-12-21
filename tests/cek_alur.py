"""Uji alur adaptasi penuh: Rekomendasi dan kuis topik. Jalankan: python tests/cek_alur.py"""
import logging

logging.disable(logging.WARNING)

import streamlit as st
# Import modul aplikasi lainnya di bawah sini

import logging

logging.getLogger(
    "streamlit.runtime.scriptrunner_utils.script_run_context"
).setLevel(logging.ERROR)

import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
from streamlit.testing.v1 import AppTest  # noqa: E402

from utils import adaptasi  # noqa: E402
from utils import soal as modul_soal  # noqa: E402

bank = modul_soal.muat_bank()
model = adaptasi.muat_model()
SKOR = [80.0, 60.0, 20.0, 40.0, 100.0]


def siapkan(skor=SKOR, kuis_topik=None):
    at = AppTest.from_file(str(BASE / "app.py"), default_timeout=60)
    at.session_state["nama"] = "SISWA-014"
    if skor is not None:
        at.session_state["skor_diagnostik"] = list(skor)
        at.session_state["skor_topik"] = list(skor)
        at.session_state["rekomendasi"] = adaptasi.rekomendasi_awal(model, skor)
    if kuis_topik:
        at.session_state["kuis_topik"] = kuis_topik
    at.run()
    return at


def tombol(at, label):
    return [b for b in at.button if b.label == label][0]


# 1. Halaman Rekomendasi
at = siapkan()
at.switch_page("halaman/rekomendasi.py").run()
assert not at.exception, at.exception
html = " ".join(m.value for m in at.markdown)
harapan = adaptasi.rekomendasi_awal(model, SKOR)
assert harapan["jalur_awal"] in html and adaptasi.NAMA_TOPIK[3] in html
buka = [b for b in at.button if b.label == "Buka Materi"]
assert len(buka) == 5, len(buka)
print("LULUS Rekomendasi: banner jalur, lima baris urutan, dan tombol Buka Materi tampil")
buka[0].click().run()
assert at.session_state["topik_aktif"] == 3 and any(t.value.startswith("Modul") for t in at.title)
print("LULUS Buka Materi pada baris pertama membuka materi topik prioritas (topik 3)")

# 2. Kuis topik dari halaman Materi
at = siapkan()
at.switch_page("halaman/materi.py").run()
at.session_state["topik_aktif"] = 3
at.run()
tombol(at, "Kerjakan Kuis Topik 3").click().run()
assert any(t.value == "Kuis topik 3" for t in at.title), [t.value for t in at.title]
print("LULUS Kerjakan Kuis Topik 3 dari Materi membuka kuis topik 3")


def kerjakan_kuis(topik, benar):
    at = siapkan(kuis_topik=topik)
    at.switch_page("halaman/kuis.py").run()
    assert not at.exception, at.exception
    soal_df = modul_soal.ambil_soal(bank, "topik", topik).reset_index(drop=True)
    assert len(soal_df) == 5
    for i, s in soal_df.iterrows():
        pilih = s["kunci"] if benar else ("A" if s["kunci"] != "A" else "B")
        at.radio[0].set_value(pilih).run()
        if i < 4:
            tombol(at, "Berikutnya").click().run()
    tombol(at, "Kirim Semua Jawaban").click().run()
    assert not at.exception, at.exception
    return at


# 3. Semua benar: skor 100, status Pengayaan, rekomendasi berubah
at = kerjakan_kuis(3, benar=True)
assert at.session_state["skor_topik"][2] == 100.0
h = at.session_state["hasil_kuis_topik"]
assert h["status"] == "Pengayaan" and h["sebelum"] == 20.0
assert at.session_state["rekomendasi"]["urutan"][0]["topik"] != 3
assert len(at.session_state["riwayat_kuis_topik"]) == 1
html = " ".join(m.value for m in at.markdown)
assert "Pembahasan soal" in [e.label for e in at.expander] and "Pengayaan" in html
print("LULUS Kuis topik 3 benar semua: skor 20 menjadi 100, status Pengayaan, rekomendasi diperbarui, pembahasan tampil")

# 4. Semua salah: topik tetap prioritas dan Ulang materi
at = kerjakan_kuis(3, benar=False)
h = at.session_state["hasil_kuis_topik"]
assert at.session_state["skor_topik"][2] == 0.0 and h["status"] == "Ulang materi"
assert at.session_state["rekomendasi"]["topik_prioritas"] == 3
print("LULUS Kuis topik 3 salah semua: skor 0, Ulang materi, topik 3 tetap prioritas")

# 5. Rekomendasi sesudah kuis topik menyebut hasil terakhir
at.switch_page("halaman/rekomendasi.py").run()
assert any("Kuis topik terakhir" in m.value for m in at.markdown)
assert any("JALUR BELAJAR TERBARU" in m.value for m in at.markdown)
print("LULUS Rekomendasi sesudah kuis topik menampilkan jalur terbaru dan hasil kuis terakhir")

# 6. Tanpa diagnostik: tombol kuis topik menolak dengan arahan
at = siapkan(skor=None)
at.switch_page("halaman/materi.py").run()
tombol(at, "Kerjakan Kuis Topik 1").click().run()
assert any("kuis diagnostik" in w.value for w in at.warning)
print("LULUS Tanpa kuis diagnostik, kuis topik ditolak dengan arahan")