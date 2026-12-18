# Prosedur: membandingkan arsip dengan pustaka saat ini

Padanan dari `scripts/library_diff.py` untuk agent tanpa eksekusi kode. Semua langkah hanya membaca berkas; arsip tidak diekstrak dan tidak ada yang ditulis. Bentuk arsip dan manifest ada di [library-pack.md](library-pack.md).

Tujuan: melihat apa yang berbeda antara sebuah arsip pustaka dan direktori pustaka saat ini — atau antara dua arsip — sebelum memulihkan atau membagikannya.

## Langkah

1. Tiap sisi (kiri dan kanan) boleh berupa direktori pustaka Skill atau arsip zip. Sisi harus ada; berkas yang ada tetapi bukan arsip zip → sampaikan dan berhenti.
2. Susun daftar Skill untuk tiap sisi:
   - **direktori pustaka** — anak direktori yang berisi `SKILL.md`; berkas tiap Skill = `SKILL.md`, semua berkas di `reference/`, dan semua berkas di `evals/` (aturan sama dengan [library-pack.md](library-pack.md));
   - **arsip zip** — entri dikelompokkan per direktori Skill (abaikan `manifest.json`);
   - deskripsi tiap Skill = `description` di frontmatter `SKILL.md`, spasi berurutan dirapikan.
3. Bandingkan berdasarkan nama direktori Skill:
   - Skill yang hanya ada di sisi kiri; Skill yang hanya ada di sisi kanan;
   - untuk Skill yang ada di kedua sisi: deskripsi berbeda (tampilkan kedua deskripsi, potong 120 karakter), dan berkas berbeda — ditambah (`+`), dihapus (`-`), atau berubah isinya (`~`, bandingkan isi byte).
4. Tampilkan berurutan: `Hanya di <kiri>`, `Hanya di <kanan>`, `Deskripsi berbeda`, `Berkas berbeda`. Bagian tanpa temuan ditulis `tidak ada`.
5. Akhiri dengan ringkasan: `hanya kiri | hanya kanan | deskripsi beda | berkas beda`.
6. Batas: jangan mengekstrak arsip atau menulis berkas apa pun; "berubah" berarti isi byte berbeda; berkas yang sama di kedua sisi tidak ditampilkan.

## Bentuk laporan

```
== Bandingkan pustaka.zip <-> ~/.claude/skills
   Skill: 2 <-> 2

== Hanya di pustaka.zip (1)
   - skill-lama

== Hanya di ~/.claude/skills (1)
   - skill-baru

== Deskripsi berbeda (1)
   - skill-ubah
      kiri : Versi satu.
      kanan: Versi dua.

== Berkas berbeda (1)
   - skill-ubah
      + reference/tambahan.md
      - reference/lama.md
      ~ SKILL.md

== Ringkasan
   hanya kiri: 1 | hanya kanan: 1 | deskripsi beda: 1 | berkas beda: 3
```

## Batas

- Jangan menganggap deskripsi yang hanya beda spasi sebagai berbeda — rapikan dulu spasinya.
- Jangan membandingkan berkas di luar `SKILL.md`, `reference/`, dan `evals/` untuk sisi direktori.
- Jangan menyebut Skill sebagai "lebih baru" atau "lebih baik"; sebut hanya ada selisih dan arahnya.
- Jangan mengubah arsip maupun direktori pustaka.
