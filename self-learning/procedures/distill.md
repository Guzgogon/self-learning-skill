# Prosedur: menyaring catatan menjadi draf Skill

Padanan dari `scripts/distill.py` untuk agent tanpa eksekusi kode. Semua langkah hanya butuh baca-tulis berkas. Kerangka dan aturan validasinya ada di [skill-scaffold.md](skill-scaffold.md); format Skill ada di [../reference/skill-authoring.md](../reference/skill-authoring.md).

Tujuan: catatan sesi atau daftar perintah yang sudah terbukti diangkat menjadi **draf** `SKILL.md` — bukan Skill selesai. Bagian yang butuh riset tetap dibiarkan placeholder.

## Bentuk berkas masukan

Berkas teks, dibaca per baris:

```
# Sesi 2026-12-18
langkah: 1. Pasang paket
langkah: Jalankan perintah ekspor
perintah: python -m pytest -q
gagal: "404 di /export" | endpoint salah | pakai /exports
```

| Baris | Arti |
|---|---|
| `langkah: ...` | langkah yang dijalankan → bagian `## Langkah` |
| `perintah: ...` | perintah yang terbukti berhasil → bagian `## Verifikasi` |
| `gagal: gejala \| penyebab \| tindakan` | kegagalan yang muncul → tabel `## Gagal dan penanganannya` |
| kosong atau berawalan `#` | diabaikan |
| lainnya, bila ada penanda di berkas | diabaikan |
| lainnya, bila **tidak ada** penanda | seluruhnya dianggap perintah yang terbukti berhasil (daftar perintah) |

Penanda tidak peka huruf besar-kecil, boleh didahului `- ` atau `* `.

## Langkah

1. Baca berkas masukan. Tidak bisa dibaca → sampaikan dan berhenti.
2. Periksa tiap baris berpenanda:
   - `langkah:` tanpa isi → ERROR. Buang nomor lama di awal teks (`1. `, `2) `), lalu catat sebagai satu langkah.
   - `perintah:` → catat satu perintah; perintah yang kembar dibuang dengan urutan pertama dipertahankan.
   - `gagal:` → pecah dengan `|`; paling banyak tiga kolom (lebih → ERROR). Gejala kosong → ERROR. Kolom yang kurang atau kosong ditulis `-`.
3. Ada ERROR → sampaikan semuanya ke user, jangan menulis apa pun.
4. Tidak ada langkah, perintah, maupun kegagalan yang terbaca → sampaikan dan berhenti.
5. Buat kerangka lewat prosedur scaffold di [skill-scaffold.md](skill-scaffold.md) dengan nama dan deskripsi dari user; jangan menimpa kerangka yang sudah ada kecuali user memintanya.
6. Isi hanya bagian yang datanya ada, tanpa menyentuh bagian lain:
   - `## Langkah` → daftar bernomor `1. ...` yang diurutkan ulang.
   - `## Verifikasi` → satu blok kode berpagar, satu perintah per baris.
   - `## Gagal dan penanganannya` → baris header tabel, baris pemisah, lalu baris data.
7. Bagian yang tidak ada datanya tetap berisi placeholder. Jangan mengarang isi `Ringkas`, `Kapan dipakai`, `Prasyarat`, atau `Sumber`: itu dari riset, bukan dari catatan sesi.
8. Jalankan prosedur validasi di [skill-scaffold.md](skill-scaffold.md) pada kerangka hasilnya; ERROR wajib diperbaiki, WARNING disebut satu per satu.
9. Balas dengan ringkasan: jumlah langkah, perintah, dan kegagalan yang terisi; bagian yang terisi; bagian yang masih berisi placeholder; hasil validasi.

## Contoh hasil

Masukan:

```
langkah: Pasang paket
langkah: Jalankan ekspor
perintah: python -m pytest -q
perintah: python -m pytest -q
gagal: "404 di /export" | endpoint salah | pakai /exports
```

Bagian yang terisi di `SKILL.md`:

````markdown
## Langkah

1. Pasang paket
2. Jalankan ekspor

## Verifikasi

```
python -m pytest -q
```

## Gagal dan penanganannya

| Gejala | Penyebab | Tindakan |
|---|---|---|
| "404 di /export" | endpoint salah | pakai /exports |
````

Perintah kembar tinggal satu. Bagian `Ringkas`, `Kapan dipakai`, `Prasyarat`, dan `Sumber` masih placeholder dan disebutkan di jawaban.

## Batas

- Jangan menambah langkah, perintah, atau kegagalan yang tidak ada di berkas masukan.
- Kegagalan tanpa penyebab atau tindakan tetap ditulis dengan `-`, bukan dikarang.
- Draf yang lolos validasi bukan berarti Skill siap: status tetap `draft`, dan bagian hasil riset serta evaluasinya belum diisi.
