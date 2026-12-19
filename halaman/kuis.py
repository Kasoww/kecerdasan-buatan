import streamlit as st

from utils import soal as modul_soal
from utils.adaptasi import NAMA_TOPIK, muat_model, rekomendasi_awal
from utils.state import init_state, reset_siswa

init_state()

NAMA_NAV = {1: "Pengenalan Fotografi", 2: "Kamera", 3: "Segitiga Exposure", 4: "Fokus dan Pencahayaan", 5: "Komposisi"}
AKSEN, GELAP = "#F5A63A", "#14181C"


@st.cache_data
def muat_soal():
    return modul_soal.muat_bank()


@st.cache_resource
def muat_model_cache():
    return muat_model()


st.markdown(
    '<div style="color:#B7791F;font-weight:600;font-size:0.75rem;letter-spacing:0.05em">KUIS</div>',
    unsafe_allow_html=True,
)
st.title("Kuis diagnostik")

# Penjaga 1: siswa harus sudah mengisi nama di Beranda
if not st.session_state["nama"]:
    st.warning("Isi nama atau kode siswa di Beranda terlebih dahulu.")
    if st.button("Ke Beranda"):
        st.switch_page("halaman/beranda.py")
    st.stop()

# Penjaga 2: kuis diagnostik hanya dikerjakan sekali per sesi
if st.session_state["skor_diagnostik"] is not None:
    st.success("Kuis diagnostik sudah dikerjakan. Hasilnya sudah dibaca oleh model.")
    kiri, kanan = st.columns(2)
    if kiri.button("Lihat Hasil Evaluasi", type="primary"):
        st.switch_page("halaman/hasil.py")
    if kanan.button("Kerjakan Ulang dari Awal"):
        reset_siswa(st.session_state["nama"])
        st.rerun()
    st.stop()

st.write("Kerjakan seluruh soal pada lima topik. Skor tiap topik menjadi masukan model AI.")

bank = muat_soal()
soal_df = modul_soal.ambil_soal(bank, "diagnostik")
soal_df = soal_df.sort_values(["topik", "id"]).reset_index(drop=True)
total = len(soal_df)
if total == 0 or set(soal_df["topik"]) != {1, 2, 3, 4, 5}:
    st.error("Bank soal diagnostik belum lengkap. Jalankan: python tests/cek_soal.py")
    st.stop()

jawaban = st.session_state["jawaban_diagnostik"]
idx = min(max(st.session_state["idx_soal"], 0), total - 1)
baris = soal_df.iloc[idx]


def kirim_jawaban():
    skor = modul_soal.skor_semua_topik(soal_df, jawaban)
    st.session_state["skor_diagnostik"] = skor
    st.session_state["skor_topik"] = list(skor)
    st.session_state["rekomendasi"] = rekomendasi_awal(muat_model_cache(), skor)
    st.switch_page("halaman/hasil.py")


kolom_soal, kolom_nav = st.columns([2, 1])

with kolom_soal:
    with st.container(border=True, key="kuis_utama"):
        atas_kiri, atas_kanan = st.columns([3, 1])
        atas_kiri.markdown(
            f'<span class="lencana">Topik {baris["topik"]} · {NAMA_TOPIK[baris["topik"]]}</span>',
            unsafe_allow_html=True,
        )
        atas_kanan.markdown(f'<div style="text-align:right"><b>Soal {idx + 1} dari {total}</b></div>', unsafe_allow_html=True)
        st.progress((idx + 1) / total)
        st.markdown(f"#### {baris['pertanyaan']}")

        opsi = {"A": baris["opsi_a"], "B": baris["opsi_b"], "C": baris["opsi_c"], "D": baris["opsi_d"]}
        huruf = list(opsi)
        tersimpan = jawaban.get(baris["id"])
        pilihan = st.radio(
            "Pilih satu jawaban",
            huruf,
            index=huruf.index(tersimpan) if tersimpan in huruf else None,
            format_func=lambda h: f"**{h}.**  {opsi[h]}",
            key=f"radio_{baris['id']}",
            label_visibility="collapsed",
        )
        if pilihan is not None:
            jawaban[baris["id"]] = pilihan  # disimpan segera agar tidak hilang saat pindah soal
        st.caption("Pilih satu jawaban. Semua soal harus terjawab sebelum dikirim.")

        terjawab = sum(1 for sid in soal_df["id"] if sid in jawaban)
        b_prev, b_next, _, b_kirim = st.columns([1, 1, 1, 2])
        if b_prev.button("Sebelumnya", disabled=(idx == 0), key="btn_prev"):
            st.session_state["idx_soal"] = idx - 1
            st.rerun()
        if b_next.button("Berikutnya", disabled=(idx == total - 1), key="btn_next"):
            st.session_state["idx_soal"] = idx + 1
            st.rerun()
        if b_kirim.button("Kirim Semua Jawaban", type="primary", disabled=(terjawab < total), key="btn_kirim"):
            kirim_jawaban()

with kolom_nav:
    with st.container(border=True, key="kuis_nav"):
        st.markdown("**Navigasi soal**")
        for t in range(1, 6):
            st.caption(f"Topik {t} · {NAMA_NAV[t]}")
            nomor = soal_df.index[soal_df["topik"] == t].tolist()
            for kolom, i in zip(st.columns(5), nomor):
                if kolom.button(str(i + 1), key=f"nav_{i}"):
                    st.session_state["idx_soal"] = i
                    st.rerun()
        st.markdown(
            f'<span style="font-size:0.75rem"><span style="color:{GELAP}">●</span> Terjawab &nbsp; '
            f'<span style="color:{AKSEN}">●</span> Sekarang &nbsp; <span style="color:#D1D5DB">●</span> Belum</span>',
            unsafe_allow_html=True,
        )
        if terjawab < total:
            st.error(f"{terjawab} dari {total} soal terjawab. Masih ada soal yang belum dijawab.")
        else:
            st.success(f"Semua {total} soal sudah terjawab. Kamu bisa mengirim jawaban.")

# Warna tombol nomor soal: hitam = terjawab, oranye = sekarang, putih = belum
aturan = []
for i, sid in enumerate(soal_df["id"]):
    if i == idx:
        bg, fg, garis = AKSEN, GELAP, AKSEN
    elif sid in jawaban:
        bg, fg, garis = GELAP, "#FFFFFF", GELAP
    else:
        bg, fg, garis = "#FFFFFF", "#6B7280", "#D1D5DB"
    aturan.append(
        f".st-key-nav_{i} button {{border-radius:50% !important;width:36px;height:36px;min-height:36px;padding:0;"
        f"background:{bg} !important;border:1.5px solid {garis} !important;}}"
        f".st-key-nav_{i} button p {{color:{fg} !important;font-weight:600;}}"
    )
st.markdown("<style>" + "".join(aturan) + "</style>", unsafe_allow_html=True)