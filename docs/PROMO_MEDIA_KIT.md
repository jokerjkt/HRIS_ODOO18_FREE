# NusaHR — Full Media Promo & Campaign Kit (Odoo 18, 19 & 20 CE)

Panduan resmi aset visual, inventaris fitur lengkap (Free & PRO), penyesuaian biaya lintas versi, dan copywriting pemasaran untuk **NusaHR Free (`hr_payroll_indonesia`)** & **NusaHR PRO (`hr_payroll_indonesia_pro`)** di **Odoo 18.0**, **Odoo 19.0**, dan **Odoo 20.0 Community Edition**.

---

## 1. Inventaris Lengkap Fitur NusaHR (40+ Fitur Terintegrasi)

### A. Perpajakan & Kepatuhan Regulasi Indonesia
1. **PPh 21 TER (`PP 58/2023` & `PMK 168/2023`)** — Tarif Efektif Rata-Rata bulanan Kategori A, B, dan C untuk masa Januari–November.
2. **Rekonsiliasi Pasal 17 (Desember)** — Perhitungan akumulatif tahunan tarif progresif UU HPP No. 7/2021 (5%, 15%, 25%, 30%, 35%).
3. **Inklusi Premi BPJS ke Bruto Pajak** — Otomatis menambahkan premi JKK, JKM, dan BPJS Kesehatan perusahaan ke penghasilan bruto pajak.
4. **12 Status PTKP Lengkap (`PMK 101/2016`)** — `TK/0`–`TK/3`, `K/0`–`K/3`, `K/I/0`–`K/I/3` + Biaya Jabatan 5% (maks Rp 500 rb/bln atau Rp 6 jt/thn).
5. **Dukungan NIK 16-Digit & Penalti Non-NPWP** — Validasi NIK/NPWP sesuai PMK 112/2022 & Coretax, termasuk penalti +20% bila tanpa NPWP.
6. **e-Bupot 21 Coretax DJP XML (`PRO`)** — Formulir 1721-A1 (tetap) & 1721-A2 (tidak tetap), NITKU Pemotong/Penerima, Normal/Pembetulan/Pembatalan, & Batch XML Export.
7. **SPT Tahunan 1721 XML & Wizard e-Filing DJP (`PRO`)** — Generasi XML unifikasi tahunan & pelacakan referensi pelaporan DJP.
8. **Bukti Potong 1721-A1 / A2 QWeb PDF** — Siap cetak langsung dari slip gaji atau menu e-Bupot.

### B. BPJS Ketenagakerjaan & Kesehatan (Update 2026)
9. **BPJS TK 4 Program** — JKK (Kelas Risiko I–V dinamis), JKM (0,3%), JHT (2% karyawan + 3,7% perusahaan), JP (1% + 2%).
10. **Batas Upah BPJS 2026** — Cap Upah JP **Rp 11.086.300/bln** (SE BPJS TK 2026, bisa dioverride via `ir.config_parameter`) & Cap BPJS Kesehatan **Rp 12.000.000/bln** (1% + 4%).
11. **Konfigurasi Tarif Risiko JKK (`hr.bpjs.rate`)** — Penyesuaian tarif per kelas risiko perusahaan.
12. **Rekap Iuran & Submission CSV Portal BPJS (`PRO`)** — Generate file CSV siap unggah ke SIPP Online / Edabu + konfigurasi API BPJS (`hr.bpjs.api.config`).

### C. Penggajian (Payroll), Pinjaman, Lembur, THR & Akuntansi
13. **Slip Gaji Indonesia (`GJ.MM.YYYY/DDD/NNN`)** — Workflow `Draft → Dihitung → Selesai → Dibatalkan` + Batch Generation Wizard per departemen/periode.
14. **Auto-Jurnal GL Odoo Accounting (`account.move`)** — Otomatis mem-posting jurnal akuntansi gaji, PPh 21, dan BPJS saat konfirmasi slip gaji + terhubung ke tab **Akuntansi (NusaAccounting)** & lookup dinamis SPT Badan 2121.
15. **Daftar Pembayaran Gaji / Bank Transfer** — Rekap transfer bank per karyawan lengkap dengan cetak PDF.
16. **Lembur Workflow (`Permenaker 5/2023`) (`PRO`)** — Pengajuan karyawan, deskripsi aktivitas HTML, faktor pengali hari kerja/akhir pekan/libur nasional, approval atasan, auto-tarik ke slip gaji.
17. **THR Massal (`PP 36/2021`) (`PRO`)** — Perhitungan proporsional masa kerja (`>= 1 bulan` s.d. `>= 12 bulan`), override manual, & generate massal.
18. **Pinjaman Karyawan (`hr.loan`) (`PRO`)** — Approval pinjaman, jadwal cicilan bulanan (`hr.loan.line`), dan pemotongan cicilan otomatis di slip gaji.

### D. Shift Scheduling, Mesin Absensi, Mobile PWA & Kiosk
19. **Shift Scheduling & Rotasi (`PRO`)** — Tipe shift (Pagi/Siang/Malam/Libur), pola rotasi 3-shift/4-shift, assign massal wizard, jadwal harian Gantt/Calendar/List, & sinkronisasi hari libur.
20. **Integrasi Mesin Absensi Multi-Brand (`PRO`)** — ZKTeco TCP/UDP langsung (`PyZK`), Flask ADMS Cloud Push (port 8068 + API Key auth), serta import CSV/Excel untuk ZKTeco, Solution, Fingerspot, & ATT2000.
21. **Device Registry & Log Matcher** — Manajemen banyak mesin & pencocokan otomatis PIN karyawan dari raw log absensi.
22. **Absensi Mobile PWA (Selfie + GPS)** — Antarmuka check-in/out mobile dengan kamera selfie + koordinat GPS real-time (`selfie_checkin.js`).
23. **Geofence Multi-Lokasi (`PRO`)** — Pembatasan radius GPS lokasi kantor/proyek untuk validasi absensi mobile.
24. **NusaHR Attendance Kiosk** — Tampilan kiosk modern (Badge/Barcode, PIN, & Identifikasi Manual).

### E. Dashboard, Keamanan, & Ekosistem Nusa Suite
25. **3 Dashboard Terintegrasi** — *NusaHR Control Center* (Admin), *Dashboard HR User*, dan *NusaHR Saya* (Employee Self-Service).
26. **Panduan Interaktif 15 Topik (`help_guide.js`)** — Dokumentasi SOP operasional langsung di dalam menu Odoo (termasuk PHK, Pensiun & PKWT).
27. **4-Level Security Role & Data Isolation** — Pegawai/User → Admin HR → Supervisor → Full Administrator + Record Rules isolasi data pribadi.
28. **Edisi Free (Trial 5 Hari 3-Layer + Override Manual) vs PRO (Unlimited)** — `TrialMixin` bypass-proof di edisi Free; install `hr_payroll_indonesia_pro` langsung membuka seluruh fitur tanpa batas waktu.
29. **Sinergi Ekosistem Nusa Suite** — Siap sinkronisasi opsional ke **NusaBoard Executive Dashboard** (tab *NusaHR & Payroll*) & **NusaAccounting Complete Suite** + selaras tema **NusaGlass**.

### F. PHK, Pensiun & Kompensasi PKWT (Swasta Kecil, Menengah & Besar)
30. **PHK PKWTT & Pensiun (`PP 35/2021` & `Putusan MK 168/2023`)** — Tabel UP (`Pasal 40 ayat 2`), UPMK (`Pasal 40 ayat 3`), UPH sisa cuti & ongkos pulang (`Pasal 40 ayat 4`), matriks alasan **Pasal 41–57** (termasuk **Pensiun Pasal 56 = `1,75×` UP + `1×` UPMK + UPH**, meninggal dunia `2×` UP, sakit berkepanjangan `2×` UP, efisiensi, pailit, *resign* + uang pisah).
31. **Pengaturan Skala Usaha (`PP 7/2021`, `Perpres 109/2013`, & `Pasal 59`)** — Usaha Mikro & Kecil mendukung mode kesepakatan manual & BPJS JP opsional; Usaha Menengah & Besar menegakkan formula minimum (`Putusan MK 168/2023` "paling sedikit") + kewajiban 5 program BPJS + lantai UMP/UMK (`Pasal 157 UU Cipta Kerja`).
32. **Offset Program Pensiun / DPLK (`Pasal 58 PP 35/2021`)** — Otomatis memperhitungkan saldo DPLK porsi pemberi kerja untuk mengurangi UP + UPMK + Uang Pisah dan menghitung selisih kurang bayar.
33. **Kompensasi Berakhirnya PKWT (`Pasal 15–16 PP 35/2021`)** — Proporsional `masa kerja (bulan) / 12 × upah acuan` (`>= 1 bulan`), otomatis mengecualikan TKA (`is_wni = False`), & memakai pajak tidak final `TER PMK 168/2023`.
34. **PPh 21 Final Sekaligus (`PP 68/2009` jo. `PMK 168/2023`)** — Lapisan final Pesangon (`0% / 5% / 15% / 25%`) & Pensiun/THT (`0% / 5%`) dengan akumulasi 2 tahun kalender, pelunasan otomatis sisa pinjaman (`hr.loan`), Auto-Jurnal GL (`account.move`), cetak PDF Rincian, dan penutupan kontrak/`hr.version` otomatis.
35. **Checklist Offboarding BPJS Lengkap** — Cek otomatis usia pensiun BPJS JP **59 tahun** (2025–2027, `PP 45/2015`), kelayakan **JKP 60% × cap Rp 5 jt maks 6 bln (`PP 6/2025`)**, pencairan JHT 1 bulan (`PP 60/2015`), & jaminan BPJS Kesehatan **6 bulan bebas iuran (`Perpres 59/2024`)**.

---

## 2. Inventaris Aset Visual Promo (`docs/promo/`)

| File | Dimensi | Kegunaan |
|---|---|---|
| `banner_18.png`, `banner_19.png`, `banner_20.png` | `1280×640` | Hero banner promosi spesifik versi Odoo 18 ($100), Odoo 19 ($110), & Odoo 20 ($115). |
| `promo_01_features_overview.png` | `1280×720` | Infografis 40+ fitur lengkap NusaHR Free vs PRO & paket harga 18/19/20. |
| `promo_02_pph21_bpjs.png` | `1280×720` | Deep-dive PPh 21 TER `PP 58/2023`, Rekonsiliasi Des, BPJS 2026, & Auto-Jurnal GL. |
| `promo_03_hr_ops_loan_shift.png` | `1280×720` | Workflow Lembur, THR Massal, Pinjaman Cicilan Otomatis, Shift 4-Pola, & e-Bupot Coretax XML. |
| `promo_04_attendance_mobile_kiosk.png` | `1280×720` | Ekosistem Absensi: ZKTeco/ADMS Cloud Push, CSV Import, Mobile PWA Selfie+GPS Geofence, & Kiosk. |
| `promo_05_multiversion_18_19_20.png` | `1280×720` | Perbandingan teknis arsitektur Odoo 18, 19 (`hr.version`), & 20 (`ir.access.csv`, `hr.work.entry.type`). |
| `promo_06_ecosystem_nusasuite.png` | `1280×720` | Power Trio Ekosistem Nusa Suite (`NusaHR` + `NusaAccounting` + `NusaBoard`) & Matriks Harga. |
| `social_linkedin_18_19_20.png` | `1200×628` | Banner peluncuran lintas versi untuk LinkedIn, X/Twitter, & artikel. |
| `social_carousel_1_cover.png` | `1080×1080` | Slide 1/4 Carousel — Cover HRIS & Payroll Indonesia Odoo 18/19/20 CE. |
| `social_carousel_2_payroll_tax.png` | `1080×1080` | Slide 2/4 Carousel — PPh 21 TER, e-Bupot Coretax XML, BPJS 2026, & Auto-Jurnal GL. |
| `social_carousel_3_attendance_ops.png` | `1080×1080` | Slide 3/4 Carousel — ZKTeco/ADMS, Mobile PWA Geofence, Kiosk, Lembur, THR, Loan, & Shift. |
| `social_carousel_4_pricing_roi.png` | `1080×1080` | Slide 4/4 Carousel — ROI Hemat 80–95% vs SaaS HRIS & Biaya Odoo 18 ($100) / 19 ($110) / 20 ($115). |
| `promo_showcase.html` | Interaktif | Galeri promo interaktif + Kalkulator Penghematan HRIS per jumlah karyawan. |

> **Regenerasi Cepat:** Jalankan `python3 scripts/generate_promo_media.py` dan `python3 scripts/generate_promo_pdf.py` kapan saja untuk memperbarui gambar dan brosur PDF `docs/NUSAHR_PROMO_BROCHURE_18_19_20.pdf`.

---

## 3. Copywriting Siap Pakai (Multi-Kanal)

### A. LinkedIn Launch Post (Bahasa Indonesia — Odoo 18, 19 & 20)

> **Judul:** Payroll PPh 21 TER, BPJS 2026, e-Bupot Coretax & Absensi Selfie/ZKTeco di Odoo 18, 19 & 20 CE — Unlimited Karyawan!
>
> Masih bayar SaaS HRIS per karyawan setiap bulan — padahal perusahaan sudah memakai **Odoo Community Edition**?
>
> Kenalkan **NusaHR Free & PRO**, modul HRIS & Penggajian Indonesia paling lengkap untuk **Odoo 18.0, 19.0, dan 20.0 CE** tanpa biaya per karyawan maupun per user:
>
> ✅ **PPh 21 TER (`PP 58/2023` & `PMK 168/2023`)** — Kategori A/B/C Jan–Nov + Rekonsiliasi Pasal 17 Desember + inklusi premi BPJS perusahaan.
> ✅ **BPJS 2026 Ready** — JP Cap Rp 11.086.300 & Kes Cap Rp 12.000.000 + ekspor CSV Portal SIPP/Edabu.
> ✅ **Auto-Jurnal GL Odoo Accounting** — Slip gaji terkonfirmasi langsung mem-posting `account.move` + tersambung dinamis ke **NusaAccounting** & **NusaBoard**.
> ✅ **Operasional HR & Offboarding Lengkap** — Lembur Permenaker 5/2023, THR Massal PP 36/2021, **PHK, Pensiun & Kompensasi PKWT (`PP 35/2021`, `MK 168/2023`, `PP 68/2009`, BPJS JP 59 th / JKP 60% / JKN 6 bln)**, Pinjaman Karyawan cicilan potong gaji, Shift Rotasi 3/4 pola, serta **e-Bupot Coretax XML & SPT Tahunan XML**.
> ✅ **Absensi Omnichannel** — ZKTeco TCP/UDP & Flask ADMS Push, Import CSV/Excel multi-brand, Mobile PWA Selfie + GPS Geofence, hingga **NusaHR Attendance Kiosk**.
> ✅ **Multi-Versi Modern** — Odoo 18 (`hr.contract`), Odoo 19 (`hr.version` & `res.groups.privilege`), hingga Odoo 20 (`ir.access.csv`, `hr.work.entry.type`, & `t-out`) dengan **56 Automated Unit Tests (76 sub-tests) PASS**.
>
> 💡 Mulai dari **NusaHR Free ($0 / Uji Coba 5 Hari)** atau upgrade ke **NusaHR PRO Unlimited**: **$100 (Odoo 18)** | **$110 (Odoo 19)** | **$115 (Odoo 20)** — atau paket Direct B2B Indonesia mulai **Rp 1,6 jt/tahun (Unlimited Karyawan)**!
>
> Hubungi **susilojkt@gmail.com** atau kunjungi **https://demo.nusahr.id** untuk Live Demo!
>
> `#Odoo18 #Odoo19 #Odoo20 #OdooIndonesia #HRISIndonesia #PayrollOdoo #PPh21TER #BPJS2026 #Coretax #NusaHR #NusaSuite`

---

### B. Odoo Apps Store Pitch (English — Global & Indonesia Buyers)

- **Headline:** Complete Indonesian HRIS & Payroll (PPh 21 TER PP 58/2023, BPJS 2026, e-Bupot Coretax XML, ZKTeco/ADMS & Mobile PWA Selfie) for Odoo 18 / 19 / 20 CE
- **Pricing Tiers on Odoo Apps Store:**
  - **NusaHR Free (`hr_payroll_indonesia`):** `$0 USD` (`LGPL-3`, 5-day full evaluation trial)
  - **NusaHR PRO (`hr_payroll_indonesia_pro`):** `$100 USD` (Odoo 18.0) | `$110 USD` (Odoo 19.0) | `$115 USD` (Odoo 20.0) — **Unlimited Employees & Unlimited Users**
- **Version Architecture Highlights:**
  - **Odoo 18.0 (`18.0.7.1.0` / `18.0.1.1.0`):** Flagship production release with PHK/Pensiun/PKWT, UAT proof & Odoo Apps Store ecosystem integration.
  - **Odoo 19.0 (`19.0.2.0.0` / `19.0.1.1.0`):** Ported cleanly to `hr.version`, `res.groups.privilege`, `models.Constraint`, and `jsonrpc`.
  - **Odoo 20.0 (`20.0.2.0.0` / `20.0.1.1.0`):** Built for next-gen Odoo 20 using unified `ir.access.csv`, `hr.work.entry.type`, `hr.time.rule`, `get_str/set_str`, and QWeb `t-out`.

---

### C. Template Balasan Komentar LinkedIn (Masukan Fitur PHK & Pensiun)

> Terima kasih banyak atas masukannya! 🙌 Sangat relevan sekali dengan kebutuhan HR & Finance di Indonesia.
>
> Fitur **PHK, Pensiun & Kompensasi PKWT** kini sudah resmi hadir di **NusaHR (`v18.0.7.1.0`, `v19.0.2.0.0`, & `v20.0.2.0.0`)** dengan mengacu langsung pada regulasi terbaru:
> 1. **PP No. 35 Tahun 2021 & UU No. 6/2023 (Cipta Kerja):** Tabel UP (`Pasal 40 ayat 2`), UPMK (`Pasal 40 ayat 3`), UPH sisa cuti & ongkos pulang (`Pasal 40 ayat 4`), matriks alasan **Pasal 41–57** (termasuk **Pensiun Pasal 56 = `1,75×` UP + `1×` UPMK + UPH**), kompensasi berakhirnya **PKWT (`Pasal 15–16`)**, serta offset iuran DPLK/program pensiun pemberi kerja (`Pasal 58`).
> 2. **Putusan MK No. 168/PUU-XXI/2023 & Skala Usaha `PP 7/2021`:** Menegakkan rumus sebagai batas **"paling sedikit"** untuk Usaha Menengah/Besar, sekaligus mendukung mode **kesepakatan / input manual (`Pasal 59` & `16 ayat 6`)** bagi Usaha Mikro & Kecil.
> 3. **Sinkronisasi BPJS Lintas Skala (`Perpres 109/2013`):** Toggle opsional `JP` bagi Usaha Kecil, cek otomatis usia pensiun **BPJS JP 59 tahun (`PP 45/2015`)**, kalkulasi **JKP 60% (`PP 6/2025`)**, pencairan JHT 1 bln (`PP 60/2015`), dan hak **BPJS Kesehatan 6 bulan tanpa iuran (`Perpres 59/2024`)**.
> 4. **PPh 21 Final (`PP 68/2009` jo. `PMK 168/2023`), Pinjaman & Auto-Jurnal GL:** Lapisan final Pesangon (`0%/5%/15%/25%`) & Pensiun/THT (`0%/5%`) + akumulasi 2 tahun kalender, TER tidak final untuk PKWT, pelunasan otomatis sisa pinjaman karyawan, penutupan kontrak/`hr.version`, cetak rincian PDF, & auto-jurnal `account.move`.
>
> Silakan dicoba gratis di **NusaHR Free** (tersedia mode evaluasi & input manual) atau live demo di **https://demo.nusahr.id**! 🚀

---

### D. WhatsApp / Direct B2B Outreach Template

> Halo Bapak/Ibu [Nama],
>
> Perkenalkan saya Susilo, pengembang **NusaHR** (bagian dari ekosistem **Nusa Suite: NusaAccounting, NusaHR, & NusaBoard** di Odoo Apps Store).
>
> Jika tim HR/Finance sedang mencari modul Payroll & Absensi Indonesia di **Odoo 18, 19, atau 20 Community Edition** tanpa biaya bulanan per karyawan, **NusaHR PRO** sudah siap pakai dengan fitur:
> - **PPh 21 TER (PP 58/2023)** Jan–Nov + Rekonsiliasi Desember + **e-Bupot Coretax XML** & 1721-A1/A2 PDF
> - **BPJS TK & Kesehatan (Cap 2026)** + ekspor CSV Portal BPJS
> - **Auto-Jurnal GL** langsung ke Odoo Accounting + **Lembur, THR Massal, Pinjaman Cicilan Otomatis, & Shift Scheduling**
> - **Absensi Mesin (ZKTeco/ADMS/CSV), Mobile PWA Selfie + GPS Geofence, & Mode Kiosk**
>
> Untuk biaya investasi **Unlimited Karyawan**:
> - **Odoo 18:** Rp 1,6 jt/thn (B2B) atau $100 sekali beli di Odoo Apps Store
> - **Odoo 19:** Rp 1,8 jt/thn (B2B) atau $110 sekali beli di Odoo Apps Store
> - **Odoo 20:** Rp 1,95 jt/thn (B2B) atau $115 sekali beli di Odoo Apps Store
> *(Tersedia juga NusaHR Free 5-hari trial & Live Demo di https://demo.nusahr.id)*
>
> Apakah berkenan saya kirimkan brosur PDF 10 halaman atau jadwalkan demo singkat 15 menit minggu ini?

---

### E. Storyboard Video Promo 60 Detik (Reels / YouTube Shorts / LinkedIn)

| Detik | Visual di Layar | Narasi / Voiceover |
|---|---|---|
| `00–08` | `social_carousel_1_cover.png` & split Odoo 18/19/20 | *"Bayar HRIS per karyawan tiap bulan padahal sudah pakai Odoo? Saatnya pindah ke NusaHR!"* |
| `08–18` | `01_control_center.png` + `02_payslip_ter.png` | *"Hitung otomatis PPh 21 TER PP 58/2023, rekonsiliasi Desember, dan BPJS 2026 hanya dalam satu klik."* |
| `18–30` | `03_payslip_accounting.png` + `04_ebupot_coretax.png` | *"Auto-posting jurnal GL ke Odoo Accounting, ekspor XML e-Bupot Coretax, SPT Tahunan, hingga CSV Portal BPJS."* |
| `30–44` | `08_absensi_mobile.png` + `09_kiosk_mode.png` + `07_bpjs_rekap.png` | *"Lengkap dengan Lembur, THR Massal, Pinjaman potong gaji, Shift 4-pola, ZKTeco ADMS, Mobile Selfie GPS, & Kiosk Mode."* |
| `44–52` | `promo_05_multiversion_18_19_20.png` + `06_nusaboard_hr.png` | *"Tersedia untuk Odoo 18, 19, dan 20 CE — siap terhubung ke NusaAccounting dan NusaBoard."* |
| `52–60` | `social_carousel_4_pricing_roi.png` + `susilojkt@gmail.com` | *"Unlimited karyawan! Coba gratis 5 hari atau upgrade PRO mulai $100 hari ini."* |
