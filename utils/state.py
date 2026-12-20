"""State sesi siswa (disimpan di st.session_state selama aplikasi dibuka)."""
import copy

import streamlit as st

DEFAULTS = {
    "nama": "",                  # nama atau kode siswa
    "jawaban_diagnostik": {},    # {id_soal: 'A'..'D'}
    "idx_soal": 0,               # nomor soal yang sedang tampil (mulai 0)
    "skor_diagnostik": None,     # [T1..T5] setelah kuis diagnostik dikirim
    "skor_topik": None,          # [T1..T5] skor terkini (diperbarui kuis topik)
    "rekomendasi": None,         # keluaran adaptasi.susun_rekomendasi
    "topik_aktif": None,         # topik yang sedang dibuka di halaman Materi
    "riwayat_kuis_topik": [],    # daftar hasil kuis topik pada sesi ini
    "kuis_topik": None,          # nomor topik yang sedang dikuiskan (None = kuis diagnostik)
    "jawaban_topik": {},         # {id_soal: 'A'..'D'} untuk kuis topik berjalan
    "idx_topik": 0,              # nomor soal kuis topik yang sedang tampil
    "hasil_kuis_topik": None,    # hasil kuis topik yang baru selesai (untuk halaman hasil)
}


def init_state():
    for k, v in DEFAULTS.items():
        if k not in st.session_state:
            st.session_state[k] = copy.deepcopy(v)


def reset_siswa(nama):
    """Mengosongkan semua data siswa lama dan mencatat siswa baru."""
    for k, v in DEFAULTS.items():
        st.session_state[k] = copy.deepcopy(v)
    st.session_state["nama"] = nama


def sudah_diagnostik():
    return st.session_state.get("skor_diagnostik") is not None


def mulai_kuis_topik(nomor):
    """Menyiapkan kuis topik baru: jawaban dan hasil sebelumnya dikosongkan."""
    st.session_state["kuis_topik"] = nomor
    st.session_state["jawaban_topik"] = {}
    st.session_state["idx_topik"] = 0
    st.session_state["hasil_kuis_topik"] = None