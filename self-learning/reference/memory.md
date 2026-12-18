# Memori: menyimpan fakta, bukan prosedur

Prosedur → Skill. Fakta → memori. Salah tempat adalah penyebab utama pustaka Skill menjadi berisik: nilai konfigurasi, ID, nama field, dan preferensi user tidak pantas menjadi Skill.

## Kapan memakai memori

| Isi | Tempat |
|---|---|
| Cara melakukan sesuatu yang berulang | Skill |
| Fakta tentang lingkungan user (path, versi, nama proyek, preferensi) | memori |
| Fakta tentang layanan (endpoint, batas laju, kuirk) | memori + rujukan di Skill terkait |
| Hasil probe sekali pakai | ledger (`decision=none`) |
| Ramalan atau kesan ("sepertinya pakai X") | tidak disimpan |

## Skema record

```json
{
  "id": "env-project-toolchain",
  "kind": "fact",
  "subject": "project:toolchain",
  "statement": "Proyek ini memakai Python 3.11.4 dan pytest 8.2 lewat venv di .venv",
  "sources": ["python -V di .venv", "pip show pytest"],
  "confidence": "A",
  "created": "2026-10-24",
  "verified": "2026-10-24",
  "ttl_days": 180,
  "supersedes": null,
  "tags": ["env", "python"]
}
```

Aturan field:

- `id` stabil dan deskriptif; satu record = satu fakta yang bisa dinilai benar/salah. Fakta gabungan ("pakai Python 3.11 dan Postgres 16") dipecah.
- `statement` kalimat lengkap, tanpa kata "mungkin". Kalau ragu, keyakinannya yang diturunkan, bukan kalimatnya yang dibuat samar.
- `confidence` mengikuti skala yang sama dengan Skill: `A` probe, `B` sumber primer, `C` dua sumber sekunder, `U` belum terbukti.
- `ttl_days` sesuai laju perubahan: path lokal 365, versi runtime 90, harga/kurs 1, ID sesi jangka pendek 1, preferensi user 365 atau `null` (tidak kedaluwarsa).
- `supersedes` menunjuk `id` record lama yang digantikan. Record lama tidak dihapus, hanya ditandai.

## Menulis

1. Sebelum menulis, cari dulu record dengan `subject` sama. Kalau ada dan bertentangan, proses konflik di bawah.
2. Tulis hanya fakta yang belum ada. Jangan menyimpan ulang hal yang sudah tercatat sama persis.
3. Sertakan `sources` berupa perintah probe atau URL — bukan "dari pengalaman".
4. Keyakinan `A` hanya untuk fakta yang baru saja dibuktikan di lingkungan yang sedang dipakai.

## Konflik

Fakta bertentangan bukan alasan menimpa tanpa jejak.

| Situasi | Tindakan |
|---|---|
| Record lama lebih tua, sumber baru lebih kuat | tulis record baru, `supersedes` = id lama, keyakinan baru |
| Keduanya keyakinan setara, berbeda nilai | simpan keduanya, tandai `status: disputed`, cari probe penengah |
| Lingkungan berbeda (mesin A vs B) | ubah `subject` agar memuat lingkungannya, bukan memilih salah satu |
| Record baru ternyata salah | tandai `status: retracted`, pulihkan yang lama |

## Membaca

Sebelum memakai fakta untuk bertindak, periksa:

- `confidence` — `U` hanya boleh memicu pengumpulan bukti, bukan tindakan.
- `verified + ttl_days` — kalau lewat, verifikasi ulang murah lebih dulu (satu probe), jangan langsung dipakai.
- `status` — `disputed`/`retracted` tidak dipakai tanpa pengecekan baru.

## Ke vector DB

Pemetaan yang dipakai hampir semua vector store (Pinecone, Qdrant, Weaviate, pgvector, Chroma):

- Dokumen yang di-embed: `statement` saja, ditambah `subject` sebagai awalan.
- `metadata`: `id`, `kind`, `subject`, `confidence`, `verified`, `ttl_days`, `status`, `tags`.
- Filter sebelum pencarian: `confidence != "U"` dan `verified` masih dalam TTL. Filter ini lebih murah daripada embedding ulang.
- Satu record = satu titik. Jangan menaruh banyak fakta dalam satu dokumen panjang: TTL dan konflik menjadi mustahil dikelola.
- Saat record digantikan, hapus/tandai titik lama agar tidak muncul sebagai hasil pencarian yang sudah usang.

Contoh dengan antarmuka generik (sesuaikan dengan SDK yang Anda pakai):

```python
def remember(store, record):
    store.upsert(
        id=record["id"],
        embedding=embed(record["subject"] + " — " + record["statement"]),
        metadata={k: record[k] for k in
                  ("kind", "subject", "confidence", "verified", "ttl_days", "status")},
        text=record["statement"],
    )

def recall(store, query, today, max_age_days=None):
    hits = store.search(embed(query), top_k=10, filter={"confidence": {"$ne": "U"}})
    return [h for h in hits if is_fresh(h.metadata, today, max_age_days)]
```

Tanpa vector store: satu berkas JSONL per `subject` sudah cukup sampai ratusan record, dan lebih mudah diaudit. `python scripts/memory.py export --out memory-export.jsonl` menghasilkan satu baris per record aktif yang layak dipakai:

```json
{"id": "env-python", "text": "env:python - Proyek memakai Python 3.11.4 lewat .venv",
 "metadata": {"id": "env-python", "kind": "fact", "subject": "env:python", "confidence": "A",
              "verified": "2026-12-18", "ttl_days": 90, "status": "active", "tags": ["env"]}}
```

`text` untuk di-embed, `metadata` untuk filter. Record yang `retracted`, `superseded`, `disputed`, berkeyakinan `U`, atau sudah lewat TTL tidak diekspor — titik usang di vector store lebih berbahaya daripada tidak ada titik.

## Yang tidak masuk memori

- Kredensial, token, cookie, kunci API. Kalau perlu dirujuk, simpan **lokasinya** ("kunci ada di `.env` sebagai `API_KEY`"), bukan nilainya.
- Data pribadi user yang tidak relevan dengan tugas.
- Isi berkas rahasia, wawancara, atau data pelanggan.
- Kesimpulan tentang orang ("user tidak sabar"). Memori tentang fakta, bukan penilaian.

## Pemeliharaan

```bash
python scripts/memory.py audit
```

Yang dicari: record lewat TTL, keyakinan `U` yang menganggur terlalu lama (hapus atau buktikan), dan record `disputed` yang tak pernah selesai. Record `U` yang lebih dari 30 hari dan tidak pernah dipakai adalah kandidat penghapusan — memori yang tidak dipercaya tidak layak disimpan.

Audit juga menandai record tanpa `sources`. Keluar dengan kode 1 bila ada temuan, sehingga bisa dipakai sebagai langkah pemeriksaan sebelum memori dipercaya.
