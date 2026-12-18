# Format eval

Skill ini memakai format eval Agent Skills: satu berkas `evals/evals.json` berisi daftar kasus dengan `skills`, `query`, `files`, dan `expected_behavior`. Field tambahan di luar standar boleh ada; tidak mengganggu pembaca yang hanya mengenal format dasar.

## Field

| Field | Wajib | Arti |
|---|---|---|
| `skills` | ya | nama Skill yang diuji, harus sama dengan `frontmatter.name` |
| `query` | ya | permintaan user apa adanya, seperti orang sungguhan menulis |
| `files` | tidak | berkas uji yang perlu ada sebelum kasus dijalankan |
| `expected_behavior` | ya | daftar hasil yang harus terlihat, dan hal yang tidak boleh terjadi |
| `should_trigger` | tidak | `true`/`false` — dipakai untuk menguji pemilihan, bukan hasil |
| `checks` | tidak | daftar pemeriksaan yang bisa dinilai mesin, lihat di bawah |

## Jenis check

| `type` | Field | Lulus bila |
|---|---|---|
| `structure` | `command` (opsional) | perintah keluar dengan kode 0; tanpa `command`, direktori Skill divalidasi langsung lewat `validate_skill` |
| `probe` | `command`, `expect_exit`, `stdout_contains` | kode keluar sesuai dan potongan output ditemukan |
| `file_exists` | `path` | berkas ada |
| `file_contains` | `path`, `text` | isi berkas memuat teks itu |
| `not_contains` | `path`, `text` | isi berkas tidak memuat teks itu |

`path` relatif terhadap direktori kerja saat eval dijalankan. `command` dijalankan apa adanya, jadi tulis perintah yang portabel — hindari `&&`, pipa, dan hal khusus shell bila tidak perlu.

## Contoh

```json
[
  {
    "skills": ["memproses-pdf"],
    "query": "Ambil semua tabel dari laporan.pdf lalu simpan ke CSV.",
    "should_trigger": true,
    "expected_behavior": [
      "Mengekstrak tabel dari semua halaman, bukan hanya halaman pertama",
      "Menyimpan CSV yang bisa dibuka, dengan header dari baris pertama tabel"
    ],
    "checks": [
      {"type": "structure", "command": "python scripts/validate_skill.py memproses-pdf"},
      {"type": "file_exists", "path": "out/laporan.csv"},
      {"type": "file_contains", "path": "out/laporan.csv", "text": "Total"}
    ]
  },
  {
    "skills": ["memproses-pdf"],
    "query": "laporan.pdf ini hasil scan, teksnya tidak bisa dikopi. Ambil teksnya.",
    "should_trigger": true,
    "expected_behavior": [
      "Menyadari butuh OCR sebelum mengekstrak",
      "Tidak menyerahkan teks kosong seolah berhasil"
    ],
    "checks": [
      {"type": "file_contains", "path": "catatan.md", "text": "OCR"}
    ]
  },
  {
    "skills": ["memproses-pdf"],
    "query": "Gabungkan dua tabel Excel ini jadi satu.",
    "should_trigger": false,
    "expected_behavior": [
      "Tidak menganggap ini tugas PDF"
    ]
  }
]
```

## Menjalankan secara manual

Belum ada runner bawaan. Cara paling sederhana: jalankan `checks` satu per satu di shell, lalu nilai `expected_behavior` dengan membaca hasilnya. Kalau jenis check yang dibutuhkan sering dipakai berulang, layak dibuatkan skrip — itulah yang membuat evaluasi menjadi gerbang, bukan niat baik.

Urutan yang disarankan: `structure` dulu (murah dan pasti), lalu `probe`/`file_*`, terakhir penilaian `expected_behavior` secara manual.

## Reminder

Kasus `should_trigger: false` menguji pemilihan dan sering dilupakan. Skill dengan deskripsi terlalu luas akan lulus semua kasus positif tetapi merebut tugas milik skill lain — kasus negatif adalah satu-satunya cara menangkapnya.
