"""Titik masuk aplikasi FotoAdaptif. Jalankan: streamlit run app.py"""
import streamlit as st
from utils.konfigurasi import IKON_TAB, JUDUL_TAB

from utils.state import init_state
from utils.tema import bangun_sidebar, terapkan_tema

st.set_page_config(page_title=JUDUL_TAB, page_icon=IKON_TAB, layout="wide")
init_state()
terapkan_tema()

halaman = [
    st.Page("halaman/beranda.py", title="Beranda", icon=":material/home:", default=True),
    st.Page("halaman/materi.py", title="Materi", icon=":material/menu_book:"),
    st.Page("halaman/kuis.py", title="Kuis", icon=":material/quiz:"),
    st.Page("halaman/hasil.py", title="Hasil Evaluasi", icon=":material/bar_chart:"),
    st.Page("halaman/rekomendasi.py", title="Rekomendasi", icon=":material/target:"),
]
navigasi = st.navigation(halaman, position="hidden")  # menu dibuat sendiri agar urutannya sama dengan Figma
bangun_sidebar(halaman, navigasi, st.session_state["nama"])
navigasi.run()