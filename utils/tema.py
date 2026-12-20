"""Tema tampilan (CSS) mengikuti desain Figma. Sesuaikan kode hex dengan Inspect di Figma."""
import streamlit as st
from utils.konfigurasi import NAMA_APLIKASI, SUBJUDUL

WARNA = {
    "sidebar": "#14181C",
    "sidebar_kotak": "#1D232A",
    "aksen": "#F5A63A",
    "aksen_gelap": "#E8952A",
    "aksen_muda": "#FDEBCB",
    "latar": "#F4F1EB",
    "kartu": "#FFFFFF",
    "kartu_redup": "#FBF9F5",
    "garis": "#E5E7EB",
    "teks": "#1A1D21",
    "teks_redup": "#6B7280",
    "gelap": "#14181C",
}

CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
.stApp, .stApp * {{ font-family: 'Inter', sans-serif; }}
[data-testid="stIconMaterial"], .material-symbols-rounded {{ font-family: 'Material Symbols Rounded' !important; }}

/* Ruang konten */
.block-container {{ padding-top: 2.2rem !important; padding-bottom: 2rem; }}
header[data-testid="stHeader"] {{ background: transparent; }}
h1 {{ font-size: 2rem !important; font-weight: 700 !important; letter-spacing: -0.01em; padding: 0.2rem 0 0.3rem 0 !important; }}
h2 {{ font-size: 1.7rem !important; font-weight: 700 !important; letter-spacing: -0.01em; }}
h3 {{ font-size: 1.3rem !important; font-weight: 700 !important; }}


/* Kartu berlatar putih */
div[data-testid="stVerticalBlockBorderWrapper"],
.st-key-hero, [class*="st-key-topik_"], .st-key-kuis_utama, .st-key-kuis_nav {{
    border-radius: 16px; background: {WARNA['kartu']};
}}
[class*="st-key-topik_"] {{ min-height: 11rem; }}

/* Tombol */
button[kind="primary"] {{
    background: {WARNA['aksen']}; border: 1px solid {WARNA['aksen']}; border-radius: 10px;
}}
button[kind="primary"]:hover:not(:disabled) {{ background: {WARNA['aksen_gelap']}; border-color: {WARNA['aksen_gelap']}; }}
button[kind="primary"] p {{ color: {WARNA['gelap']} !important; font-weight: 600; }}
button[kind="primary"]:disabled {{ background: #F9DDB0 !important; border-color: #F9DDB0 !important; opacity: 1; }}
button[kind="primary"]:disabled p {{ color: #9A7B4F !important; }}
h4 {{ font-size: 1.25rem !important; font-weight: 600 !important; }}
button[kind="secondary"] {{
    background: #FFFFFF; border: 1.5px solid #D1D5DB; border-radius: 10px;
}}
button[kind="secondary"] p {{ color: {WARNA['teks']}; font-weight: 600; }}

/* Pilihan jawaban sebagai kartu */
[data-testid="stElementContainer"]:has([data-testid="stRadio"]),
[data-testid="stRadio"],
[data-testid="stRadio"] > div,
[data-testid="stRadio"] div:has(> div[role="radiogroup"]),
[data-testid="stRadio"] div[role="radiogroup"] {{ width: 100% !important; }}
[data-testid="stRadio"] div[role="radiogroup"] {{ gap: 10px; align-items: stretch; }}
[data-testid="stRadio"] div[role="radiogroup"] label {{
    width: 100% !important; box-sizing: border-box; border: 1px solid {WARNA['garis']}; border-radius: 12px;
    padding: 14px 16px; background: {WARNA['kartu_redup']}; margin: 0;
}}
[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) {{
    background: {WARNA['aksen_muda']}; border-color: {WARNA['aksen']};
}}

/* Tabel buatan sendiri tanpa garis bawaan */
[data-testid="stMarkdownContainer"] table,
[data-testid="stMarkdownContainer"] th,
[data-testid="stMarkdownContainer"] td {{ border: none !important; }}

/* Tabel materi */
table.tabel-materi {{ width: 100%; border-collapse: separate; border-spacing: 0; font-size: 0.92rem; }}
table.tabel-materi th {{ background: #FBF9F5; text-align: left; padding: 8px 10px; }}
table.tabel-materi td {{ padding: 8px 10px; vertical-align: top; }}
table.tabel-materi tr:nth-child(even) td {{ background: #FBF9F5; }}

/* Sidebar */
section[data-testid="stSidebar"] {{ background: {WARNA['sidebar']}; will-change: transform; }}
section[data-testid="stSidebar"] * {{ color: #E5E7EB; }}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {{ gap: 0.35rem; }}
[class*="st-key-menu_"] button {{
    justify-content: flex-start !important; border-radius: 10px; box-shadow: none; padding: 0.55rem 0.8rem;
}}
[class*="st-key-menu_"] button > div {{ justify-content: flex-start !important; width: 100%; }}
[class*="st-key-menu_"] button p {{ font-weight: 500; text-align: left; }}
.st-key-sesi_siswa {{ position: fixed; bottom: 1.2rem; left: 1.65rem; width: calc(100% - 3.3rem) !important; }}

.merek {{ display:flex; align-items:center; gap:10px; padding: 4px 0 18px 0; }}
.merek .logo {{ width:34px; height:34px; border-radius:50%; background:{WARNA['aksen']};
    display:flex; align-items:center; justify-content:center; }}
.merek .logo span {{ width:14px; height:14px; border-radius:50%; background:{WARNA['gelap']}; display:block; }}
.merek b {{ font-size:1.05rem; color:#FFFFFF !important; display:block; line-height:1.1; }}
.merek small {{ font-size:0.7rem; color:#9CA3AF !important; }}
.sesi {{ background:{WARNA['sidebar_kotak']}; border-radius:12px; padding:10px 14px; }}
.sesi small {{ color:#9CA3AF !important; display:block; font-size:0.7rem; }}
.sesi b {{ color:#FFFFFF !important; }}

/* Konten */
.lencana {{ display:inline-block; background:{WARNA['aksen_muda']}; color:#8A5A00;
    padding:3px 10px; border-radius:999px; font-size:0.75rem; font-weight:600; }}
.nomor {{ width:28px; height:28px; border-radius:50%; background:{WARNA['aksen_muda']}; color:#8A5A00;
    display:flex; align-items:center; justify-content:center; font-weight:700; font-size:0.85rem; margin-bottom:6px; }}
.langkah-label {{ color:{WARNA['aksen']}; font-size:0.72rem; font-weight:600; }}
.langkah-gelap {{ background:{WARNA['gelap']}; border-radius:14px; padding:14px 16px; color:#FFFFFF; }}
.langkah-gelap small {{ color:#D1D5DB; }}
.langkah-terang {{ background:{WARNA['kartu']}; border:1px solid {WARNA['garis']}; border-radius:14px; padding:14px 16px; }}
.langkah-terang small {{ color:{WARNA['teks_redup']}; }}

/* Grid kartu dan baris langkah pada materi */
.kisi {{ display: grid; grid-template-columns: repeat(var(--k), 1fr); gap: 10px; }}
.langkah-baris {{ display: flex; gap: 8px; align-items: stretch; }}

/* Panel navigasi soal tetap satu baris lima nomor, juga di ponsel */
.st-key-kuis_nav [data-testid="stHorizontalBlock"] {{ flex-wrap: nowrap !important; }}
.st-key-kuis_nav [data-testid="stColumn"], .st-key-kuis_nav [data-testid="column"] {{
    min-width: 0 !important; flex: 1 1 0 !important; width: auto !important;
}}

/* Tampilan ponsel */
@media (max-width: 640px) {{
    .block-container {{ padding-left: 1rem !important; padding-right: 1rem !important; padding-top: 1.2rem !important; }}
    h1 {{ font-size: 1.6rem !important; }}
    h2 {{ font-size: 1.35rem !important; }}
    table.tabel-materi, table.tabel-materi tbody, table.tabel-materi tr, table.tabel-materi td {{ display: block; width: 100%; }}
    table.tabel-materi thead {{ display: none; }}
    table.tabel-materi tr {{ background: #FBF9F5 !important; border: 1px solid #E5E7EB; border-radius: 12px; padding: 10px 12px; margin-bottom: 10px; }}
    table.tabel-materi td {{ padding: 3px 0; background: transparent !important; }}
    table.tabel-materi td:first-child {{ font-weight: 700; font-size: 1rem; padding-bottom: 6px; }}
    table.tabel-materi td:not(:first-child)::before {{ content: attr(data-label) ": "; color: #6B7280; font-weight: 600; }}
    .kisi {{ grid-template-columns: repeat(2, 1fr); }}
    .kisi[style*="--k:3"] {{ grid-template-columns: 1fr; }}
    .langkah-baris {{ flex-direction: column; }}
    .langkah-baris .panah {{ transform: rotate(90deg); }}
}}
</style>
"""


def terapkan_tema():
    st.markdown(CSS, unsafe_allow_html=True)


def bangun_sidebar(daftar_halaman, halaman_aktif, nama_siswa):
    """Sidebar sesuai Figma: logo di atas, menu, lalu kotak sesi siswa di bawah."""
    aturan = []
    with st.sidebar:
        st.markdown(
            '<div class="merek"><div class="logo"><span></span></div>'
            f'<div><b>{NAMA_APLIKASI}</b><small>{SUBJUDUL}</small></div></div>',
            unsafe_allow_html=True,
        )
        for i, h in enumerate(daftar_halaman):
            if st.button(h.title, key=f"menu_{i}", icon=h.icon, use_container_width=True):
                st.switch_page(h)
            if h.title == halaman_aktif.title:
                aturan.append(
                    f".st-key-menu_{i} button, .st-key-menu_{i} button:hover {{background:{WARNA['aksen']} !important;"
                    f"border:none !important;}}"
                    f".st-key-menu_{i} button * {{color:{WARNA['gelap']} !important;font-weight:600;}}"
                )
            else:
                aturan.append(
                    f".st-key-menu_{i} button {{background:transparent !important;border:none !important;}}"
                    f".st-key-menu_{i} button:hover {{background:{WARNA['sidebar_kotak']} !important;}}"
                    f".st-key-menu_{i} button * {{color:#D1D5DB !important;}}"
                )
        with st.container(key="sesi_siswa"):
            label = "Siswa" if nama_siswa else "Sesi siswa"
            isi = nama_siswa if nama_siswa else "Belum masuk"
            st.markdown(f'<div class="sesi"><small>{label}</small><b>{isi}</b></div>', unsafe_allow_html=True)
    st.markdown("<style>" + "".join(aturan) + "</style>", unsafe_allow_html=True)


STATUS_WARNA = {
    "Pengayaan": {"bar": "#2E9E6B", "bg": "#DDF3E7", "teks": "#1B7F4B"},
    "Latihan tambahan": {"bar": "#F5A63A", "bg": "#FDEBCB", "teks": "#8A5A00"},
    "Ulang materi": {"bar": "#D64545", "bg": "#FBDADA", "teks": "#B42318"},
}


def lencana_status(status):
    """HTML lencana kecil untuk status topik (Pengayaan, Latihan tambahan, Ulang materi)."""
    w = STATUS_WARNA[status]
    return (
        f'<span style="background:{w["bg"]};color:{w["teks"]};padding:3px 10px;border-radius:999px;'
        f'font-size:0.75rem;font-weight:600;white-space:nowrap">{status}</span>'
    )