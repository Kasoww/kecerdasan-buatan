"""Ilustrasi materi: diagram SVG, kartu HTML, dan simulator exposure (tanpa berkas gambar)."""
import math

import streamlit as st

GELAP, AKSEN, MUDA, ABU, TEKS, REDUP = "#14181C", "#F5A63A", "#FDEBCB", "#E5E7EB", "#1A1D21", "#6B7280"


# ---------- alat bantu ----------
def _bungkus(judul, isi, keterangan=""):
    ket = f'<div style="color:{REDUP};font-size:0.85rem;margin-top:8px;text-align:center">{keterangan}</div>' if keterangan else ""
    return (
        f'<div style="background:#FBF9F5;border:1px solid {ABU};border-radius:14px;padding:14px 16px;margin:10px 0">'
        f'<div style="font-weight:700;font-size:0.95rem;margin-bottom:8px">{judul}</div>{isi}{ket}</div>'
    )


def _svg(lebar, tinggi, isi):
    return (
        f'<svg viewBox="0 0 {lebar} {tinggi}" xmlns="http://www.w3.org/2000/svg" '
        f'style="width:100%;max-width:{lebar}px;display:block;margin:auto" font-family="Inter, sans-serif">'
        f'<defs><marker id="pk" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M0 0L10 5L0 10z" fill="{AKSEN}"/></marker></defs>{isi}</svg>'
    )


def _t(x, y, teks, ukuran=13, warna=TEKS, anchor="middle", tebal=False):
    b = ' font-weight="700"' if tebal else ""
    return f'<text x="{x}" y="{y}" font-size="{ukuran}" fill="{warna}" text-anchor="{anchor}"{b}>{teks}</text>'


def _panah(x1, y1, x2, y2):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{AKSEN}" stroke-width="3" marker-end="url(#pk)"/>'


def _kartu_grid(item, kolom):
    sel = "".join(
        f'<div style="background:#FFFFFF;border:1px solid {ABU};border-top:4px solid {w};border-radius:12px;padding:12px 14px">'
        f'<div style="font-size:1.4rem">{ikon}</div><div style="font-weight:700;margin:4px 0">{judul}</div>'
        f'<div style="color:{REDUP};font-size:0.85rem;line-height:1.4">{isi}</div></div>'
        for ikon, judul, isi, w in item
    )
    return f'<div style="display:grid;grid-template-columns:repeat({kolom},1fr);gap:10px">{sel}</div>'


# ---------- topik 1 ----------
def jenis_fotografi():
    item = [
        ("🧑", "Potret", "Wajah, ekspresi, dan kepribadian objek", AKSEN),
        ("🍽️", "Makanan", "Membuat makanan tampak menarik", AKSEN),
        ("🏺", "Still life", "Benda mati yang ditata agar tampak hidup", AKSEN),
        ("🏙️", "Jalanan", "Situasi ruang publik sesuai kondisi aslinya", AKSEN),
        ("🏃", "Aksi", "Objek yang sedang bergerak", AKSEN),
        ("📢", "Periklanan", "Produk atau jasa untuk promosi", AKSEN),
        ("🏔️", "Alam", "Pemandangan alam (landscape)", AKSEN),
    ]
    return _bungkus("Tujuh jenis fotografi dasar", _kartu_grid(item, 4), "Tanyakan dua hal: apa yang dipotret dan untuk apa fotonya.")


def jalur_cahaya():
    isi = (
        f'<circle cx="70" cy="75" r="28" fill="{AKSEN}"/><circle cx="62" cy="67" r="7" fill="#FFFFFF"/>' + _t(70, 128, "Objek")
        + _panah(108, 75, 190, 75)
        + f'<path d="M230 38 Q266 75 230 112 Q194 75 230 38Z" fill="#CFE3F5" stroke="{GELAP}" stroke-width="3"/>' + _t(230, 138, "Lensa")
        + _panah(272, 75, 362, 75)
        + f'<rect x="372" y="47" width="56" height="56" rx="6" fill="{GELAP}"/>'
        + "".join(f'<line x1="{372 + i * 14}" y1="47" x2="{372 + i * 14}" y2="103" stroke="{AKSEN}" stroke-width="1"/>' for i in (1, 2, 3))
        + "".join(f'<line x1="372" y1="{47 + i * 14}" x2="428" y2="{47 + i * 14}" stroke="{AKSEN}" stroke-width="1"/>' for i in (1, 2, 3))
        + _t(400, 128, "Sensor")
        + _panah(440, 75, 520, 75)
        + f'<rect x="530" y="50" width="80" height="50" rx="8" fill="{MUDA}" stroke="{AKSEN}" stroke-width="2"/>'
        + _t(570, 80, "0110 1011", 12, "#8A5A00") + _t(570, 93, "1001 0100", 12, "#8A5A00") + _t(570, 128, "Data digital")
    )
    return _bungkus("Perjalanan cahaya di dalam kamera", _svg(640, 150, isi), "Tanpa cahaya, sensor tidak menerima apa pun sehingga foto menjadi gelap.")


# ---------- topik 2 ----------
def dslr_vs_mirrorless():
    dslr = (
        _t(150, 26, "DSLR (memakai cermin)", 14, tebal=True)
        + _t(147, 64, "Prisma", 12) + _t(236, 64, "Viewfinder", 12)
        + f'<rect x="75" y="72" width="190" height="165" rx="10" fill="{ABU}" stroke="{GELAP}" stroke-width="2"/>'
        + f'<rect x="22" y="122" width="55" height="60" rx="6" fill="{GELAP}"/>' + _t(50, 202, "Lensa", 12)
        + f'<line x1="127" y1="174" x2="167" y2="132" stroke="{GELAP}" stroke-width="6"/>' + _t(112, 200, "Cermin", 12)
        + f'<polygon points="125,114 170,114 160,88 135,88" fill="#9CA3AF" stroke="{GELAP}" stroke-width="2"/>'
        + f'<rect x="215" y="78" width="42" height="22" rx="4" fill="{GELAP}"/>'
        + f'<rect x="226" y="130" width="8" height="50" fill="{AKSEN}"/>' + _t(240, 200, "Sensor", 12)
        + f'<polyline points="8,152 147,152 147,116 152,89 213,89" fill="none" stroke="{AKSEN}" stroke-width="3" marker-end="url(#pk)"/>'
    )
    mirrorless = (
        _t(490, 26, "Mirrorless (tanpa cermin)", 14, tebal=True)
        + f'<rect x="415" y="72" width="190" height="165" rx="10" fill="{ABU}" stroke="{GELAP}" stroke-width="2"/>'
        + f'<rect x="362" y="122" width="55" height="60" rx="6" fill="{GELAP}"/>' + _t(390, 202, "Lensa", 12)
        + f'<rect x="530" y="127" width="8" height="50" fill="{AKSEN}"/>' + _t(534, 200, "Sensor", 12)
        + f'<rect x="580" y="117" width="14" height="70" rx="3" fill="{GELAP}"/>' + _t(560, 222, "Layar / EVF", 12)
        + f'<line x1="348" y1="152" x2="526" y2="152" stroke="{AKSEN}" stroke-width="3" marker-end="url(#pk)"/>'
    )
    return _bungkus(
        "Jalur cahaya: DSLR dan mirrorless",
        _svg(640, 250, dslr + mirrorless),
        "DSLR: cermin memantulkan cahaya ke viewfinder, dan cermin naik saat rana dilepas. "
        "Mirrorless: cahaya langsung ke sensor sehingga bodinya lebih kecil dan ringan.",
    )


def bagian_kamera():
    item = [
        ("⬇️", "Bawah", "Soket tripod<br>Slot baterai dan memori", "#2E9E6B"),
        ("🎯", "Depan", "Tombol rana<br>Dudukan lensa<br>Cermin", "#2B6CB0"),
        ("⬆️", "Atas", "Hot shoe (lampu kilat)<br>Dial mode", AKSEN),
        ("👁️", "Belakang", "Viewfinder, eyecup, dioptri<br>Tombol ISO", "#8A5A00"),
    ]
    return _bungkus("Bagian kamera DSLR dari empat sisi", _kartu_grid(item, 4), "Menghafal per sisi lebih mudah daripada menghafal satu per satu.")


# ---------- topik 3 ----------
def segitiga_exposure():
    isi = (
        f'<polygon points="210,52 70,190 350,190" fill="{MUDA}" stroke="{AKSEN}" stroke-width="4" stroke-linejoin="round"/>'
        + _t(210, 150, "Exposure", 18, "#8A5A00", tebal=True)
        + _t(210, 24, "Aperture", 16, tebal=True) + _t(210, 40, "lebar bukaan lensa", 12, REDUP)
        + _t(70, 214, "Shutter speed", 16, tebal=True) + _t(70, 230, "lama rana terbuka", 12, REDUP)
        + _t(350, 214, "ISO", 16, tebal=True) + _t(350, 230, "kepekaan sensor", 12, REDUP)
    )
    return _bungkus("Segitiga exposure", _svg(420, 240, isi), "Ketiganya bersama-sama mengatur jumlah cahaya yang jatuh ke sensor.")


def bukaan():
    nilai = [("f/1.4", 36), ("f/2.8", 27), ("f/5.6", 18), ("f/11", 10), ("f/22", 4)]
    isi = ""
    for i, (nama, r) in enumerate(nilai):
        x = 64 + i * 128
        isi += (
            f'<circle cx="{x}" cy="62" r="46" fill="{GELAP}"/><circle cx="{x}" cy="62" r="{r}" fill="#FFF3D6" stroke="{AKSEN}" stroke-width="2"/>'
            + _t(x, 135, nama, 15, tebal=True)
        )
    isi += _t(64, 160, "lebar: cahaya banyak, latar blur", 12, REDUP, "start") + _t(576, 160, "sempit: cahaya sedikit, tajam luas", 12, REDUP, "end")
    return _bungkus("Bukaan lensa (aperture): angka kecil berarti bukaan lebar", _svg(640, 175, isi))


def skala_rana():
    ticks = ['1"', "1/15", "1/30", "1/60", "1/125", "1/250", "1/500", "1/1000"]
    isi = (
        f'<rect x="20" y="40" width="225" height="36" fill="#DCE8F7"/><rect x="245" y="40" width="150" height="36" fill="{MUDA}"/>'
        f'<rect x="395" y="40" width="225" height="36" fill="{AKSEN}"/>'
        + _t(132, 28, "Lambat: pakai tripod", 13, tebal=True) + _t(320, 28, "Normal: gerakan biasa", 13, tebal=True) + _t(507, 28, "Cepat: bekukan gerakan", 13, tebal=True)
    )
    for i, tk in enumerate(ticks):
        isi += _t(57 + i * 75, 64, tk, 13, GELAP, tebal=True)
    isi += _panah(60, 108, 590, 108) + _t(325, 134, "makin besar angka di bawah garis pecahan, makin cepat rana", 12, REDUP)
    return _bungkus("Skala kecepatan rana (shutter speed)", _svg(640, 150, isi))


def analogi_ember():
    item = [
        ("🚿", "Aperture", "Lebar keran: makin lebar, air (cahaya) makin banyak.", AKSEN),
        ("⏱️", "Shutter speed", "Lama keran dibuka: makin lama, makin banyak cahaya masuk.", "#2B6CB0"),
        ("🪣", "ISO", "Kepekaan ember: makin peka, makin cepat penuh, tetapi makin berbintik.", "#2E9E6B"),
    ]
    return _bungkus("Analogi mengisi ember", _kartu_grid(item, 3))


# ---------- topik 4 ----------
def af_mf():
    item = [
        ("🤖", "Auto Focus (AF)", "Tekan tombol rana separuh. Kamera memfokus sendiri.", AKSEN),
        ("✋", "Manual Focus (MF)", "Geser sakelar ke MF, lalu putar gelang fokus pada lensa.", "#2B6CB0"),
        ("⚠️", "Hati-hati", "Jangan memutar gelang fokus saat sakelar masih di AF. Unit AF lensa bisa rusak.", "#D64545"),
    ]
    return _bungkus("Dua cara memfokus", _kartu_grid(item, 3))


def urutan_langkah():
    langkah = ["Atur posisi dan komposisi", "Atur fokus", "Cek exposure pada lightmeter", "Tekan rana penuh"]
    sel = ""
    for i, teks in enumerate(langkah, 1):
        sel += (
            f'<div style="flex:1;background:#FFFFFF;border:1px solid {ABU};border-radius:12px;padding:12px;text-align:center">'
            f'<div style="width:28px;height:28px;border-radius:50%;background:{AKSEN};color:{GELAP};font-weight:700;'
            f'display:flex;align-items:center;justify-content:center;margin:0 auto 6px auto">{i}</div>'
            f'<div style="font-size:0.88rem">{teks}</div></div>'
        )
        if i < len(langkah):
            sel += f'<div style="align-self:center;color:{AKSEN};font-weight:700;font-size:1.3rem">→</div>'
    return _bungkus("Urutan mengambil gambar", f'<div style="display:flex;gap:8px;align-items:stretch">{sel}</div>')


def arah_cahaya():
    cx, cy, rr = 180, 140, 95
    s45 = rr * math.sin(math.radians(45))
    sumber = [
        ("Front light", "dari depan", cx, cy + rr),
        ("Oval light", "45° dari fotografer", cx + s45, cy + s45),
        ("Side light", "90°, dari samping", cx + rr, cy),
        ("Rim light", "45° dari belakang", cx + s45, cy - s45),
        ("Back light", "dari belakang", cx, cy - rr),
    ]
    isi = f'<circle cx="{cx}" cy="{cy}" r="{rr}" fill="none" stroke="{ABU}" stroke-width="2" stroke-dasharray="5 5"/>'
    for nama, ket, x, y in sumber:
        dx, dy = cx - x, cy - y
        jarak = math.hypot(dx, dy)
        x2, y2 = x + dx / jarak * (jarak - 30), y + dy / jarak * (jarak - 30)
        isi += _panah(round(x, 1), round(y, 1), round(x2, 1), round(y2, 1))
        isi += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9" fill="{AKSEN}" stroke="{GELAP}" stroke-width="2"/>'
        isi += _t(round(x + 16, 1), round(y - 2, 1), nama, 13, tebal=True, anchor="start")
        isi += _t(round(x + 16, 1), round(y + 13, 1), ket, 11, REDUP, "start")
    isi += f'<circle cx="{cx}" cy="{cy}" r="24" fill="{GELAP}"/>' + _t(cx, cy + 4, "Objek", 11, "#FFFFFF")
    isi += f'<rect x="{cx - 22}" y="266" width="44" height="26" rx="5" fill="{GELAP}"/><circle cx="{cx}" cy="279" r="7" fill="#9CA3AF"/>'
    isi += _t(cx + 34, 283, "Kamera", 12, REDUP, "start")
    return _bungkus("Arah cahaya dilihat dari atas", _svg(420, 305, isi), "Cahaya digambar dari sisi kanan. Sisi kiri sama saja, hanya bayangannya berpindah.")


# ---------- topik 5 ----------
def ukuran_gambar():
    warna = ["#F5A63A", "#E8952A", "#C97A1A", "#8A5A00", "#6B7280", "#374151", "#14181C"]
    bingkai = [
        ("Extreme close up", "mata atau bibir saja", (125, 48, 50, 22)),
        ("Big close up", "wajah secara terperinci", (112, 30, 76, 66)),
        ("Close up", "bahu sampai atas kepala", (92, 24, 116, 108)),
        ("Medium close up", "dada sampai atas kepala", (82, 20, 136, 160)),
        ("Medium shot", "sebagian badan (pinggang ke atas)", (72, 16, 156, 220)),
        ("Medium long shot", "sekitar setengah bagian objek", (62, 10, 176, 310)),
        ("Long shot", "seluruh badan dalam satu frame", (52, 4, 196, 408)),
    ]
    isi = (
        f'<circle cx="150" cy="62" r="30" fill="{ABU}" stroke="#9CA3AF" stroke-width="2"/>'
        f'<circle cx="140" cy="58" r="3" fill="{GELAP}"/><circle cx="160" cy="58" r="3" fill="{GELAP}"/>'
        f'<rect x="100" y="98" width="100" height="150" rx="26" fill="{ABU}" stroke="#9CA3AF" stroke-width="2"/>'
        f'<rect x="80" y="104" width="18" height="130" rx="9" fill="{ABU}" stroke="#9CA3AF" stroke-width="2"/>'
        f'<rect x="202" y="104" width="18" height="130" rx="9" fill="{ABU}" stroke="#9CA3AF" stroke-width="2"/>'
        f'<rect x="108" y="248" width="38" height="150" rx="14" fill="{ABU}" stroke="#9CA3AF" stroke-width="2"/>'
        f'<rect x="154" y="248" width="38" height="150" rx="14" fill="{ABU}" stroke="#9CA3AF" stroke-width="2"/>'
    )
    for (nama, ket, (x, y, w, h)), c in zip(bingkai, warna):
        isi += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{c}" stroke-width="2.5"/>'
    for i, ((nama, ket, _), c) in enumerate(zip(bingkai, warna)):
        y = 40 + i * 54
        isi += f'<rect x="300" y="{y - 12}" width="22" height="6" fill="{c}"/>' + _t(332, y - 4, nama, 14, tebal=True, anchor="start") + _t(332, y + 13, ket, 12, REDUP, "start")
    return _bungkus("Tujuh ukuran gambar pada objek manusia", _svg(580, 418, isi), "Makin dekat, makin sedikit bagian tubuh yang terlihat.")


def sudut_angle():
    obj = f'<rect x="402" y="190" width="30" height="80" rx="8" fill="{GELAP}"/><circle cx="417" cy="172" r="16" fill="{GELAP}"/>'
    tanah = f'<line x1="10" y1="270" x2="500" y2="270" stroke="#9CA3AF" stroke-width="3"/>'
    kam = [
        ("Frog eye", 60, 286, "#2B6CB0"),
        ("Low angle", 130, 246, "#2E9E6B"),
        ("Eye level", 200, 215, AKSEN),
        ("High angle", 270, 130, "#8A5A00"),
        ("Bird eye", 340, 38, "#D64545"),
    ]
    isi = tanah + obj
    for nama, x, y, c in kam:
        isi += f'<line x1="{x + 12}" y1="{y}" x2="400" y2="{222 if nama != "Bird eye" else 200}" stroke="{c}" stroke-width="2" stroke-dasharray="6 4"/>'
        isi += f'<rect x="{x - 14}" y="{y - 10}" width="28" height="20" rx="4" fill="{c}"/><circle cx="{x + 4}" cy="{y}" r="6" fill="#FFFFFF"/>'
        isi += _t(x, y - 18 if nama != "Frog eye" else y + 26, nama, 12, c, tebal=True)
    return _bungkus("Lima sudut pengambilan (angle)", _svg(520, 335, isi), "Angle ditentukan oleh di mana kamera berada dibanding objek.")


def simetri_asimetri():
    kiri = (
        f'<rect x="10" y="30" width="240" height="150" rx="10" fill="#FFFFFF" stroke="{GELAP}" stroke-width="2"/>'
        f'<line x1="130" y1="30" x2="130" y2="180" stroke="{ABU}" stroke-width="2" stroke-dasharray="5 4"/>'
        f'<polygon points="70,150 100,80 130,150" fill="{AKSEN}"/><polygon points="130,150 160,80 190,150" fill="{AKSEN}"/>'
        f'<circle cx="130" cy="70" r="14" fill="{GELAP}"/>'
        + _t(130, 22, "Simetris", 15, tebal=True) + _t(130, 202, "kiri dan kanan serupa seperti cermin", 12, REDUP)
    )
    kanan = (
        f'<rect x="290" y="30" width="240" height="150" rx="10" fill="#FFFFFF" stroke="{GELAP}" stroke-width="2"/>'
        f'<circle cx="360" cy="110" r="42" fill="{AKSEN}"/>'
        f'<circle cx="455" cy="75" r="14" fill="{GELAP}"/><circle cx="490" cy="115" r="10" fill="{GELAP}"/><circle cx="450" cy="145" r="12" fill="{GELAP}"/>'
        + _t(410, 22, "Asimetris", 15, tebal=True) + _t(410, 202, "berbeda tetapi tetap terasa seimbang", 12, REDUP)
    )
    return _bungkus("Simetri dan asimetri", _svg(540, 215, kiri + kanan))


# ---------- simulator exposure ----------
APERTURE = [1.4, 2.0, 2.8, 4.0, 5.6, 8.0, 11.0, 16.0, 22.0]
RANA = [("1/1000", 1 / 1000), ("1/500", 1 / 500), ("1/250", 1 / 250), ("1/125", 1 / 125), ("1/60", 1 / 60),
        ("1/30", 1 / 30), ("1/15", 1 / 15), ("1/8", 1 / 8), ("1/4", 1 / 4), ("1/2", 0.5), ('1"', 1.0)]
ISO = [100, 200, 400, 800, 1600, 3200, 6400]
SUASANA = {"Siang cerah di luar ruangan": 15, "Mendung": 12, "Ruangan terang": 8, "Ruangan redup": 5}


def analisis_exposure(f, t, iso, ev_suasana):
    """Menghitung efek pengaturan kamera. Selisih positif berarti foto lebih terang dari seharusnya."""
    ev_kamera = math.log2(f * f / t) - math.log2(iso / 100)
    selisih = ev_suasana - ev_kamera
    if abs(selisih) <= 0.7:
        hasil = "Pas"
    elif selisih > 2:
        hasil = "Terlalu terang (over exposure)"
    elif selisih > 0.7:
        hasil = "Agak terang"
    elif selisih < -2:
        hasil = "Terlalu gelap (under exposure)"
    else:
        hasil = "Agak gelap"
    return {
        "selisih": selisih,
        "hasil": hasil,
        "terang": min(3.0, max(0.12, 2 ** (selisih * 0.55))),
        "blur_latar": round(8 * 1.4 / f, 2),
        "blur_gerak": round(min(18.0, max(0.0, math.log2(t * 125) * 3.0)), 2),
        "noise": round(min(0.5, max(0.0, math.log2(iso / 400) * 0.12)), 2) if iso > 400 else 0.0,
    }


def _adegan(a):
    return (
        f'<svg viewBox="0 0 480 250" xmlns="http://www.w3.org/2000/svg" style="width:100%;display:block">'
        f'<defs><filter id="blurLatar"><feGaussianBlur stdDeviation="{a["blur_latar"]}"/></filter>'
        f'<filter id="blurGerak" x="-50%" y="-10%" width="200%" height="120%"><feGaussianBlur stdDeviation="{a["blur_gerak"]} 0"/></filter>'
        f'<filter id="bintik"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="4"/></filter>'
        f'<linearGradient id="langit" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9ED0F5"/><stop offset="1" stop-color="#E4F3FD"/></linearGradient></defs>'
        f'<rect width="480" height="250" fill="url(#langit)"/>'
        f'<g filter="url(#blurLatar)"><circle cx="70" cy="55" r="26" fill="#FFD66B"/>'
        f'<polygon points="0,170 90,90 180,170" fill="#7BAE7F"/><polygon points="120,170 230,70 340,170" fill="#5E9B66"/><polygon points="300,170 400,100 480,170" fill="#7BAE7F"/>'
        f'<rect x="395" y="120" width="10" height="55" fill="#6B4A2B"/><circle cx="400" cy="112" r="28" fill="#3F8A4F"/>'
        f'<rect x="40" y="130" width="8" height="45" fill="#6B4A2B"/><circle cx="44" cy="124" r="22" fill="#3F8A4F"/></g>'
        f'<rect y="170" width="480" height="80" fill="#B9D9A0"/><rect y="205" width="480" height="30" fill="#D9C7A0"/>'
        f'<g filter="url(#blurGerak)"><circle cx="250" cy="150" r="14" fill="#F5A63A"/>'
        f'<rect x="238" y="164" width="24" height="38" rx="8" fill="#14181C"/>'
        f'<line x1="244" y1="200" x2="230" y2="232" stroke="#14181C" stroke-width="7" stroke-linecap="round"/>'
        f'<line x1="256" y1="200" x2="276" y2="226" stroke="#14181C" stroke-width="7" stroke-linecap="round"/>'
        f'<line x1="240" y1="172" x2="222" y2="190" stroke="#14181C" stroke-width="6" stroke-linecap="round"/>'
        f'<line x1="260" y1="172" x2="282" y2="184" stroke="#14181C" stroke-width="6" stroke-linecap="round"/></g>'
        f'<rect width="480" height="250" filter="url(#bintik)" opacity="{a["noise"]}"/></svg>'
    )


def simulator_exposure():
    """Simulator interaktif segitiga exposure."""
    st.markdown("Geser tiga pengaturan di bawah, lalu lihat dampaknya pada foto.")
    suasana = st.selectbox("Kondisi cahaya", list(SUASANA), key="sim_suasana")
    k1, k2, k3 = st.columns(3)
    f = k1.select_slider("Aperture (f)", APERTURE, value=8.0, format_func=lambda v: f"f/{v:g}", key="sim_f")
    nama_rana = k2.select_slider("Shutter speed", [n for n, _ in RANA], value="1/500", key="sim_t")
    iso = k3.select_slider("ISO", ISO, value=100, key="sim_iso")
    t = dict(RANA)[nama_rana]
    a = analisis_exposure(f, t, iso, SUASANA[suasana])
    warna = {"Pas": "#2E9E6B"}.get(a["hasil"], "#D64545" if "Terlalu" in a["hasil"] else "#B7791F")
    st.markdown(
        f'<div style="filter:brightness({a["terang"]:.2f});border-radius:12px;overflow:hidden;border:1px solid {ABU}">{_adegan(a)}</div>',
        unsafe_allow_html=True,
    )
    catatan = [f"Hasil pencahayaan: <b style='color:{warna}'>{a['hasil']}</b>"]
    catatan.append("Latar belakang " + ("tampak sangat blur (ruang tajam sempit)." if a["blur_latar"] > 3 else "cukup blur." if a["blur_latar"] > 1 else "tajam (ruang tajam luas)."))
    catatan.append("Pelari " + ("tampak kabur karena rana lambat. Gunakan tripod atau percepat rana." if a["blur_gerak"] > 1 else "terlihat beku dan tajam."))
    catatan.append("Foto " + ("berbintik (noise) karena ISO tinggi." if a["noise"] > 0.1 else "bersih tanpa noise."))
    st.markdown("<ul>" + "".join(f"<li>{c}</li>" for c in catatan) + "</ul>", unsafe_allow_html=True)
    st.caption("Simulator ini hanya gambaran sederhana. Hasil di kamera nyata bergantung pada lensa dan sensor.")


# ---------- daftar ilustrasi per topik ----------
VISUAL = {
    1: {"inti": [jenis_fotografi], "dasar": [jalur_cahaya]},
    2: {"inti": [dslr_vs_mirrorless], "dasar": [bagian_kamera]},
    3: {"inti": [segitiga_exposure, bukaan, skala_rana], "dasar": [analogi_ember]},
    4: {"inti": [arah_cahaya], "dasar": [af_mf, urutan_langkah]},
    5: {"inti": [ukuran_gambar, sudut_angle], "dasar": [simetri_asimetri]},
}


def visual(topik, bagian):
    """HTML semua ilustrasi untuk satu bagian materi."""
    return [fungsi() for fungsi in VISUAL.get(topik, {}).get(bagian, [])]