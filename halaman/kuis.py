import streamlit as st

from utils import soal as modul_soal
from utils.adaptasi import (NAMA_TOPIK, TINDAK_LANJUT, muat_model, perbarui_setelah_kuis_topik,
                            rekomendasi_awal, status_topik)
from utils.state import init_state, mulai_kuis_topik, reset_siswa
from utils.tema import lencana_status

init_state()

NAMA_NAV = {1: "Pengenalan Fotografi", 2: "Kamera", 3: "Segitiga Exposure", 4: "Fokus dan Pencahayaan", 5: "Komposisi"}
AKSEN, GELAP = "#F5A63A", "#14181C"


@st.cache_data
def muat_soal():
    return modul_soal.muat_bank()


@st.cache_resource
def muat_model_cache():
    return muat_model()


def judul_halaman(judul):
    st.markdown(
        '<div style="color:#B7791F;font-weight:600;font-size:0.75rem;letter-spacing:0.05em">KUIS</div>',
        unsafe_allow_html=True,
    )
    st.title(judul)


def tampilkan_kuis(soal_df, jawaban, kunci_idx, kirim, diagnostik):
    """Kartu soal dan panel navigasi. Dipakai bersama oleh kuis diagnostik dan kuis topik."""
    total = len(soal_df)
    idx = min(max(st.session_state[kunci_idx], 0), total - 1)
    baris = soal_df.iloc[idx]
    kolom_soal, kolom_nav = st.columns([2, 1])

    with kolom_soal:
        with st.container(border=True, key="kuis_utama"):
            atas_kiri, atas_kanan = st.columns([3, 1])
            atas_kiri.markdown(
                f'<span class="lencana">Topik {baris["topik"]} · {NAMA_TOPIK[baris["topik"]]}</span>',
                unsafe_allow_html=True,
            )
            atas_kanan.markdown(f'<div style="text-align:right"><b>Soal {idx + 1} dari {total}</b></div>', unsafe_allow_html=True)
            persen_selesai = (idx + 1) / total * 100
            st.markdown(
                f'<div style="background:#ECE9E2;border-radius:999px;height:8px;margin:6px 0 10px 0">'
                f'<div style="width:{persen_selesai}%;background:{AKSEN};height:8px;border-radius:999px"></div></div>',
                unsafe_allow_html=True,
            )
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
            b_prev, b_next, _, b_kirim = st.columns([1.2, 1.2, 2.2, 1.6])
            if b_prev.button("Sebelumnya", disabled=(idx == 0), key="btn_prev", use_container_width=True):
                st.session_state[kunci_idx] = idx - 1
                st.rerun()
            if b_next.button("Berikutnya", disabled=(idx == total - 1), key="btn_next", use_container_width=True):
                st.session_state[kunci_idx] = idx + 1
                st.rerun()
            if b_kirim.button("Kirim Semua Jawaban", type="primary", disabled=(terjawab < total), key="btn_kirim", use_container_width=True):
                kirim()

    with kolom_nav:
        with st.container(border=True, key="kuis_nav"):
            st.markdown("**Navigasi soal**")
            if diagnostik:
                for t in range(1, 6):
                    st.caption(f"Topik {t} · {NAMA_NAV[t]}")
                    nomor = soal_df.index[soal_df["topik"] == t].tolist()
                    for kolom, i in zip(st.columns(5), nomor):
                        if kolom.button(str(i + 1), key=f"nav_{i}"):
                            st.session_state[kunci_idx] = i
                            st.rerun()
            else:
                for kolom, i in zip(st.columns(5), range(total)):
                    if kolom.button(str(i + 1), key=f"nav_{i}"):
                        st.session_state[kunci_idx] = i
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


def kirim_diagnostik(soal_df, jawaban):
    skor = modul_soal.skor_semua_topik(soal_df, jawaban)
    st.session_state["skor_diagnostik"] = skor
    st.session_state["skor_topik"] = list(skor)
    st.session_state["rekomendasi"] = rekomendasi_awal(muat_model_cache(), skor)
    st.switch_page("halaman/hasil.py")


def kirim_topik(soal_df, jawaban, n):
    """Tahap 2 adaptasi: skor kuis topik menggantikan skor topik itu, lalu model membaca ulang."""
    skor_kuis = modul_soal.skor_persen(soal_df, jawaban)
    sebelum = st.session_state["skor_topik"][n - 1]
    hasil = perbarui_setelah_kuis_topik(muat_model_cache(), st.session_state["skor_topik"], n, skor_kuis)
    ulasan = []
    for _, s in soal_df.iterrows():
        pilih = jawaban.get(s["id"], "")
        ulasan.append({
            "pertanyaan": s["pertanyaan"],
            "jawabanmu": f"{pilih}. {s['opsi_' + pilih.lower()]}" if pilih else "-",
            "kunci": f"{s['kunci']}. {s['opsi_' + s['kunci'].lower()]}",
            "benar": pilih == s["kunci"],
            "penjelasan": s["penjelasan"],
        })
    ringkas = {
        "topik": n, "skor": skor_kuis, "sebelum": sebelum, "status": status_topik(skor_kuis),
        "kategori": hasil["kategori"], "nama_pola": hasil["nama_pola"], "prioritas": hasil["topik_prioritas"], "ulasan": ulasan,
    }
    st.session_state["skor_topik"] = hasil["skor"]
    st.session_state["rekomendasi"] = hasil
    st.session_state["hasil_kuis_topik"] = ringkas
    st.session_state["riwayat_kuis_topik"].append({k: v for k, v in ringkas.items() if k != "ulasan"})
    st.rerun()


def kartu(label, besar, kecil):
    return (
        f'<div style="background:#FFFFFF;border:1px solid #E5E7EB;border-radius:16px;padding:16px 18px;min-height:8rem">'
        f'<div style="color:#6B7280;font-size:0.85rem">{label}</div>'
        f'<div style="font-size:1.9rem;font-weight:700;margin:6px 0">{besar}</div>'
        f'<div style="color:#6B7280;font-size:0.85rem">{kecil}</div></div>'
    )


def tampilkan_hasil_topik(h):
    n = h["topik"]
    naik = h["skor"] - h["sebelum"]
    arah = f"naik {int(naik)} poin" if naik > 0 else ("turun" if naik < 0 else "tetap")
    k1, k2, k3 = st.columns(3)
    k1.markdown(kartu("Skor kuis topik", f"{int(h['skor'])}", f"Sebelumnya {int(h['sebelum'])}, {arah}"), unsafe_allow_html=True)
    k2.markdown(kartu("Status topik", lencana_status(h["status"]), TINDAK_LANJUT[h["status"]]), unsafe_allow_html=True)
    prioritas = NAMA_TOPIK[h["prioritas"]] if h["prioritas"] else "Tidak ada"
    k3.markdown(
        kartu("Setelah dibaca ulang model", h["kategori"], f"Pola: {h['nama_pola']}. Topik prioritas: {prioritas}."),
        unsafe_allow_html=True,
    )
    st.write("")
    with st.expander("Pembahasan soal", expanded=True):
        for i, u in enumerate(h["ulasan"], 1):
            tanda = "✅" if u["benar"] else "❌"
            st.markdown(f"**{tanda} Soal {i}.** {u['pertanyaan']}")
            st.markdown(f"Jawabanmu: {u['jawabanmu']}" + ("" if u["benar"] else f"  \nJawaban benar: {u['kunci']}"))
            if u["penjelasan"]:
                st.caption(u["penjelasan"])
    b1, b2, b3 = st.columns(3)
    if b1.button("Lihat Rekomendasi Terbaru", type="primary", use_container_width=True):
        st.switch_page("halaman/rekomendasi.py")
    if b2.button("Kembali ke Materi", use_container_width=True):
        st.session_state["topik_aktif"] = n
        st.switch_page("halaman/materi.py")
    if b3.button("Ulangi Kuis Topik", use_container_width=True):
        mulai_kuis_topik(n)
        st.rerun()


# ---------------------------------------------------------------- alur halaman
topik_kuis = st.session_state["kuis_topik"]
if topik_kuis is not None and st.session_state["skor_topik"] is None:
    st.session_state["kuis_topik"] = topik_kuis = None  # kuis topik hanya sesudah kuis diagnostik

if topik_kuis is None:
    judul_halaman("Kuis diagnostik")
else:
    judul_halaman(f"Kuis topik {topik_kuis}")

# Penjaga: siswa harus sudah mengisi nama di Beranda
if not st.session_state["nama"]:
    st.warning("Isi nama atau kode siswa di Beranda terlebih dahulu.")
    if st.button("Ke Beranda"):
        st.switch_page("halaman/beranda.py")
    st.stop()

bank = muat_soal()

if topik_kuis is None:
    # ---- kuis diagnostik (sekali per sesi)
    if st.session_state["skor_diagnostik"] is not None:
        st.success("Kuis diagnostik sudah dikerjakan. Hasilnya sudah dibaca oleh model.")
        kiri, tengah, kanan = st.columns(3)
        if kiri.button("Lihat Hasil Evaluasi", type="primary", use_container_width=True):
            st.switch_page("halaman/hasil.py")
        if tengah.button("Buka Materi", use_container_width=True):
            st.switch_page("halaman/materi.py")
        if kanan.button("Kerjakan Ulang dari Awal", use_container_width=True):
            reset_siswa(st.session_state["nama"])
            st.rerun()
        st.stop()
    st.write("Kerjakan seluruh soal pada lima topik. Skor tiap topik menjadi masukan model AI.")
    soal_df = modul_soal.ambil_soal(bank, "diagnostik").sort_values(["topik", "id"]).reset_index(drop=True)
    if len(soal_df) == 0 or set(soal_df["topik"]) != {1, 2, 3, 4, 5}:
        st.error("Bank soal diagnostik belum lengkap. Jalankan: python tests/cek_soal.py")
        st.stop()
    jawaban = st.session_state["jawaban_diagnostik"]
    tampilkan_kuis(soal_df, jawaban, "idx_soal", lambda: kirim_diagnostik(soal_df, jawaban), diagnostik=True)
else:
    # ---- kuis topik (memperbarui skor dan rekomendasi)
    if st.session_state["hasil_kuis_topik"] is not None:
        st.write(f"Hasil kuis topik {topik_kuis}: {NAMA_TOPIK[topik_kuis]}. Skor barumu sudah dibaca ulang oleh model.")
        tampilkan_hasil_topik(st.session_state["hasil_kuis_topik"])
        st.stop()
    st.write(f"Lima soal pada topik {NAMA_TOPIK[topik_kuis]}. Hasilnya memperbarui rekomendasi belajarmu.")
    soal_df = modul_soal.ambil_soal(bank, "topik", topik_kuis).reset_index(drop=True)
    if len(soal_df) == 0:
        st.error("Soal kuis topik belum tersedia.")
        st.stop()
    jawaban = st.session_state["jawaban_topik"]
    tampilkan_kuis(soal_df, jawaban, "idx_topik", lambda: kirim_topik(soal_df, jawaban, topik_kuis), diagnostik=False)