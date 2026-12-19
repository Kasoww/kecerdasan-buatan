"""Tema tampilan (CSS) mengikuti desain Figma. Sesuaikan kode hex dengan Inspect di Figma."""
import streamlit as st

WARNA = {
    "sidebar": "#14181C",
    "aksen": "#F5A63A",
    "aksen_muda": "#FDEBCB",
    "latar": "#F4F1EB",
    "kartu": "#FFFFFF",
    "teks": "#1A1D21",
    "teks_redup": "#6B7280",
    "gelap": "#14181C",
}

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
.stApp, .stMarkdown, p, label, button, input, textarea, h1, h2, h3, h4 {{ font-family: 'Inter', sans-serif; }}
[data-testid="stIconMaterial"], .material-symbols-rounded {{ font-family: 'Material Symbols Rounded' !important; }}

/* Sidebar */
section[data-testid="stSidebar"] {{ background: {WARNA['sidebar']}; }}
section[data-testid="stSidebar"] * {{ color: #E5E7EB; }}
[data-testid="stSidebarNavLink"][aria-current="page"],
[data-testid="stSidebarNav"] a[aria-current="page"] {{
    background: {WARNA['aksen']}; border-radius: 10px;
}}
[data-testid="stSidebarNavLink"][aria-current="page"] *,
[data-testid="stSidebarNav"] a[aria-current="page"] * {{ color: {WARNA['gelap']} !important; font-weight: 600; }}

.merek {{ display:flex; align-items:center; gap:10px; padding: 4px 0 12px 0; }}
.merek .logo {{ width:34px; height:34px; border-radius:50%; background:{WARNA['aksen']};
    display:flex; align-items:center; justify-content:center; }}
.merek .logo span {{ width:14px; height:14px; border-radius:50%; background:{WARNA['gelap']}; display:block; }}
.merek b {{ font-size:1.05rem; color:#FFFFFF; display:block; line-height:1.1; }}
.merek small {{ font-size:0.7rem; color:#9CA3AF; }}
.sesi {{ background:#1D232A; border-radius:12px; padding:10px 14px; margin-top:8px; }}
.sesi small {{ color:#9CA3AF; display:block; font-size:0.7rem; }}
.sesi b {{ color:#FFFFFF; }}

/* Konten */
.lencana {{ display:inline-block; background:{WARNA['aksen_muda']}; color:#8A5A00;
    padding:3px 10px; border-radius:999px; font-size:0.75rem; font-weight:600; }}
.nomor {{ width:28px; height:28px; border-radius:50%; background:{WARNA['aksen_muda']}; color:#8A5A00;
    display:flex; align-items:center; justify-content:center; font-weight:700; font-size:0.85rem; margin-bottom:6px; }}
.langkah-label {{ color:{WARNA['aksen']}; font-size:0.72rem; font-weight:600; }}
.langkah-gelap {{ background:{WARNA['gelap']}; border-radius:14px; padding:14px 16px; color:#FFFFFF; }}
.langkah-gelap small {{ color:#D1D5DB; }}
.langkah-terang {{ background:{WARNA['kartu']}; border:1px solid #E5E7EB; border-radius:14px; padding:14px 16px; }}
.langkah-terang small {{ color:{WARNA['teks_redup']}; }}
div[data-testid="stVerticalBlockBorderWrapper"],
.st-key-hero, [class*="st-key-topik_"] {{ border-radius: 16px; background: {WARNA['kartu']}; }}
""" 


def terapkan_tema():
    st.markdown(CSS, unsafe_allow_html=True)


def merek_sidebar(nama_siswa):
    """Logo, nama aplikasi, dan kotak sesi siswa di sidebar."""
    with st.sidebar:
        st.markdown(
            '<div class="merek"><div class="logo"><span></span></div>'
            '<div><b>FotoAdaptif</b><small>Dasar Fotografi · SMK 11</small></div></div>',
            unsafe_allow_html=True,
        )
        label = "Siswa" if nama_siswa else "Sesi siswa"
        isi = nama_siswa if nama_siswa else "Belum masuk"
        st.markdown(f'<div class="sesi"><small>{label}</small><b>{isi}</b></div>', unsafe_allow_html=True)