# Pencatat Pengeluaran via Telegram

Spreadsheet pengeluaran setahun, satu sheet per bulan, diisi lewat bot Telegram:

- **Ada struk:** kirim fotonya. Claude membaca toko, tanggal, total, kategori, dan metode bayar. Anda periksa, lalu tekan **Simpan**.
- **Tanpa struk:** ketik `/form`, lalu jawab pertanyaannya satu per satu.

Transaksi masuk ke sheet sesuai **tanggal transaksi**. Foto struk disimpan di folder Google Drive "Struk Belanja" dan tautannya dicatat.

| Berkas | Isi |
|---|---|
| `Pengeluaran-2027.xlsx` | Sheet Januari–Desember, Rekap, Pengaturan, Panduan |
| `bot/Code.gs` | Bot Telegram (Google Apps Script, tanpa server) |
| `scripts/buat_spreadsheet.py` | Pembuat berkas xlsx, bisa untuk tahun lain |
| `test/bot.test.js` | Tes otomatis bot |

## Pemasangan

Token dan kunci API adalah rahasia. Simpan hanya di Properti Skrip, jangan di kode atau di repo ini.

### 1. Buka spreadsheet di Google Sheets
1. Unggah `Pengeluaran-2027.xlsx` ke Google Drive, lalu buka.
2. Pilih **File > Simpan sebagai Google Spreadsheet**. Lanjutkan di berkas yang baru, bukan yang `.xlsx`.

### 2. Buat bot Telegram
1. Di Telegram, buka [@BotFather](https://t.me/BotFather), kirim `/newbot`, dan ikuti langkahnya.
2. Salin token yang diberikan.

### 3. Ambil kunci pembaca struk (opsional)
Buat kunci API di [platform.claude.com](https://platform.claude.com). Layanan ini berbayar sesuai pemakaian dan terpisah dari langganan claude.ai. Tanpa kunci, foto tetap dilampirkan tetapi datanya Anda isi lewat form.

### 4. Pasang kode bot
1. Di spreadsheet: **Ekstensi > Apps Script**.
2. Hapus isi `Code.gs`, tempel seluruh isi `bot/Code.gs`, lalu simpan.
3. **Terapkan (Deploy) > Deployment baru > Aplikasi web (Web app)**:
   - Jalankan sebagai (Execute as): **Saya (Me)**
   - Yang memiliki akses (Who has access): **Siapa saja (Anyone)**
4. Beri izin saat diminta, lalu salin URL yang berakhiran `/exec`.

Akses "Siapa saja" diperlukan agar Telegram bisa menghubungi bot. Permintaan tanpa kunci acak bot, atau dari ID Telegram yang tidak terdaftar, ditolak.

### 5. Isi Properti Skrip
**Setelan Project (Project Settings) > Properti Skrip (Script Properties)**:

| Properti | Nilai |
|---|---|
| `TELEGRAM_TOKEN` | token dari BotFather |
| `WEB_APP_URL` | URL `/exec` dari langkah 4 |
| `ANTHROPIC_API_KEY` | kunci API dari langkah 3 (opsional) |
| `ALLOWED_IDS` | ID Telegram Anda, diisi di langkah 6 |

### 6. Nyalakan
1. Di editor, pilih fungsi `pasangWebhook`, lalu klik **Jalankan (Run)**.
2. Kirim `/start` ke bot. Bot membalas dengan ID Telegram Anda.
3. Isi `ALLOWED_IDS` dengan ID itu. Untuk beberapa orang, pisahkan dengan koma: `111,222`.
4. Kirim `/start` lagi. Bot siap dipakai.

## Perintah bot

| Perintah | Fungsi |
|---|---|
| `/form` | Catat tanpa struk |
| `/ringkasan` atau `/ringkasan maret` | Total per kategori |
| `/batal` | Batalkan pengisian |

Jumlah bisa ditulis `25000`, `25.000`, `25rb`, atau `1,5jt`. Tanggal bisa `5/1`, `5 januari`, atau lewat tombol.

## Perlu diketahui
- Bot menolak tanggal di luar **Tahun buku** pada sheet Pengaturan.
- Kategori, metode bayar, dan anggaran diubah di sheet Pengaturan dan langsung dipakai bot.
- Draf yang belum disimpan bisa hilang setelah maksimal 6 jam.
- Zona waktu bot adalah WIB. Ubah `ZONA` di `Code.gs` untuk WITA (`Asia/Makassar`) atau WIT (`Asia/Jayapura`).
- Foto struk dikirim ke Claude API untuk dibaca.

## Jika bot tidak merespons
1. Jalankan fungsi `cekStatus` di editor dan lihat `galat_terakhir`.
2. Lihat menu **Eksekusi (Executions)** untuk pesan galat.
3. Setelah mengubah kode, buka **Terapkan > Kelola deployment > Edit > Versi baru**. Menyimpan saja tidak cukup.

## Pengembangan

```bash
node --test test/bot.test.js
```

```bash
pip install openpyxl && python3 scripts/buat_spreadsheet.py 2028
```
