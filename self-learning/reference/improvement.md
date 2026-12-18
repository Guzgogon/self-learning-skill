# Memperbaiki Skill yang ada

Patch, jangan tulis ulang. Menulis ulang seluruh Skill setelah satu kegagalan menghapus detail yang telah terbukti bekerja dan mengembalikan bug yang dulu sudah diperbaiki.

## Triage sebelum mengubah apa pun

Catat dulu: **tugasnya apa, skill-nya berisi apa, yang gagal apa, buktinya apa.** Tanpa tiga hal pertama, perbaikannya adalah tebakan.

| Gejala yang diamati | Kecenderungan penyebab | Perbaikan yang tepat |
|---|---|---|
| Skill tidak terpanggil padahal relevan | deskripsi terlalu sempit / tidak memuat kata kunci user | tambahkan kata kunci konkret ke `description` |
| Skill terpanggil untuk hal yang tidak relevan | deskripsi terlalu luas | persempit: sebut kapan **tidak** dipakai |
| Agent salah memilih di antara beberapa skill | deskripsi hampir kembar | bedakan dengan tegas, atau gabungkan |
| Langkah benar ada tapi terlewat | instruksi tidak menonjol, terlalu panjang | pindahkan ke atas, jadikan checklist, pakai "WAJIB" |
| Agent menambah langkah sendiri | derajat kebebasan terlalu tinggi pada bagian rapuh | ganti dengan perintah persis |
| Agent memilih opsi yang salah | terlalu banyak pilihan | satu default + satu jalan keluar |
| Hasil benar di satu versi, salah di versi lain | versi tidak dicatat | tambah syarat versi, simpan "cara lama" di blok terpisah |
| Gagal hanya pada input tertentu | kasus tepi tidak tercakup | tambah satu bagian spesifik + probe untuk kasus itu |
| Skill diikuti dengan benar tapi tetap gagal | bukan salah skill (tool down, izin, input buruk) | jangan ubah skill; catat di ledger sebagai `none` |

## Patch minimal

1. Tambah **satu** bagian, contoh, atau peringatan yang langsung menutup celah itu. Jangan merestrukturisasi seluruh berkas pada saat yang sama.
2. Tempatkan di posisi yang akan terbaca: bagian rapuh naik ke dekat atas; detail panjang turun ke `reference/`.
3. Tambahkan contoh konkret (input → output benar). Satu contoh nyata lebih kuat daripada tiga paragraf penjelasan.
4. Perbarui bagian `## Sumber`: sumber baru, tanggal, keyakinan. Jangan biarkan tanggal lama di atas isi baru.
5. Masukkan kasus yang gagal ke `evals/` sebagai kasus regresi.

## Kalau satu Skill membengkak

Tanda: `SKILL.md` melewati 500 baris, atau bagian-bagiannya mulai membahas domain berbeda.

- Pindahkan detail ke `reference/<topik>.md`, tautkan **satu tingkat** dari `SKILL.md`.
- Kalau isinya benar-benar kemampuan yang berbeda (misalnya "membaca PDF" vs "mengisi formulir PDF"), pisahkan menjadi dua Skill dengan deskripsi yang tidak tumpang tindih.
- Setelah memisah, periksa pemilihan: dua Skill dengan deskripsi mirip akan saling rebut dan hasilnya lebih buruk daripada satu Skill yang jelas.

## Versioning

Tulis di kepala `## Sumber` (atau di ledger) baris seperti:

```
Versi skill: 3 | Diperbarui: 2026-12-18 | Berlaku untuk: paket 2.4.x
```

Aturan:

- Patch kecil: naikkan versi, perbarui tanggal, catat satu baris apa yang berubah.
- Perubahan yang mengubah perilaku (API baru, alur baru): simpan cara lama di blok `<details>` berjudul "Cara lama (versi lama)" alih-alih menghapus. Informasi usang yang diberi label lebih murah daripada pengetahuan yang hilang.
- Jangan menyimpan pernyataan waktu-sensitif di badan utama ("sebelum Agustus 2025 pakai X"). Pindahkan ke blok cara lama.

## Rollback

Kalau patch membuat hasil lebih buruk:

1. Kembalikan ke versi sebelumnya (git checkout bila Skill berada di repo; kalau tidak, salinan berkas sebelum patch).
2. Catat di ledger: patch apa, mengapa gagal, bukti apa.
3. Kasus yang memicu patch tetap disimpan di `evals/` sebagai kasus yang belum terselesaikan — supaya tidak dilupakan dan tidak diulang dengan pendekatan yang sama.

Jangan menumpuk patch di atas patch yang terbukti buruk. Kembali dulu, lalu coba pendekatan berbeda.

## Deprecation

Hapus atau pensiunkan Skill bila:

- Fungsinya sudah tercakup Skill lain (setelah digabung dan diuji).
- Tidak pernah dipakai selama beberapa audit berturut-turut dan tidak ada di ledger.
- Bergantung pada layanan/API yang sudah tidak ada.

Sebelum menghapus: sebutkan ke user, dan pastikan pengetahuan yang masih berlaku sudah dipindahkan. Hapus `<nama-skill>` beserta `evals/`-nya, lalu catat di ledger sebagai `decision=none` dengan alasan.

## Setelah setiap patch

```
- [ ] Satu perubahan, satu alasan, satu bukti
- [ ] Bagian Sumber diperbarui (sumber, tanggal, versi, keyakinan)
- [ ] Kasus yang gagal masuk evals/
- [ ] validate_skill.py lulus
- [ ] Kasus yang dulu gagal dijalankan ulang dan sekarang lulus
- [ ] Skill lain yang bertetangga diperiksa deskripsinya (tidak jadi tumpang tindih)
```
