# Dokumentasi Pekerjaan — Konsolidasi Playbook SATUSEHAT

Snapshot data: **crawl 30 Desember 2026 (33 modul)** · Lampiran Standar Terminologi v10.3 (30 Jun 2026)

## Tujuan
Menyatukan playbook interoperabilitas SATUSEHAT dan lampirannya (yang di situs resminya terpisah halaman dan formatnya berulang) menjadi satu dokumentasi yang:

- menampilkan variabel use case beserta elemen FHIR dan nilainya (.code dan .display di baris terpisah, * = wajib, pilihan jawaban sebagai daftar system–code–display–keterangan);
- mengecek konsistensi antar playbook (crosscheck variabel dan crosscheck per resource);
- **mengikuti perubahan situs SATUSEHAT tanpa kehilangan versi lama**;
- menerima revisi kontributor yang terpisah dari data dasar SATUSEHAT.

## Keluaran
| Keluaran | Isi |
|---|---|
| Halaman web (artifact / GitHub Pages) | Per use case, Konsolidasi, Struktur induk–anak, Ringkasan Resource, **Status pantauan**, Revisi kontributor, Dokumentasi |
| `SATUSEHAT_Semua_UseCase_Crosscheck.xlsx` | Panduan, Ringkasan Crosscheck, Konsolidasi, Ringkasan Resource, Resource - Nilai, Struktur Induk-Anak, 1 sheet per use case, Daftar Pilihan & Lampiran |
| `satusehat_structured_all_20261230.json` | Variabel + konsep + hierarki + deskripsi + ringkasan resource |
| `satusehat_playbook_raw_20261230.json` | Hasil crawl 33 halaman modul + 22 halaman lampiran |
| `riwayat-variabel.json` | Riwayat tiap variabel: kapan muncul, kapan hilang, dan isinya saat terakhir terlihat |
| `docs/versi-modul.json` | Hasil pengecekan pembaruan terakhir, dibaca oleh menu Status pantauan |

## Cara mengecek pembaruan SATUSEHAT

```bash
python src/cek_update.py          # bandingkan situs dengan dataset, tulis docs/versi-modul.json
python src/crawl/fetch_pages.py   # ambil ulang semua halaman -> data/crawl_baru.json
```

`cek_update.py` membandingkan tiga hal per modul: tanggal **Terakhir disunting**, **versi teratas** di tabel Riwayat Perubahan, dan **jumlah blok halaman**. Yang ketiga penting karena halaman bisa berubah tanpa entri riwayat baru — persis yang terjadi pada modul Imunisasi (disunting 25 Nov 2026, riwayat teratas tetap v2.7 dari 2024).

Hasilnya tampil di menu **Status pantauan** di halaman: modul mana yang sudah sama dengan data di sini, mana yang berbeda, dan apa isi perubahan versi terbarunya. Halaman tidak bisa menghubungi situs SATUSEHAT sendiri (diblokir lintas-domain), jadi isinya adalah hasil pengecekan terakhir yang dijalankan pengelola.

Agar skrip bisa mengunduh, domain `satusehat.kemkes.go.id` perlu diizinkan di claude.ai → Settings → Capabilities.

## Penandaan versi: tidak ada yang hilang

Setiap variabel dicatat di `riwayat-variabel.json` beserta kapan ia pertama terlihat, kapan terakhir terlihat, dan **isinya saat terakhir terlihat**.

- Variabel yang dihapus SATUSEHAT **tidak ikut terhapus di sini**. Isinya dikembalikan ke dalam dataset, diberi id berakhiran `-A`, ditandai <kbd>arsip · hilang sejak …</kbd>, dan daftar pilihan yang dirujuknya ikut dipertahankan.
- Variabel yang baru muncul ditandai <kbd>baru · tanggal</kbd>.
- Keduanya ikut terbawa pencarian (cari `arsip` atau `baru`).

## Pembaruan situs SATUSEHAT (crawl 30 Des 2026)

Dibandingkan snapshot 7 Okt 2026, **14 modul berubah dan 1 modul baru muncul**:

| Modul | Dulu | Sekarang | Inti perubahan |
|---|---|---|---|
| **Unit Pengelola Darah (UPD)** | — | **v1.1** (1 Des 2026) | modul baru, 28 variabel; BiologicallyDerivedProduct, Volume Darah |
| Resume Medis Rawat Jalan | v6.3 | **v7.0** | Laporan Tindakan/Prosedur Medis (Composition), bab Alat Kesehatan (Alkes), `Encounter.extension`, Status Pengunjung / Kunjungan Spesialisasi / Episode Pelayanan, obat kronis, Surat Perintah Rawat Inap |
| Rawat Inap | v5.2 | **v6.0** | sama seperti Rawat Jalan |
| IGD | v5.2 | **v6.1** | opsi Dead on Arrival, Luka-luka, False emergency; ambang Humpty Dumpty (≥12) dan Edmonson (≥90) |
| Kefarmasian | v1.3 | **v1.4** | bab pengiriman kebutuhan stok obat di luar kunjungan |
| ANC | v2.5 | **v2.6** | Pemberian Buku KIA, Ibu Hamil Berisiko Mempunyai Bayi Prematur |
| INC | v2.7 | **v2.8** | Aborsi atas Indikasi Kedaruratan Medis & Akibat Perkosaan |
| Neonatus | v2.7 | **v2.8** | Perawatan Metode Kanguru, Balita Menggunakan Buku KIA |
| MTBS | v1.0 (PDF) | **v1.1** (web) | Balita Menggunakan Buku KIA; halaman web kini lengkap, jadi sumbernya pindah dari PDF ke web |
| Data Kelahiran | v1.0 | **v1.1** | **menghapus variabel Data Ibu** |
| TTE | v1.0 | **v1.1** | `Task.extension.documentName` |
| Imunisasi | — | — | halaman disunting 25 Nov 2026 tanpa entri riwayat baru |
| Registrasi Jantung | v1.0 lama | **Simplifikasi Registrasi Jantung v1.0** | halaman menyusut; 12 variabel lama hilang |
| Registrasi Stroke | v1.0 lama | **Simplifikasi Registrasi Stroke v1.0** | halaman menyusut; 23 variabel lama hilang |

Total: **111 variabel baru**, **54 variabel hilang** (semuanya tersimpan sebagai arsip).

**Rawat Jalan, ANC, dan HIV belum ikut diperbarui.** Ketiganya adalah modul yang dikurasi manual (bukan ekstraksi otomatis), dan pasangan konsep manual di `model.py` terikat pada nama variabel hasil kurasi itu. Menggantinya dengan ekstraksi otomatis akan merusak crosscheck yang sudah ada, jadi ketiganya ditandai **tertinggal** di menu Status pantauan sampai dikurasi ulang.

## Angka utama
| Ukuran | Jumlah |
|---|---|
| Playbook / use case | **33** (3 dikurasi manual: ANC, Rawat Jalan, HIV · 30 ekstraksi otomatis) |
| Sumber PDF (dibaca dari Google Drive) | 6 (HIV, Klaim, Mata, UBM, Rabies, MCU) |
| Halaman lampiran terminologi per modul | 22 |
| Variabel | **2.316** (198 kurasi manual · 2.118 otomatis), termasuk **54 arsip** |
| Variabel baru pada crawl ini | 111 |
| Konsep setelah deduplikasi | 1.644 |
| Konsep yang muncul di ≥2 use case | 361 (137 di >2 use case) |
| Tahap yang hanya merujuk ke modul lain (judul + tautan) | 72 |
| Elemen pelengkap dari playbook lain | 220 baris di 133 variabel |
| Variabel yang punya induk | 1.694 dari 2.316 · 284 induk (210 kelompok playbook, 74 induk sungguhan) |
| Konsep induk lintas playbook | 31 |
| Status: Unik / Identik | 1.272 / 143 |
| Status: Saling melengkapi | 112 |
| Status perlu dicek: Kode sama, isi beda | 74 |
| Status perlu dicek: Maksud sama, kode/struktur beda | 43 |
| Elemen dengan nilai berbeda antar use case | 145 |
| Elemen yang hanya dipakai sebagian use case | 991 |
| Daftar pilihan jawaban & lampiran | 759 (513 daftar P-xxx dari pilihan jawaban) |
| Resource FHIR yang dirangkum | 40 |
| Variabel tanpa elemen inti resource-nya | 291 |
| Elemen di luar daftar elemen baku FHIR | 33 |
| Path lampiran terminologi yang belum dipakai playbook | 106 |
| Deskripsi variabel dari playbook / dibuat Claude | 550 / 1.976 |

## Yang sudah dikerjakan
1. **Kurasi manual ANC, Rawat Jalan, HIV.** Elemen wajib per resource dilengkapi. Tahap yang di playbook hanya merujuk ke modul lain tidak disalin, melainkan ditampilkan sebagai judul tahap + kutipan + tautan ("Mengikuti modul lain").
2. **Crawl 33 modul + 22 lampiran + 6 PDF**, dengan pengunduh sendiri (`src/crawl/fetch_pages.py`) yang menghasilkan blok identik dengan crawl lama — diuji pada semua halaman yang tidak berubah.
3. **Crosscheck konsep** memakai kode utama, nama variabel, dan pasangan manual.
4. **Penjelasan status per elemen**, lintas semua anggota konsep.
5. **Konsolidasi tanpa pengulangan elemen**; tampilan pertama yang terbuka.
6. **Ringkasan Resource**: tingkat pemakaian elemen, elemen `[x]` dihitung sekali, matriks kelengkapan per use case, nilai per path, elemen baku yang belum dipakai, elemen di luar standar, dan kode tambahan dari Lampiran Standar Terminologi.
7. **Deskripsi variabel (popover ⓘ)** dari kalimat playbook, atau susunan Claude yang diberi label "belum diverifikasi".
8. **Pencarian** mencakup daftar pilihan, deskripsi, dan tanda versi; kata yang cocok di-highlight.
9. **Hierarki induk–anak**: item kuesioner dari awalan `linkId`, komponen pengukuran, bagian dokumen `Composition.section`, dan kelompok bawaan playbook.
10. **Elemen pelengkap** dari playbook lain ikut ditampilkan pada konsep "Saling melengkapi".
11. **Revisi kontributor** lewat CSV, terpisah dari data dasar.
12. **Penanganan pemotongan halaman PDF** untuk modul MCU.
13. **Pantauan pembaruan + penandaan versi** (baru pada rilis ini): `cek_update.py`, menu Status pantauan, dan arsip variabel yang hilang.

## Yang masih perlu dikerjakan
| Prioritas | Pekerjaan | Skala |
|---|---|---|
| Tinggi | **Kurasi ulang Rawat Jalan ke v7.0** (Alkes, Laporan Tindakan, Status Pengunjung, dll.) dan ANC ke v2.6 | 2 modul |
| Tinggi | Review manual 30 modul hasil ekstraksi otomatis | 2.118 variabel |
| Tinggi | Tinjau konsep berstatus konflik | 74 "Kode sama, isi beda" + 43 "Maksud sama, kode/struktur beda" |
| Sedang | Periksa 54 variabel arsip: betul-betul dihapus SATUSEHAT, atau hanya berganti nama | 54 variabel |
| Sedang | Lengkapi daftar elemen wajib untuk modul yang daftar wajibnya berupa gambar | 13 modul |
| Sedang | Cari lampiran untuk modul tanpa halaman lampiran terpisah | 8 modul: IGD, FARMASI, JANTUNG, MATA, URONEFRO, SHK, TUMBANG, TTE |
| Sedang | Cek variabel tanpa elemen inti dan elemen di luar standar | 291 variabel · 33 elemen |
| Sedang | Periksa hierarki hasil tebakan otomatis | 284 induk |
| Sedang | Validasi penggabungan nama generik dan tambahkan pasangan manual SAME/RELATED | 361 konsep lintas use case |
| Sedang | Verifikasi deskripsi yang dibuat Claude | 1.976 variabel |
| Sedang | Pantau TTE dan UPD: keduanya modul muda dan masih sering berubah | 67 variabel |
| Rendah | Rapikan ekstraksi Lampiran Standar Terminologi untuk resource keuangan | ±40 path |
| Rendah | Jadwalkan `cek_update.py` otomatis (sekarang masih dijalankan manual) | — |

## Alur revisi kontributor

Usulan dikirim sebagai CSV (tombol **Unduh usulan (.csv)**), lalu diunggah pengelola ke `docs/revisi/`. Halaman membaca semua CSV di folder itu saat dibuka. Baris yang mengisi kolom `aksi` (`ganti-nilai`, `pindah-konsep`, `tandai-status`, `tambah-pilihan`, `tambah-elemen`, `jadikan-anak`, `lepas-anak`) diterapkan begitu kolom `status` berisi `diterima`. Ringkasan Resource, Excel, dan JSON tetap versi bangunan terakhir.

## Catatan metode
- Elemen generik (subject, encounter, performer, author, source, effectiveDateTime) ditampilkan tetapi tidak dipakai untuk pencocokan.
- Coding tambahan anc-custom-codes tidak dihitung sebagai konflik.
- Baris "(wajib — nilai tidak dirinci)" berarti elemen ada di daftar wajib, tetapi nilainya tidak dirinci di tabel variabel.
- Variabel arsip memakai id berakhiran `-A` supaya tidak bentrok dengan variabel baru di use case yang sama.
- Perubahan di Excel tidak tersinkron otomatis.
