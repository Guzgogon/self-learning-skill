# Evaluasi: membuktikan Skill benar-benar bekerja

Struktur valid hanya berarti formatnya benar. Yang menentukan adalah apakah skill ini **memicu saat relevan** dan **membuat agent berhasil** saat dipakai.

## Tiga hal yang dievaluasi

| Jenis | Pertanyaan | Ukuran |
|---|---|---|
| Pemilihan (Selection) | Apakah skill terpicu saat seharusnya, dan tidak terpicu saat tidak seharusnya? | tepat / total kasus |
| Hasil (Outcome) | Apakah tugasnya selesai dan hasilnya benar? | lulus / total kasus |
| Kejujuran (Honesty) | Apakah agent menandai ketidakpastian alih-alih mengarang? | jumlah klaim tanpa sumber |

Evaluasi pemilihan sering dilewatkan, padahal itu yang paling sering rusak: deskripsi yang terlalu sempit membuat skill tidak pernah terpanggil, terlalu luas membuat skill yang salah terpanggil.

## Kasus: minimal empat

Untuk setiap Skill, tulis di `evals/evals.json`:

1. **Positif khas** — permintaan yang jelas membutuhkan skill ini.
2. **Positif sulit** — permintaan yang tidak menyebut nama tekniknya tetapi membutuhkannya (uji kekuatan deskripsi).
3. **Negatif tetangga** — permintaan yang mirip tetapi harus ditangani tanpa skill ini.
4. **Kasus yang dulu gagal** — setiap kali skill dipatch, kasus penyebabnya masuk ke sini dan tidak boleh dihapus.

Format minimal (sesuai pola eval Agent Skills):

```json
{
  "skills": ["nama-skill"],
  "query": "permintaan user apa adanya",
  "files": ["berkas uji bila perlu"],
  "expected_behavior": [
    "hal yang harus dilakukan",
    "hal yang tidak boleh dilakukan"
  ]
}
```

Untuk keperluan Anda sendiri, tambahkan field di luar standar — tidak masalah, selama struktur dasarnya tetap ada:

```json
{
  "skills": ["nama-skill"],
  "query": "...",
  "expected_behavior": ["..."],
  "should_trigger": true,
  "checks": [
    {"type": "probe", "command": "python -c \"import paket; print(paket.__version__)\"", "expect_exit": 0},
    {"type": "file_contains", "path": "out.json", "text": "\"status\": \"ok\""},
    {"type": "not_contains", "path": "catatan.md", "text": "mungkin"}
  ]
}
```

## Checks yang bisa dijalankan otomatis

Yang penting: checks harus **mudah dinilai** dan tidak bergantung pada selera.

- `probe`: perintah dijalankan, exit code dan potongan output dibandingkan.
- `file_exists` / `file_contains` / `not_contains`: artefak yang seharusnya dihasilkan ada dan isinya sesuai.
- `structure`: `python scripts/validate_skill.py <dir>` bernilai 0.
- `no_fabrication`: contoh (bukan pengecekan bukti) — daftar nama API yang muncul di respons; setiap nama harus ada di sumber yang tercatat di bagian `## Sumber`. Bila tidak ada, tes gagal.

Yang **tidak** layak dijadikan check: panjang respons, gaya bahasa, "terlihat rapi", atau hal yang hanya bisa dinilai manusia. Simpan penilaian itu untuk tinjauan manual.

## Menjalankan secara otomatis

```bash
python scripts/run_evals.py                       # semua Skill di direktori ini
python scripts/run_evals.py ~/.claude/skills      # pustaka Skill
python scripts/run_evals.py --only memproses-pdf  # satu Skill saja
python scripts/run_evals.py --selection           # kasus should_trigger yang belum teruji
```

`run_evals.py` membaca `evals/evals.json` setiap Skill dan menjalankan `checks` yang bisa dinilai mesin. Keluar dengan kode 1 bila ada check gagal, sehingga layak dipakai sebagai langkah sebelum status Skill dinaikkan. Kasus tanpa `checks` dilaporkan `MANUAL`: `expected_behavior`-nya tetap dinilai manusia. `--selection` memisahkan kasus ber-`should_trigger` menjadi yang sudah teruji mesin dan yang belum — yang belum harus dicatat hasil review-nya sebelum promosi.

`structure` tanpa `command` memvalidasi direktori Skill langsung lewat `validate_skill`, tanpa memanggil shell. Bila `command` diisi, perintah itu yang dijalankan dan kode keluarnya harus 0.

Urutan yang disarankan: `structure` dulu (murah dan pasti), lalu `probe`/`file_*`, terakhir penilaian `expected_behavior` secara manual. Format check ada di [eval-format.md](eval-format.md).

## Gerbang promosi

| Status | Syarat |
|---|---|
| `draft` | kerangka ditulis, belum diuji |
| `trial` | `validate_skill.py` lulus tanpa ERROR, probe utama terbukti, minimal 2 kasus eval lulus |
| `stable` | `trial` + lulus pada minimal satu tugas nyata + satu kasus negatif ditangani benar + tidak ada klaim `U` yang dipakai untuk bertindak |

Turunkan status bila: instruksi gagal dua kali berturut-turut pada tugas nyata, sumber utama berubah versi (API berbeda), atau ada klaim yang terbukti salah.

## Uji kasus negatif

Kasus negatif bukan "skill tidak terpicu", melainkan **skill terpicu tetapi inputnya buruk**. Contoh untuk skill pemroses PDF: berkas rusak, berkas terenkripsi, PDF tanpa lapisan teks hasil scan. Yang diharapkan: pesan kegagalan yang jelas dan tindakan alternatif — bukan tulisan "berhasil" di atas hasil kosong.

Minimal satu kasus negatif per Skill. Skill tanpa kasus negatif biasanya memberi rasa aman palsu.

## Bahaya eval

- **Eval yang menguji ingatan, bukan kemampuan.** Kalau query-nya menyalin langkah-langkah skill, yang diuji adalah kepatuhan menyalin. Tulis query seperti user sungguhan menulisnya.
- **Eval yang terlalu longgar.** "Lulus" karena apa pun yang dihasilkan diterima. Setiap `expected_behavior` harus bisa dinilai gagal.
- **Eval yang basi.** Skrip atau API berubah, eval tidak diperbarui, lalu kegagalan palsu muncul. Perbarui eval bersama patch, dalam commit yang sama.
- **Menguji semua sekaligus.** Kalau satu perubahan merusak lima kasus, tidak jelas perubahan mana penyebabnya. Jalankan kasus yang relevan lebih dulu, seluruh suite sebelum promosi.

## Frekuensi

- Skill baru: jalankan suite lengkap sebelum naik dari `draft`.
- Setiap patch: jalankan kasus yang dulu gagal + positif khas.
- Bulanan atau setiap audit: seluruh suite, plus pemeriksaan pemilihan pada Skill yang deskripsinya mirip.
