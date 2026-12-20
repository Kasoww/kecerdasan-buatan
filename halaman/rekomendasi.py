import streamlit as st

from utils.adaptasi import AMBANG_LATIHAN, AMBANG_PENGAYAAN, NAMA_TOPIK
from utils.state import init_state
from utils.tema import lencana_status

init_state()

st.markdown(
    '<div style="color:#B7791F;font-weight:600;font-size:0.75rem;letter-spacing:0.05em">REKOMENDASI</div>',
    unsafe_allow_html=True,
)
st.title("Rekomendasi belajar")

if not st.session_state["nama"]:
    st.warning("Isi nama atau kode siswa di Beranda terlebih dahulu.")
    if st.button("Ke Beranda"):
        st.switch_page("halaman/beranda.py")
    st.stop()

rek = st.session_state["rekomendasi"]
if rek is None:
    st.info("Rekomendasi belum tersedia. Kerjakan kuis diagnostik terlebih dahulu.")
    if st.button("Mulai Kuis Diagnostik", type="primary"):
        st.switch_page("halaman/kuis.py")
    st.stop()

st.write("Jalur belajar disusun dari keluaran model dan skor kuismu.")

riwayat = st.session_state["riwayat_kuis_topik"]
prioritas = rek["topik_prioritas"]
judul_jalur = "JALUR BELAJAR TERBARU" if riwayat else "JALUR BELAJAR AWAL"
if prioritas:
    keterangan = f"Topik {prioritas} diprioritaskan dan diletakkan paling awal dalam urutan belajar."
else:
    keterangan = "Semua topik sudah berada pada tingkat pengayaan. Lanjutkan dengan tantangan lanjutan."
chip = lambda teks, warna: (  # noqa: E731
    f'<span style="background:#222831;color:{warna};padding:4px 12px;border-radius:999px;font-size:0.8rem;'
    f'font-weight:600;white-space:nowrap">{teks}</span>'
)
chips = chip(f"Decision Tree: {rek['kategori']}", "#FDEBCB") + chip(f"Pola: {rek['nama_pola']}", "#E5E7EB")
if prioritas:
    chips += chip(f"Prioritas: {NAMA_TOPIK[prioritas]}", "#F5A63A")
st.markdown(
    f'<div style="background:#14181C;border-radius:18px;padding:22px 26px;display:flex;justify-content:space-between;'
    f'align-items:center;gap:20px;flex-wrap:wrap">'
    f'<div style="flex:1;min-width:260px"><div style="color:#F5A63A;font-size:0.75rem;font-weight:600;letter-spacing:0.05em">{judul_jalur}</div>'
    f'<div style="color:#FFFFFF;font-size:1.7rem;font-weight:700;margin:6px 0">{rek["jalur_awal"]}</div>'
    f'<div style="color:#D1D5DB;font-size:0.9rem">{keterangan}</div></div>'
    f'<div style="display:flex;flex-direction:column;gap:8px;align-items:flex-end">{chips}</div></div>',
    unsafe_allow_html=True,
)

if riwayat:
    r = riwayat[-1]
    st.markdown(
        f'<div style="background:#DDF3E7;border-radius:12px;padding:10px 16px;margin-top:12px;color:#1B7F4B;font-size:0.9rem">'
        f'Kuis topik terakhir: {NAMA_TOPIK[r["topik"]]}, skor {int(r["skor"])} (sebelumnya {int(r["sebelum"])}). '
        f'Urutan di bawah sudah diperbarui.</div>',
        unsafe_allow_html=True,
    )

st.markdown(
    '<div style="display:flex;justify-content:space-between;align-items:center;margin:22px 0 8px 0">'
    '<span style="font-size:1.3rem;font-weight:700">Urutan belajar untukmu</span>'
    '<span style="background:#DCE8F7;color:#2B6CB0;padding:4px 12px;border-radius:999px;font-size:0.8rem;font-weight:600">'
    "Diperbarui setelah setiap kuis topik</span></div>",
    unsafe_allow_html=True,
)

gaya = []
for i, u in enumerate(rek["urutan"]):
    t = u["topik"]
    sorot = i == 0 and prioritas == t
    with st.container(key=f"baris_{i}"):
        k_no, k_isi, k_skor, k_status, k_tombol = st.columns([0.6, 4.2, 1.1, 1.9, 1.7], vertical_alignment="center")
        k_no.markdown(
            f'<div style="width:34px;height:34px;border-radius:50%;background:{"#F5A63A" if sorot else "#ECE9E2"};'
            f'display:flex;align-items:center;justify-content:center;font-weight:700">{i + 1}</div>',
            unsafe_allow_html=True,
        )
        k_isi.markdown(
            f'<div style="font-weight:700">Topik {t} · {u["nama"]}</div>'
            f'<div style="color:#6B7280;font-size:0.85rem">{u["tindak_lanjut"]}</div>',
            unsafe_allow_html=True,
        )
        k_skor.markdown(f'<span style="color:#6B7280">Skor {int(u["skor"])}</span>', unsafe_allow_html=True)
        k_status.markdown(lencana_status(u["status"]), unsafe_allow_html=True)
        if k_tombol.button("Buka Materi", key=f"buka_{t}", type="primary" if i == 0 else "secondary", use_container_width=True):
            st.session_state["topik_aktif"] = t
            st.switch_page("halaman/materi.py")
    garis, latar = ("#F5A63A", "#FFF8EC") if sorot else ("#E5E7EB", "#FFFFFF")
    gaya.append(
        f".st-key-baris_{i} {{border:{'2px' if sorot else '1px'} solid {garis};border-radius:14px;background:{latar};padding:12px 16px;}}"
    )
st.markdown("<style>" + "".join(gaya) + "</style>", unsafe_allow_html=True)

st.markdown(
    '<div style="background:#E8F0FB;border-radius:12px;padding:12px 16px;margin-top:14px;display:flex;gap:10px;'
    'align-items:center;flex-wrap:wrap"><span style="color:#2B6CB0;font-weight:600;font-size:0.9rem">Tindak lanjut kuis topik</span>'
    f'<span style="background:#FFFFFF;border-radius:999px;padding:3px 12px;color:#1B7F4B;font-size:0.8rem;font-weight:600">{AMBANG_PENGAYAAN} atau lebih: pengayaan</span>'
    f'<span style="background:#FFFFFF;border-radius:999px;padding:3px 12px;color:#8A5A00;font-size:0.8rem;font-weight:600">{AMBANG_LATIHAN} sampai {AMBANG_PENGAYAAN - 1}: latihan tambahan</span>'
    f'<span style="background:#FFFFFF;border-radius:999px;padding:3px 12px;color:#B42318;font-size:0.8rem;font-weight:600">Di bawah {AMBANG_LATIHAN}: ulang materi</span></div>',
    unsafe_allow_html=True,
)