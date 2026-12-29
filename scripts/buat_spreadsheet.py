"""Membuat Pengeluaran-2027.xlsx: 12 sheet bulanan + Rekap, Pengaturan, Panduan.

Pakai: python3 scripts/buat_spreadsheet.py [tahun]
Tata letak sel di sini dipakai juga oleh bot/Code.gs (konstanta TATA).
"""
import sys
from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

TAHUN = int(sys.argv[1]) if len(sys.argv) > 1 else 2027
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]
KATEGORI = ["Makan & Minum", "Belanja Harian", "Transportasi", "Tagihan & Utilitas",
            "Rumah Tangga", "Kesehatan", "Pendidikan", "Hiburan", "Pakaian",
            "Cicilan & Utang", "Donasi & Zakat", "Lainnya"]
METODE = ["Tunai", "QRIS", "E-Wallet", "Kartu Debit", "Kartu Kredit", "Transfer Bank"]
SLOT_KAT, SLOT_MET = 15, 10
BARIS1, BARIS_FORMAT, BARIS_AKHIR = 5, 504, 2004   # data bulanan
SET1 = 8                                            # baris pertama daftar di Pengaturan

RP = '"Rp"#,##0;[Red]-"Rp"#,##0;"-"'
HIJAU, MUDA, KUNING = "1F5F4A", "E8F1EC", "FFF9DB"
fill = lambda c: PatternFill("solid", fgColor=c)
garis = Border(bottom=Side(style="thin", color="D5DDD8"))


def f(**k):
    return Font(name="Arial", size=k.pop("size", 10), **k)


def tulis(ws, ref, v=None, font=None, bg=None, fmt=None, al=None, border=None):
    c = ws[ref]
    if v is not None:
        c.value = v
    c.font = font or f()
    if bg:
        c.fill = fill(bg)
    if fmt:
        c.number_format = fmt
    if al:
        c.alignment = Alignment(horizontal=al, vertical="center")
    if border:
        c.border = border
    return c


def header(ws, baris, kolom, teks, kanan=()):
    for k, t in zip(kolom, teks):
        tulis(ws, f"{k}{baris}", t, f(bold=True, color="FFFFFF"), HIJAU,
              al="right" if k in kanan else "left")
    ws.row_dimensions[baris].height = 22


def lebar(ws, **k):
    for kol, w in k.items():
        ws.column_dimensions[kol].width = w


wb = Workbook()
rekap = wb.active
rekap.title = "Rekap"

# ---------- Sheet bulanan ----------
for i, nama in enumerate(BULAN, 1):
    ws = wb.create_sheet(nama)
    ws.sheet_view.showGridLines = False
    ws.sheet_properties.tabColor = "8DB8A5"
    tulis(ws, "A1", f'="Pengeluaran {nama} "&Pengaturan!$C$4', f(bold=True, size=15, color=HIJAU))
    tulis(ws, "A2", "Total", f(color="5B6B63"))
    tulis(ws, "B2", f"=SUM(E{BARIS1}:E{BARIS_AKHIR})", f(bold=True, size=13), fmt=RP, al="left")
    tulis(ws, "C2", "Jumlah transaksi", f(color="5B6B63"))
    tulis(ws, "D2", f"=COUNT(E{BARIS1}:E{BARIS_AKHIR})", f(bold=True, size=13), fmt="0", al="left")
    header(ws, 4, "ABCDEFGH", ["Tanggal", "Toko / Tempat", "Kategori", "Keterangan",
                               "Jumlah (Rp)", "Metode Bayar", "Sumber", "Struk"], "E")
    for r in range(BARIS1, BARIS_FORMAT + 1):
        for k in "ABCDEFGH":
            c = ws[f"{k}{r}"]
            c.font, c.border = f(), garis
        ws[f"A{r}"].number_format = "dd/mm/yyyy"
        ws[f"A{r}"].alignment = Alignment(horizontal="left")
        ws[f"E{r}"].number_format = RP
        ws[f"F{r}"].alignment = Alignment(horizontal="left", indent=1)
    ws["F4"].alignment = Alignment(horizontal="left", indent=1, vertical="center")
    dv = [
        (DataValidation(type="list", formula1=f"Pengaturan!$B${SET1}:$B${SET1+SLOT_KAT-1}", allow_blank=True), "C"),
        (DataValidation(type="list", formula1=f"Pengaturan!$E${SET1}:$E${SET1+SLOT_MET-1}", allow_blank=True), "F"),
        (DataValidation(type="decimal", operator="greaterThan", formula1="0", allow_blank=True), "E"),
    ]
    for d, k in dv:
        d.showErrorMessage = True
        d.error = "Pilih dari daftar di sheet Pengaturan." if k != "E" else "Isi angka saja, lebih dari 0."
        ws.add_data_validation(d)
        d.add(f"{k}{BARIS1}:{k}{BARIS_FORMAT}")
    # tanggal yang salah bulan ditandai merah
    ws.conditional_formatting.add(
        f"A{BARIS1}:A{BARIS_FORMAT}",
        FormulaRule(formula=[f'AND(ISNUMBER($A{BARIS1}),MONTH($A{BARIS1})<>{i})'],
                    fill=PatternFill("solid", bgColor="F8D0CC"), font=Font(color="A61B1B")))

    header(ws, 4, "JKLM", ["Kategori", "Anggaran", "Terpakai", "Sisa"], "KLM")
    for s in range(SLOT_KAT):
        r, p = BARIS1 + s, SET1 + s
        tulis(ws, f"J{r}", f'=IF(Pengaturan!$B${p}="","",Pengaturan!$B${p})', border=garis)
        tulis(ws, f"K{r}", f'=IF(Pengaturan!$C${p}="","",Pengaturan!$C${p})', fmt=RP, border=garis)
        tulis(ws, f"L{r}", f'=IF(J{r}="","",SUMIFS($E${BARIS1}:$E${BARIS_AKHIR},$C${BARIS1}:$C${BARIS_AKHIR},J{r}))', fmt=RP, border=garis)
        tulis(ws, f"M{r}", f'=IF(OR(J{r}="",K{r}=""),"",K{r}-L{r})', fmt=RP, border=garis)
    a, z = BARIS1, BARIS1 + SLOT_KAT - 1
    tulis(ws, f"J{z+1}", "Tanpa kategori", f(italic=True, color="5B6B63"), border=garis)
    tulis(ws, f"L{z+1}", f"=$B$2-SUM(L{a}:L{z})", f(italic=True, color="5B6B63"), fmt=RP, border=garis)
    tulis(ws, f"J{z+2}", "TOTAL", f(bold=True), MUDA)
    tulis(ws, f"K{z+2}", f"=SUM(K{a}:K{z})", f(bold=True), MUDA, RP)
    tulis(ws, f"L{z+2}", f"=SUM(L{a}:L{z+1})", f(bold=True), MUDA, RP)
    tulis(ws, f"M{z+2}", f'=IF(K{z+2}=0,"",K{z+2}-L{z+2})', f(bold=True), MUDA, RP)
    lebar(ws, A=12, B=26, C=20, D=32, E=16, F=16, G=10, H=13, I=3, J=21, K=15, L=15, M=15)
    ws.freeze_panes = "A5"
    ws.page_setup.orientation, ws.page_setup.fitToHeight = "landscape", 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = "4:4"

# ---------- Rekap ----------
ws = rekap
ws.sheet_view.showGridLines = False
ws.sheet_properties.tabColor = HIJAU
tulis(ws, "A1", '="Rekap Pengeluaran "&Pengaturan!$C$4', f(bold=True, size=15, color=HIJAU))
tulis(ws, "A2", "Terisi otomatis dari sheet bulanan. Tidak perlu diedit.", f(color="5B6B63"))
kol = "BCDEFGHIJKLM"
header(ws, 4, "A" + kol + "NO", ["Kategori"] + [b[:3] if b != "Agustus" else "Agu" for b in BULAN] + ["Setahun", "Porsi"], kol + "NO")
R1, RT = 5, 5 + SLOT_KAT + 1
for s in range(SLOT_KAT + 1):
    r = R1 + s
    akhir = s == SLOT_KAT
    ft = f(italic=True, color="5B6B63") if akhir else f()
    tulis(ws, f"A{r}", "Tanpa kategori" if akhir else f'=IF(Pengaturan!$B${SET1+s}="","",Pengaturan!$B${SET1+s})', ft, border=garis)
    for k, b in zip(kol, BULAN):
        tulis(ws, f"{k}{r}", f"={b}!$L${BARIS1+s}", ft, fmt=RP, border=garis)
    kosong = "" if akhir else f'A{r}=""'
    n = f"SUM(B{r}:M{r})"
    p = f"IF($N${RT}=0,0,N{r}/$N${RT})"
    tulis(ws, f"N{r}", f"={n}" if akhir else f'=IF({kosong},"",{n})', f(bold=True), fmt=RP, border=garis)
    tulis(ws, f"O{r}", f"={p}" if akhir else f'=IF({kosong},"",{p})', ft, fmt='0.0%;-0.0%;"-"', border=garis)
tulis(ws, f"A{RT}", "TOTAL", f(bold=True), MUDA)
for k in kol + "N":
    tulis(ws, f"{k}{RT}", f"=SUM({k}{R1}:{k}{RT-1})", f(bold=True), MUDA, RP)
tulis(ws, f"O{RT}", f"=IF(N{RT}=0,0,SUM(O{R1}:O{RT-1}))", f(bold=True), MUDA, '0.0%;-0.0%;"-"')
lebar(ws, A=21, N=16, O=9, **{k: 13 for k in kol})
ws.freeze_panes = "B5"
ws.page_setup.orientation, ws.page_setup.fitToHeight = "landscape", 0
ws.sheet_properties.pageSetUpPr.fitToPage = True


def grafik(tipe, judul, data, label, anchor):
    c = BarChart()
    c.type, c.title, c.legend, c.style = tipe, judul, None, 10
    c.add_data(data, titles_from_data=False, from_rows=tipe == "col")
    c.set_categories(label)
    c.series[0].graphicalProperties.solidFill = HIJAU
    c.gapWidth, c.roundedCorners, c.title.overlay = 60, False, False
    c.x_axis.delete = c.y_axis.delete = False
    c.y_axis.number_format, c.y_axis.numFmt.sourceLinked = "#,##0", False
    c.y_axis.majorGridlines.spPr = None
    if tipe == "bar":
        c.x_axis.scaling.orientation = "maxMin"
    c.width, c.height = 20, 11
    ws.add_chart(c, anchor)


grafik("col", "Total per bulan (Rp)", Reference(ws, min_col=2, max_col=13, min_row=RT),
       Reference(ws, min_col=2, max_col=13, min_row=4), f"A{RT+2}")
grafik("bar", "Total per kategori setahun (Rp)", Reference(ws, min_col=14, min_row=R1, max_row=RT-1),
       Reference(ws, min_col=1, min_row=R1, max_row=RT-1), f"I{RT+2}")

# ---------- Pengaturan ----------
ws = wb.create_sheet("Pengaturan")
ws.sheet_view.showGridLines = False
ws.sheet_properties.tabColor = "E3B341"
tulis(ws, "B1", "Pengaturan", f(bold=True, size=15, color=HIJAU))
tulis(ws, "B2", "Sel kuning boleh diubah. Bot Telegram membaca daftar ini, jadi perubahan langsung berlaku.", f(color="5B6B63"))
isi = lambda ref, v=None, fmt=None, al=None: tulis(ws, ref, v, f(color="0000FF"), KUNING, fmt, al, garis)
tulis(ws, "B4", "Tahun buku", f(bold=True))
isi("C4", TAHUN, "0", "left")
header(ws, SET1 - 1, "BC", ["Kategori", "Anggaran per bulan (Rp)"], "C")
header(ws, SET1 - 1, "E", ["Metode Bayar"])
for s in range(SLOT_KAT):
    isi(f"B{SET1+s}", KATEGORI[s] if s < len(KATEGORI) else None)
    isi(f"C{SET1+s}", fmt=RP)
for s in range(SLOT_MET):
    isi(f"E{SET1+s}", METODE[s] if s < len(METODE) else None)
tulis(ws, f"B{SET1+SLOT_KAT+1}", "Anggaran boleh kosong. Jika diisi, sheet bulanan menampilkan sisa anggaran.", f(color="5B6B63"))
tulis(ws, f"B{SET1+SLOT_KAT+2}", "Mengganti nama kategori tidak mengubah transaksi lama; transaksi itu akan muncul di baris Tanpa kategori.", f(color="5B6B63"))
lebar(ws, A=3, B=26, C=26, D=4, E=22)

# ---------- Panduan ----------
ws = wb.create_sheet("Panduan")
ws.sheet_view.showGridLines = False
tulis(ws, "B1", "Panduan singkat", f(bold=True, size=15, color=HIJAU))
teks = [
    ("Ada struk", "Kirim foto struk ke bot Telegram, periksa hasil bacaannya, lalu tekan Simpan."),
    ("Tanpa struk", "Ketik /form di bot, jawab pertanyaannya satu per satu, lalu tekan Simpan."),
    ("Isi manual", "Bisa juga mengetik langsung di sheet bulanan, kolom A sampai G, mulai baris kosong pertama."),
    ("Jangan diedit", "Kolom J sampai M di sheet bulanan dan seluruh sheet Rekap berisi rumus."),
    ("Tanggal merah", "Tanggal tersebut tidak sesuai dengan bulan sheet-nya."),
    ("Ganti tahun", "Salin file ini, hapus isi transaksinya, lalu ubah Tahun buku di Pengaturan."),
]
for r, (x, y) in enumerate(teks, 3):
    tulis(ws, f"B{r}", x, f(bold=True))
    tulis(ws, f"C{r}", y)
tulis(ws, "B11", "Contoh baris transaksi (hanya contoh, tidak ikut dihitung)", f(bold=True))
header(ws, 12, "BCDEFGH", ["Tanggal", "Toko / Tempat", "Kategori", "Keterangan", "Jumlah (Rp)", "Metode Bayar", "Sumber"], "F")
for k, v in zip("BCDEFGH", ["05/01/2027", "Warung Bu Sri", "Makan & Minum", "Makan siang", 25000, "QRIS", "Form"]):
    tulis(ws, f"{k}13", v, fmt=RP if k == "F" else None, border=garis)
lebar(ws, A=3, B=18, C=26, D=20, E=26, F=16, G=16, H=12)

for n in ("Pengaturan", "Panduan"):
    wb[n].page_setup.orientation, wb[n].page_setup.fitToHeight = "landscape", 0
    wb[n].sheet_properties.pageSetUpPr.fitToPage = True

wb.save(f"Pengeluaran-{TAHUN}.xlsx")
