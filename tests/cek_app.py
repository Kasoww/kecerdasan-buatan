"""Uji otomatis tampilan dasar aplikasi. Jalankan: python tests/cek_app.py"""
import logging

logging.disable(logging.WARNING)

import streamlit as st
# Import modul aplikasi lainnya di bawah sini

import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
from streamlit.testing.v1 import AppTest  # noqa: E402


def tombol_mulai(at):
    return [b for b in at.main.button if b.label == "Mulai Kuis Diagnostik"][0]


at = AppTest.from_file(str(BASE / "app.py"), default_timeout=30).run()
assert not at.exception, at.exception
assert any("Pelajari dasar fotografi" in m.value for m in at.markdown), "Judul Beranda tidak tampil"
print("LULUS Beranda tampil tanpa error")

# Nama kosong -> peringatan
tombol_mulai(at).click().run()
assert any("Isi nama" in w.value for w in at.warning), "Peringatan nama kosong tidak muncul"
print("LULUS Nama kosong memunculkan peringatan")

# Nama diisi -> tercatat di sesi dan pindah ke halaman Kuis
at.text_input[0].set_value("SISWA-014").run()
tombol_mulai(at).click().run()
assert at.session_state["nama"] == "SISWA-014", "Nama tidak tersimpan"
print("LULUS Nama tersimpan di sesi")
judul = [t.value for t in at.title]
print("Judul di halaman tujuan:", judul)
assert any(j.startswith("Kuis") for j in judul), "Tidak berpindah ke halaman Kuis"
print("LULUS Berpindah ke halaman Kuis")

# Sidebar: lima menu sesuai urutan Figma dan dapat dipakai berpindah halaman
at = AppTest.from_file(str(BASE / "app.py"), default_timeout=30).run()
menu = [b.label for b in at.sidebar.button]
assert menu == ["Beranda", "Materi", "Kuis", "Hasil Evaluasi", "Rekomendasi"], menu
print("LULUS Sidebar berisi lima menu dengan urutan yang benar")
[b for b in at.sidebar.button if b.label == "Materi"][0].click().run()
assert any(t.value.startswith("Modul") for t in at.title)
print("LULUS Menu Materi membuka halaman Materi")