// Menjalankan bot/Code.gs dengan layanan Google, Telegram, dan Claude tiruan.  node --test
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const vm = require('node:vm');
const kode = fs.readFileSync(__dirname + '/../bot/Code.gs', 'utf8');

const KATEGORI = ['Makan & Minum', 'Transportasi', 'Lainnya'], METODE = ['Tunai', 'QRIS'];

function buat({ kini = '2027-01-15', apiKey = 'k', struk = {}, stop = 'end_turn' } = {}) {
  const props = { TELEGRAM_TOKEN: 'T', ALLOWED_IDS: '7, 8', KUNCI_WEBHOOK: 'rahasia', SPREADSHEET_ID: 'S' };
  if (apiKey) props.ANTHROPIC_API_KEY = apiKey;
  const cache = new Map(), pesan = [], sel = {}, file = [], claude = [];
  const sheet = (nama) => ({
    getName: () => nama, getMaxRows: () => 504, insertRowsAfter() {},
    getRange(a, k, n = 1, l = 1) {
      sel[nama] ??= {};
      if (a === 'C4') return { getValue: () => 2027 };
      if (a === 'B8:B22') return { getValues: () => [...KATEGORI, ''].map((x) => [x]) };
      if (a === 'E8:E17') return { getValues: () => [...METODE, ''].map((x) => [x]) };
      if (a === 'J5:M21') return { getValues: () => {
        const sum = (c) => Object.values(sel[nama]).filter((r) => !c || r[2] === c).reduce((t, r) => t + r[4], 0);
        return [...KATEGORI.map((c, i) => [c, i ? '' : 30000, sum(c), i ? '' : 30000 - sum(c)]), ['TOTAL', 30000, sum(), '']];
      } };
      return {
        getValues: () => Array.from({ length: n }, (_, i) => (sel[nama][a + i] || Array(8).fill('')).slice(0, l)),
        setValues: (v) => { sel[nama][a] = v[0]; }, setNumberFormat() {},
      };
    },
  });
  const resp = (code, body) => ({ getResponseCode: () => code, getContentText: () => JSON.stringify(body),
    getBlob: () => ({ getBytes: () => [1, 2], setName(n) { this.nama = n; return this; } }) });
  const props_ = { getProperty: (k) => props[k] ?? null, setProperty: (k, v) => { props[k] = v; } };
  const g = vm.createContext({
    console: { error() {} },
    PropertiesService: { getScriptProperties: () => props_ },
    CacheService: { getScriptCache: () => ({ get: (k) => cache.get(k) ?? null, put: (k, v) => cache.set(k, v), remove: (k) => cache.delete(k) }) },
    LockService: { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) },
    HtmlService: { createHtmlOutput: (x) => x },
    SpreadsheetApp: { openById: () => ({ getSheetByName: sheet }), flush() {} },
    DriveApp: { createFolder: () => ({ getId: () => 'F', createFile: (b) => { file.push(b.nama); return { getUrl: () => 'https://drive/x' }; } }),
      getFolderById: () => { throw new Error('x'); } },
    Utilities: { getUuid: () => require('node:crypto').randomUUID(), formatDate: () => kini, base64Encode: () => 'AQI=' },
    UrlFetchApp: { fetch(url, o) {
      if (url.includes('anthropic')) {
        claude.push(JSON.parse(o.payload));
        return resp(200, { stop_reason: stop, content: [{ type: 'thinking' }, { type: 'text', text: JSON.stringify({
          adalah_struk: true, toko: 'Indomaret', tanggal: '2027-01-14', total: 48500, mata_uang: 'IDR',
          kategori: 'Makan & Minum', metode: 'QRIS', keterangan: 'Roti', ...struk }) }] });
      }
      if (url.includes('/sendMessage')) pesan.push(JSON.parse(o.payload));
      return resp(200, { ok: true, result: { file_path: 'a.jpg' } });
    } },
  });
  vm.runInContext(kode, g);
  let n = 0;
  const post = (u, key = 'rahasia') => g.doPost({ parameter: { key }, postData: { contents: JSON.stringify({ update_id: ++n, ...u }) } });
  const chat = { id: 7, type: 'private' };
  const h = {
    g, pesan, sel, file, claude, post,
    teks: (text, c = chat) => post({ message: { chat: c, text } }),
    foto: () => post({ message: { chat, photo: [{ file_id: 'kecil' }, { file_id: 'besar' }] } }),
    akhir: () => pesan.at(-1).text,
    data: (label) => pesan.flatMap((p) => p.reply_markup?.inline_keyboard.flat() ?? []).filter((b) => b.text.includes(label)).at(-1).callback_data,
    tekan: (label) => h.klik(h.data(label)),
    klik: (data) => { assert.ok(Buffer.byteLength(data) <= 64); post({ callback_query: { id: 'q', data, message: { message_id: 1, chat } } }); },
  };
  return h;
}

test('membaca jumlah', () => {
  const { g } = buat();
  for (const [x, y] of [['25000', 25000], ['25.000', 25000], ['Rp 25,000', 25000], ['rp.1.250.000', 1250000], ['25rb', 25000],
    ['25 ribu', 25000], ['1,5jt', 1500000], ['2.5 juta', 2500000], ['12.500,00', 12500], ['12,500.00', 12500], ['25.000,-', 25000],
    ['25.50', undefined], ['abc', undefined], ['0', undefined], ['-5000', undefined], ['', undefined], ['1.2.3rb', undefined]]) {
    assert.strictEqual(g.bacaJumlah(x), y, x);
  }
});

test('membaca tanggal', () => {
  const { g } = buat();
  for (const [x, y] of [['Hari ini', '2027-01-15'], ['kemarin', '2027-01-14'], ['5/1', '2027-01-05'], ['5-1-2027', '2027-01-05'],
    ['5/1/27', '2027-01-05'], ['5 januari', '2027-01-05'], ['5 jan 2027', '2027-01-05'], ['31/12', '2026-12-31'], ['2027-03-02', '2027-03-02'],
    ['31/2/2027', undefined], ['5 xyz', undefined], ['5/13/2027', undefined], ['besok', undefined]]) {
    assert.strictEqual(g.bacaTanggal(x, '2027-01-15'), y, x);
  }
  assert.strictEqual(g.nomorSeri('2027-01-05'), 46392); // Excel: DATE(2027;1;5)
});

test('form lengkap tersimpan di sheet bulan yang sesuai', () => {
  const b = buat();
  b.teks('/form'); b.teks('abc');
  assert.match(b.pesan.at(-2).text, /tidak terbaca/);
  b.teks('25rb'); b.tekan('Makan'); b.teks('=HACK()'); b.teks('5/2/2027'); // bulan depan
  b.tekan('QRIS'); b.tekan('Lewati');
  assert.match(b.akhir(), /Periksa dulu/);
  assert.deepEqual(b.sel.Februari ?? {}, {});
  b.tekan('Simpan');
  assert.deepEqual([...b.sel.Februari[5]], [46423, "'=HACK()", 'Makan & Minum', '', 25000, 'QRIS', 'Form', '']);
  assert.match(b.akhir(), /Tersimpan.*Februari baris 5[\s\S]*Rp25\.000[\s\S]*Sisa anggaran.*Rp5\.000/);
});

test('foto struk: baca, ubah, simpan sekali saja', () => {
  const b = buat();
  b.foto();
  assert.match(b.akhir(), /Rp48\.500[\s\S]*Indomaret[\s\S]*14 Januari 2027/);
  assert.equal(b.claude[0].messages[0].content[0].type, 'image');
  b.tekan('Ubah'); b.tekan('Jumlah'); b.teks('50.000');
  assert.match(b.akhir(), /Rp50\.000/);
  const simpan = b.data('Simpan');
  b.klik(simpan);
  assert.match(b.akhir(), /terlewati Rp20\.000/);
  b.klik(simpan);
  assert.match(b.akhir(), /sudah disimpan/);
  assert.equal(Object.keys(b.sel.Januari).length, 1);
  assert.equal(b.sel.Januari[5][7], 'https://drive/x');
  assert.equal(b.file.length, 1);
});

test('dua struk sekaligus tidak tercampur', () => {
  const b = buat();
  b.foto(); const s1 = b.data('Simpan');
  b.foto(); const s2 = b.data('Simpan');
  b.klik(s1); b.klik(s2);
  assert.deepEqual(Object.keys(b.sel.Januari), ['5', '6']);
});

test('data wajib yang tidak terbaca ditanyakan sebelum disimpan', () => {
  const b = buat({ struk: { total: null, tanggal: null } });
  b.foto(); assert.match(b.akhir(), /belum terisi/);
  b.tekan('Simpan'); assert.match(b.akhir(), /Berapa jumlahnya/);
  b.teks('10rb'); b.tekan('Hari ini'); b.tekan('Simpan');
  assert.equal(b.sel.Januari[5][4], 10000);
});

test('gagal baca, bukan struk, atau tanpa kunci API: lanjut ke form', () => {
  for (const o of [{ stop: 'refusal' }, { struk: { adalah_struk: false } }, { apiKey: null }]) {
    const b = buat(o);
    b.foto(); assert.match(b.akhir(), /Berapa jumlahnya/);
  }
});

test('mata uang asing dan tahun lain tidak ikut tersimpan', () => {
  const b = buat({ struk: { mata_uang: 'USD', tanggal: '2026-12-30' } });
  b.foto(); assert.match(b.akhir(), /USD[\s\S]*di luar tahun buku 2027/);
  b.tekan('Simpan'); b.teks('10rb'); assert.match(b.akhir(), /Tanggal berapa/);
  b.teks('30/12/2026'); assert.match(b.pesan.at(-2).text, /untuk tahun 2027/);
  assert.deepEqual(b.sel.Januari ?? {}, {});
});

test('keamanan: kunci salah, orang lain, grup, dan update ganda', () => {
  const b = buat();
  b.post({ message: { chat: { id: 7, type: 'private' }, text: '/form' } }, 'salah');
  b.teks('/form', { id: 7, type: 'group' });
  assert.equal(b.pesan.length, 0);
  b.teks('/form', { id: 99, type: 'private' });
  assert.match(b.akhir(), /Bot ini pribadi[\s\S]*99/);
  const u = { update_id: 500, message: { chat: { id: 7, type: 'private' }, text: '/form' } };
  b.post(u); b.post(u);
  assert.equal(b.pesan.length, 2);
});

test('ringkasan dan batal', () => {
  const b = buat();
  b.foto(); b.tekan('Simpan'); b.teks('/ringkasan');
  assert.match(b.akhir(), /Januari 2027[\s\S]*Makan &amp; Minum: Rp48\.500 \/ Rp30\.000/);
  b.teks('/ringkasan maret'); assert.match(b.akhir(), /Belum ada/);
  b.teks('/form'); b.teks('/batal'); b.teks('halo');
  assert.match(b.akhir(), /Kirim foto struk/);
});
