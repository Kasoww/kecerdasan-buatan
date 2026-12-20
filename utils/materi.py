"""Membaca materi dari berkas Word (docx) tim materi, lalu mengubahnya menjadi teks Markdown."""
import html
import re
from pathlib import Path

import docx
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

BASE = Path(__file__).resolve().parent.parent
MATERI_PATH = BASE / "data" / "materi_kelas10.docx"

BAGIAN = {"Materi Inti": "inti", "Penjelasan Dasar": "dasar", "Tantangan Lanjutan": "lanjutan", "Poin Kunci": "kunci"}


def _tandai(teks, penanda):
    """Membungkus teks dengan penanda Markdown; spasi di tepi dikeluarkan agar format tidak rusak."""
    isi = teks.strip()
    if not isi:
        return teks
    awal = teks[: len(teks) - len(teks.lstrip())]
    akhir = teks[len(teks.rstrip()):]
    return f"{awal}{penanda}{isi}{penanda}{akhir}"


def _md_paragraf(p):
    """Teks paragraf dengan huruf tebal dan miring dipertahankan."""
    kelompok = []  # [(tebal, miring, teks)] runs berformat sama digabung
    for r in p.runs:
        if not r.text:
            continue
        ciri = (bool(r.bold), bool(r.italic))
        if kelompok and kelompok[-1][0] == ciri:
            kelompok[-1][1] += r.text
        else:
            kelompok.append([ciri, r.text])
    hasil = ""
    for (tebal, miring), teks in kelompok:
        teks = html.escape(teks, quote=False)
        if tebal and miring:
            teks = _tandai(teks, "***")
        elif tebal:
            teks = _tandai(teks, "**")
        elif miring:
            teks = _tandai(teks, "*")
        hasil += teks
    return hasil.strip()


def _md_tabel(t):
    """Tabel Word menjadi tabel HTML berlabel. Di ponsel, CSS menampilkan tiap baris sebagai kartu."""
    baris = [[html.escape(c.text.replace("\n", " ").strip()) for c in r.cells] for r in t.rows]
    if not baris:
        return ""
    kepala = baris[0]
    teks = '<table class="tabel-materi"><thead><tr>' + "".join(f"<th>{c}</th>" for c in kepala) + "</tr></thead><tbody>"
    for b in baris[1:]:
        teks += "<tr>" + "".join(f'<td data-label="{kepala[i]}">{c}</td>' for i, c in enumerate(b)) + "</tr>"
    return teks + "</tbody></table>"


def baca_materi(path=MATERI_PATH):
    """Mengembalikan {'topik': {1: {...}, ...}, 'rujukan': str}."""
    dokumen = docx.Document(str(path))
    topik, rujukan = {}, []
    n, bagian, nomor = None, None, 0
    for anak in dokumen.element.body.iterchildren():
        if anak.tag == qn("w:tbl"):
            if n is not None and bagian in ("inti", "dasar"):
                topik[n][bagian].append(_md_tabel(Table(anak, dokumen)))
            continue
        if anak.tag != qn("w:p"):
            continue
        p = Paragraph(anak, dokumen)
        teks = p.text.strip()
        if not teks:
            continue
        gaya = p.style.name
        if gaya == "Heading 2":
            cocok = re.match(r"^Topik\s+(\d+)\s*[\u2013\u2014-]\s*(.+)$", teks)
            if cocok:
                n, bagian = int(cocok.group(1)), None
                topik[n] = {"nama": cocok.group(2).strip(), "tujuan": "", "diuji": "",
                            "inti": [], "dasar": [], "lanjutan": [], "kunci": []}
            elif teks.lower().startswith("rujukan"):
                n, bagian = None, "rujukan"
            continue
        if gaya == "Heading 3":
            bagian, nomor = BAGIAN.get(teks), 0
            continue
        if teks.startswith("[Gambar"):  # penanda ilustrasi; gambarnya dibuat otomatis oleh aplikasi
            continue
        if bagian == "rujukan":
            rujukan.append("- " + _md_paragraf(p))
            continue
        if n is None:
            continue
        if bagian is None:
            if teks.lower().startswith("tujuan:"):
                topik[n]["tujuan"] = teks.split(":", 1)[1].strip()
            continue
        if teks.lower().startswith("konsep yang diuji"):
            topik[n]["diuji"] = teks.split(":", 1)[1].strip().rstrip(".")
            continue
        sebagai_daftar = p._p.pPr is not None and p._p.pPr.numPr is not None
        if sebagai_daftar:
            nomor += 1
            awalan = f"{nomor}. " if bagian == "lanjutan" else "- "
            topik[n][bagian].append(awalan + _md_paragraf(p))
        else:
            topik[n][bagian].append(_md_paragraf(p))
    for data in topik.values():
        for k in ("inti", "dasar", "lanjutan", "kunci"):
            data[k] = "\n\n".join(data[k]) if k in ("inti", "dasar") else "\n".join(data[k])
    return {"topik": topik, "rujukan": "\n".join(rujukan)}