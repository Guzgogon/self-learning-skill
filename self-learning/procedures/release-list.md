# Prosedur: mendaftar arsip rilis bertanggal beserta catatannya

Padanan dari `scripts/release_list.py` untuk agent tanpa eksekusi kode. Semua langkah hanya membaca berkas; tidak ada yang ditulis atau diubah.

Tujuan: mencetak daftar arsip rilis `release-<tanggal>.zip` di satu direktori rilis, urut tanggal, beserta jumlah Skill dan berkas dari `manifest.json` serta ada atau tidaknya berkas catatan `release-<tanggal>.md` di sebelahnya.

## Langkah

1. Direktori rilis harus ada dan berupa direktori; bukan direktori → sampaikan `[GAGAL] bukan direktori: <dir>` dan berhenti.
2. Kumpulkan berkas `release-<YYYY-MM-DD>.zip` di direktori rilis, urut tanggal; berkas lain (mis. `release-lain.zip`, `README.md`, atau catatan `.md`) dan direktori bernama `release-<tanggal>.zip` dilewati. Tanpa arsip → tulis `tidak ada arsip release-<tanggal>.zip di sini` dan berhenti.
3. Untuk tiap arsip, baca `manifest.json` di dalamnya dan ambil jumlah Skill (banyak entri `skills`) serta jumlah berkas (jumlah `files` tiap entri). Tanda `[rusak]` dengan alasannya bila:
   - berkasnya bukan arsip zip;
   - `manifest.json` tidak ada di arsip;
   - isinya bukan JSON yang sah;
   - bukan objek dengan daftar `skills`;
   - entri `skills` bukan objek, atau `files`-nya bukan bilangan bulat tidak negatif.
4. Untuk tiap arsip, periksa juga berkas catatan `release-<tanggal>.md` di direktori rilis yang sama: `catatan: ada` atau `catatan: tidak ada`.
5. Tampilkan berurutan: `<tanggal>  <nama-arsip>  <N> Skill | <M> berkas | catatan: ada`, atau `<tanggal>  <nama-arsip>  [rusak] <alasan> | catatan: ada`. Arsip yang rusak tetap ditampilkan dan tidak menggagalkan daftar.
6. Akhiri dengan `arsip: N | rusak: M | catatan: K` (K = jumlah arsip yang punya berkas catatan di sebelahnya).

## Bentuk laporan

```
== Daftar rilis ~/rilis (3 arsip)
   2026-12-18  release-2026-12-18.zip  1 Skill | 1 berkas | catatan: tidak ada
   2026-12-19  release-2026-12-19.zip  2 Skill | 4 berkas | catatan: ada
   2026-12-20  release-2026-12-20.zip  [rusak] manifest.json tidak ada | catatan: tidak ada
== Ringkasan
   arsip: 3 | rusak: 1 | catatan: 1
```

## Batas

- Jangan menulis atau mengubah berkas apa pun; pendaftaran ini hanya membaca.
- Jangan menggagalkan daftar karena ada arsip yang rusak; laporkan `[rusak]` lalu lanjut ke arsip berikutnya.
- Jangan mengarang jumlah Skill atau berkas; ambil dari `manifest.json` di dalam arsip.
- Jangan menganggap berkas catatan ada hanya karena namanya mirip; harus `release-<tanggal>.md` di direktori yang sama dan berkasnya ada.
- Jangan mengklaim daftar sudah dibuat bila direktori rilis tidak sah; sampaikan kegagalannya.
