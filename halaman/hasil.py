import streamlit as st

from utils.adaptasi import NAMA_TOPIK, POLA_INFO, muat_model, rekomendasi_awal
from utils.state import init_state
from utils.tema import STATUS_WARNA, lencana_status

init_state()


@st.cache_resource
def muat_model_cache():
    return muat_model()


def kartu(label, lencana, judul, isi, gelap=False, ukuran="2rem"):
    latar = "#14181C" if gelap else "#FFFFFF"
    teks = "#FFFFFF" if gelap else "#1A1D21"
    redup = "#D1D5DB" if gelap else "#6B7280"
    warna_lencana = "background:#2A3038;color:#F5A63A" if gelap else "background:#FDEBCB;color:#8A5A00"
    return (
        f'<div style="background:{latar};border:1px solid #E5E7EB;border-radius:16px;padding:18px 20px;min-height:11rem;box-sizing:border-box">'
        f'<div style="display:flex;justify-content:space-between;align-items:center;gap:8px">'
        f'<span style="color:{redup};font-size:0.85rem">{label}</span>'
        f'<span style="{warna_lencana};padding:2px 10px;border-radius:999px;font-size:0.7rem;font-weight:600">{lencana}</span></div>'
        f'<div style="color:{teks};font-size:{ukuran};font-weight:700;margin:10px 0 6px 0;line-height:1.2">{judul}</div>'
        f'<div style="color:{redup};font-size:0.85rem">{isi}</div></div>'
    )


st.markdown(
    '<div style="color:#B7791F;font-weight:600;font-size:0.75rem;letter-spacing:0.05em">HASIL EVALUASI</div>',
    unsafe_allow_html=True,
)
st.title("Hasil kuis diagnostik")

if not st.session_state["nama"]:
    st.warning("Isi nama atau kode siswa di Beranda terlebih dahulu.")
    if st.button("Ke Beranda"):
        st.switch_page("halaman/beranda.py")
    st.stop()

skor = st.session_state["skor_diagnostik"]
if skor is None:
    st.info("Kuis diagnostik belum dikerjakan. Kerjakan kuis terlebih dahulu agar model dapat membaca skormu.")
    if st.button("Mulai Kuis Diagnostik", type="primary"):
        st.switch_page("halaman/kuis.py")
    st.stop()

# Model dijalankan pada skor diagnostik (bukan skor terbaru) agar halaman ini tetap menunjukkan hasil awal
hasil = rekomendasi_awal(muat_model_cache(), skor)
prioritas = hasil["topik_prioritas"]
kandidat = POLA_INFO[hasil["pola"]]["topik"]

st.caption(f"Skor tiap topik dan keluaran model AI untuk {st.session_state['nama']}.")

c1, c2, c3 = st.columns(3)
c1.markdown(kartu("Kategori kemampuan", "Decision Tree", hasil["kategori"], hasil["jalur_awal"]), unsafe_allow_html=True)
if hasil["pola"] == "seimbang":
    isi_pola = "Tidak ada kelompok topik yang menonjol lemah. Lihat skor tiap topik pada tabel di bawah."
else:
    isi_pola = "Perlu perhatian pada " + " dan ".join(f"topik {t}" for t in kandidat) + "."
c2.markdown(kartu("Pola penguasaan topik", "Decision Tree", hasil["nama_pola"], isi_pola, ukuran="1.4rem"), unsafe_allow_html=True)
if prioritas is None:
    c3.markdown(
        kartu("Topik prioritas", "Dari pola dan skor", "Tidak ada", "Semua topik sudah berada pada tingkat pengayaan.", gelap=True),
        unsafe_allow_html=True,
    )
else:
    c3.markdown(
        kartu("Topik prioritas", "Dari pola dan skor", NAMA_TOPIK[prioritas],
              "Diletakkan paling awal dalam urutan belajar.", gelap=True, ukuran="1.4rem"),
        unsafe_allow_html=True,
    )

# Tabel skor per topik
baris_html = ""
by_topik = {u["topik"]: u for u in hasil["urutan"]}
for t in range(1, 6):
    u = by_topik[t]
    w = STATUS_WARNA[u["status"]]
    sorot = "background:#FFF8EC;outline:1.5px solid #F5A63A;" if t == prioritas else ""
    baris_html += (
        f'<tr style="{sorot}">'
        f'<td style="padding:14px 10px;font-weight:600;border-radius:10px 0 0 10px">{t}. {NAMA_TOPIK[t]}</td>'
        f'<td style="padding:14px 10px;font-weight:700;color:{w["bar"] if u["status"] != "Latihan tambahan" else "#B7791F"}">{int(u["skor"])}</td>'
        f'<td style="padding:14px 10px;width:36%"><div style="background:#ECE9E2;border-radius:999px;height:10px">'
        f'<div style="width:{u["skor"]}%;background:{w["bar"]};height:10px;border-radius:999px"></div></div></td>'
        f'<td style="padding:14px 10px;border-radius:0 10px 10px 0">{lencana_status(u["status"])}</td></tr>'
    )
st.markdown(
    '<div style="background:#FFFFFF;border:1px solid #E5E7EB;border-radius:16px;padding:18px 20px;margin-top:14px;overflow-x:auto">'
    '<div style="font-weight:700;font-size:1.05rem;margin-bottom:6px">Skor per topik</div>'
    '<table style="width:100%;min-width:520px;border-collapse:separate;border-spacing:0 4px">'
    '<tr style="color:#6B7280;font-size:0.8rem"><th style="text-align:left;padding:4px 10px">Topik</th>'
    '<th style="text-align:left;padding:4px 10px">Skor</th><th style="text-align:left;padding:4px 10px">Penguasaan</th>'
    f'<th style="text-align:left;padding:4px 10px">Status</th></tr>{baris_html}</table></div>',
    unsafe_allow_html=True,
)

# Masukan model: bukti bahwa skor benar-benar diproses model
chip = "".join(
    f'<span style="background:#FFFFFF;border:1px solid #E5E7EB;border-radius:8px;padding:3px 10px;margin-right:8px;'
    f'font-size:0.85rem">T{t} <b>{int(skor[t - 1])}</b></span>'
    for t in range(1, 6)
)
st.markdown(
    f'<div style="background:#FBF9F5;border:1px solid #E5E7EB;border-radius:14px;padding:12px 16px;margin-top:14px">'
    f'<b style="margin-right:10px">Masukan model</b>{chip}<span style="color:#6B7280">→ diproses oleh Decision Tree</span></div>',
    unsafe_allow_html=True,
)

st.write("")
_, kanan = st.columns([3, 1])
if kanan.button("Lihat Rekomendasi", type="primary", use_container_width=True):
    st.switch_page("halaman/rekomendasi.py")