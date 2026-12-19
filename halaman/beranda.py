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
    4: "Ketajaman dan karakter cahaya",
    5: "Simetri, asimetri, posisi objek",
}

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
        if gambar.exists():
            st.image(str(gambar))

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