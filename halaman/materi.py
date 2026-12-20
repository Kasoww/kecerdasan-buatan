import streamlit as st

from utils import ilustrasi
from utils.adaptasi import NAMA_TOPIK, status_topik
from utils.materi import MATERI_PATH, baca_materi
from utils.state import init_state, mulai_kuis_topik
from utils.tema import STATUS_WARNA, lencana_status

init_state()
JUDUL = {"dasar": "Penjelasan Dasar", "inti": "Materi Inti", "lanjutan": "Tantangan Lanjutan", "kunci": "Poin Kunci"}


@st.cache_data
def muat_materi():
    return baca_materi(MATERI_PATH)


def urutan_bagian(status):
    """Bagian materi yang tampil lebih dulu dan terbuka, menurut status topik (adaptasi penyajian)."""
    if status == "Ulang materi":
        return [("dasar", True), ("inti", True), ("kunci", True), ("lanjutan", False)]
    if status == "Latihan tambahan":
        return [("inti", True), ("dasar", False), ("kunci", True), ("lanjutan", False)]
    if status == "Pengayaan":
        return [("inti", True), ("lanjutan", True), ("kunci", True), ("dasar", False)]
    return [("inti", True), ("dasar", False), ("lanjutan", False), ("kunci", False)]


def teks_banner(t, status, skor, prioritas):
    if status is None:
        return "Kerjakan kuis diagnostik agar materi disesuaikan dengan kemampuanmu. Sementara ini semua bagian materi dapat kamu baca."
    s = int(skor[t - 1])
    if status == "Ulang materi":
        awal = f"Topik ini diprioritaskan karena skormu {s}." if t == prioritas else f"Skormu pada topik ini {s}."
        return f"{awal} Materi disajikan dari penjelasan dasar dengan contoh visual. Setelah selesai, kerjakan kuis topik agar rekomendasi diperbarui."
    if status == "Latihan tambahan":
        return f"Skormu pada topik ini {s}. Pelajari materi inti, lalu kerjakan kuis topik untuk memperkuat pemahamanmu."
    return f"Skormu pada topik ini {s}, sudah baik. Materi inti ringkas dan tantangan lanjutan disiapkan untukmu."


def lencana_topik(t, prioritas, status):
    if status is None:
        return ""
    if t == prioritas:
        w = STATUS_WARNA["Ulang materi"]
        return (f'<span style="background:{w["bg"]};color:{w["teks"]};padding:3px 10px;border-radius:999px;'
                f'font-size:0.75rem;font-weight:600">Prioritas</span>')
    return lencana_status(status)


st.markdown(
    '<div style="color:#B7791F;font-weight:600;font-size:0.75rem;letter-spacing:0.05em">MATERI</div>',
    unsafe_allow_html=True,
)
st.title("Modul dasar fotografi")
st.write("Pilih topik, baca penjelasannya, lalu kerjakan kuis topik.")

if not MATERI_PATH.exists():
    st.error(f"Berkas materi tidak ditemukan: {MATERI_PATH.name}. Letakkan berkas Word materi di folder data.")
    st.stop()

materi = muat_materi()["topik"]
skor = st.session_state["skor_topik"]
rek = st.session_state["rekomendasi"]
prioritas = rek["topik_prioritas"] if rek else None
status = {t: (status_topik(skor[t - 1]) if skor else None) for t in range(1, 6)}
aktif = st.session_state["topik_aktif"] or prioritas or 1

kolom_daftar, kolom_isi = st.columns([1, 2.4])

with kolom_daftar:
    gaya = []
    for t in range(1, 6):
        pilih = t == aktif
        with st.container(key=f"itemtopik_{t}"):
            if st.button(f"{t}. {NAMA_TOPIK[t]}", key=f"pilih_{t}", use_container_width=True):
                st.session_state["topik_aktif"] = t
                st.rerun()
            lencana = lencana_topik(t, prioritas, status[t])
            if lencana:
                st.markdown(f'<div style="padding:0 0 4px 12px">{lencana}</div>', unsafe_allow_html=True)
        garis, latar = ("#F5A63A", "#FFF3DC") if pilih else ("#E5E7EB", "#FFFFFF")
        gaya.append(
            f".st-key-itemtopik_{t} {{border:{'2px' if pilih else '1px'} solid {garis};border-radius:14px;background:{latar};padding:4px 2px;}}"
            f".st-key-itemtopik_{t} button {{background:transparent !important;border:none !important;justify-content:flex-start !important;}}"
            f".st-key-itemtopik_{t} button > div {{justify-content:flex-start !important;}}"
            f".st-key-itemtopik_{t} button p {{font-weight:600;text-align:left;}}"
        )
    st.markdown("<style>" + "".join(gaya) + "</style>", unsafe_allow_html=True)

with kolom_isi:
    data = materi[aktif]
    with st.container(border=True, key="materi_detail"):
        label = '<span class="lencana" style="background:#ECE9E2;color:#4B5563">Topik {} dari 5</span>'.format(aktif)
        tambahan = lencana_topik(aktif, prioritas, status[aktif])
        if aktif == prioritas:
            tambahan = tambahan.replace("Prioritas", "Prioritas untukmu")
        st.markdown(f'{label} &nbsp; {tambahan}', unsafe_allow_html=True)
        st.markdown(f"## {NAMA_TOPIK[aktif]}")
        st.write("**Tujuan:** " + data["tujuan"])
        st.markdown(
            f'<div style="background:#FDEBCB;border-radius:12px;padding:12px 16px;color:#7A4B00;margin:8px 0">'
            f'🎯 {teks_banner(aktif, status[aktif], skor, prioritas)}</div>',
            unsafe_allow_html=True,
        )
        for bagian, buka in urutan_bagian(status[aktif]):
            if not data[bagian]:
                continue
            with st.expander(JUDUL[bagian], expanded=buka):
                st.markdown(data[bagian], unsafe_allow_html=True)
                for html in ilustrasi.visual(aktif, bagian):
                    st.markdown(html, unsafe_allow_html=True)
        if aktif == 3:
            with st.expander("Coba sendiri: simulator segitiga exposure", expanded=True):
                ilustrasi.simulator_exposure()
        b_prev, _, b_kuis = st.columns([1.2, 1.6, 1.6])
        if b_prev.button("Topik sebelumnya", disabled=(aktif == 1), key="materi_prev", use_container_width=True):
            st.session_state["topik_aktif"] = aktif - 1
            st.rerun()
        if b_kuis.button(f"Kerjakan Kuis Topik {aktif}", type="primary", key="materi_kuis", use_container_width=True):
            if skor is None:
                st.warning("Kerjakan kuis diagnostik terlebih dahulu agar kuis topik dapat memperbarui rekomendasimu.")
            else:
                mulai_kuis_topik(aktif)
                st.switch_page("halaman/kuis.py")

with st.expander("Rujukan materi"):
    st.markdown(muat_materi()["rujukan"])