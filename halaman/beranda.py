from pathlib import Path

import streamlit as st

from utils.adaptasi import NAMA_TOPIK
from utils.state import init_state, reset_siswa, sudah_diagnostik

init_state()
BASE = Path(__file__).resolve().parent.parent

DESKRIPSI = {
    1: "Cahaya, lensa, dan sensor",
    2: "Jenis, bagian, dan fungsi",
    3: "Aperture, shutter speed, ISO",
    4: "Autofokus, fokus manual, dan arah cahaya",
    5: "Simetri, asimetri, posisi objek",
}

# Ilustrasi lensa (SVG langsung, tanpa berkas gambar)
CHIP = (
    '<rect x="{x}" y="{y}" width="{w}" height="28" rx="14" fill="#FFFFFF" stroke="#E5E7EB"/>'
    '<text x="{tx}" y="{ty}" text-anchor="middle" font-family="Inter, sans-serif" font-size="13" '
    'font-weight="600" fill="#1A1D21">{teks}</text>'
)
LENSA_SVG = (
    '<svg viewBox="0 0 360 330" xmlns="http://www.w3.org/2000/svg" '
    'style="width:100%;max-width:340px;display:block;margin:auto">'
    '<circle cx="180" cy="165" r="150" fill="#14181C"/>'
    '<circle cx="180" cy="165" r="122" fill="none" stroke="#F5A63A" stroke-width="5"/>'
    '<circle cx="180" cy="165" r="92" fill="#242A31"/>'
    '<circle cx="180" cy="165" r="56" fill="#14181C"/>'
    '<circle cx="180" cy="165" r="26" fill="#F5A63A"/>'
    '<circle cx="171" cy="156" r="7" fill="#FFFFFF"/>'
    + CHIP.format(x=38, y=52, w=62, tx=69, ty=71, teks="f/2.8")
    + CHIP.format(x=262, y=104, w=72, tx=298, ty=123, teks="1/1000")
    + CHIP.format(x=72, y=262, w=78, tx=111, ty=281, teks="ISO 100")
    + "</svg>"
)

with st.container(border=True, key="hero"):
    kiri, kanan = st.columns([3, 2], vertical_alignment="center")
    with kiri:
        st.markdown('<span class="lencana">Pembelajaran adaptif berbasis AI</span>', unsafe_allow_html=True)
        st.markdown("# Pelajari dasar fotografi sesuai kemampuanmu")
        st.write(
            "Kerjakan kuis diagnostik singkat. Aplikasi membaca skormu, lalu menyusun "
            "materi dan latihan yang paling kamu butuhkan."
        )
        nama = st.text_input("Nama atau kode siswa", value=st.session_state["nama"], placeholder="Contoh: SISWA-014")
        if st.button("Mulai Kuis Diagnostik", type="primary"):
            nama = nama.strip()
            if not nama:
                st.warning("Isi nama atau kode siswa terlebih dahulu.")
            else:
                if nama != st.session_state["nama"]:
                    reset_siswa(nama)
                elif sudah_diagnostik():
                    # siswa yang sama mengulang kuis diagnostik dari awal
                    reset_siswa(nama)
                st.switch_page("halaman/kuis.py")
        st.caption("Kuis mencakup 5 topik. Hasilnya menentukan jalur belajar awalmu.")
    with kanan:
        gambar = BASE / "assets" / "lensa.png"
        if gambar.exists():  # bila nanti ada ekspor dari Figma, gambar itu yang dipakai
            st.image(str(gambar))
        else:
            st.markdown(LENSA_SVG, unsafe_allow_html=True)

st.markdown("### Lima topik yang akan dipelajari")
for t, kolom in zip(range(1, 6), st.columns(5)):
    with kolom:
        with st.container(border=True, key=f"topik_{t}"):
            st.markdown(f'<div class="nomor">{t}</div>', unsafe_allow_html=True)
            st.markdown(f"**{NAMA_TOPIK[t]}**")
            st.caption(DESKRIPSI[t])

st.markdown("### Cara kerja pembelajaran adaptif")
LANGKAH = [
    ("Langkah 1", "Kuis Diagnostik", "Kerjakan soal pada 5 topik", False),
    ("Langkah 2", "Model AI", "Decision Tree memproses skor", True),
    ("Langkah 3", "Rekomendasi", "Jalur belajar awal dan topik prioritas", False),
    ("Langkah 4", "Belajar dan Kuis Topik", "Skor baru memperbarui rekomendasi", False),
]
for (label, judul, isi, gelap), kolom in zip(LANGKAH, st.columns(4)):
    with kolom:
        kelas = "langkah-gelap" if gelap else "langkah-terang"
        st.markdown(
            f'<div class="{kelas}"><div class="langkah-label">{label}</div><b>{judul}</b><br><small>{isi}</small></div>',
            unsafe_allow_html=True,
        )