"""Uji otomatis tampilan dasar aplikasi. Jalankan: python tests/cek_app.py"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
from streamlit.testing.v1 import AppTest  # noqa: E402

at = AppTest.from_file(str(BASE / "app.py"), default_timeout=30).run()
assert not at.exception, at.exception
assert any("Pelajari dasar fotografi" in m.value for m in at.markdown), "Judul Beranda tidak tampil"
print("LULUS Beranda tampil tanpa error")

# Nama kosong -> peringatan
at.button[0].click().run()
assert any("Isi nama" in w.value for w in at.warning), "Peringatan nama kosong tidak muncul"
print("LULUS Nama kosong memunculkan peringatan")

# Nama diisi -> tercatat di sesi dan pindah ke halaman Kuis
at.text_input[0].set_value("SISWA-014").run()
at.button[0].click().run()
assert at.session_state["nama"] == "SISWA-014", "Nama tidak tersimpan"
print("LULUS Nama tersimpan di sesi")
judul = [t.value for t in at.title]
print("Judul di halaman tujuan:", judul)
assert any(j.startswith("Kuis") for j in judul), "Tidak berpindah ke halaman Kuis"
print("LULUS Berpindah ke halaman Kuis")