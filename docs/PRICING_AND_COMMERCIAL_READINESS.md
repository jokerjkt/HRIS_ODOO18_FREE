# Persiapan Komersialisasi & Penyesuaian Harga NusaHR (Odoo 18 / 19 / 20)

Dokumen ini berisi **benchmark harga pasar HRD/HRIS Indonesia & Odoo Apps Store**, **struktur harga resmi NusaHR PRO untuk Odoo 18.0 ($100), 19.0 ($110), dan 20.0 ($115)**, **simulasi ROI 25–250 karyawan**, serta **checklist kesiapan komersial**.

---

## 1. Benchmark Pasar HRD/HRIS Indonesia & Odoo Apps Store (2025–2026)

Perbandingan apple-to-apple terhadap produk HRD/HRIS yang memiliki kemampuan setara dengan **NusaHR PRO** (*PPh 21 TER PP 58/2023 + Rekonsiliasi Des, BPJS 2026 + JKP/JP/JKN, PHK/Pensiun/PKWT PP 35/2021 & MK 168/2023, PPh 21 Final PP 68/2009, e-Bupot Coretax XML, Auto-Jurnal GL, Lembur, THR, Pinjaman, Shift, Mesin ZKTeco/ADMS, Mobile Selfie + GPS Geofence, & Kiosk*):

| Produk / Kategori | Model & Tarif Pasar | Kemampuan & Perbandingan dengan NusaHR (Odoo 18/19/20 CE) |
|---|---|---|
| **Mekari Talenta / GreatDay HR** *(HRIS Enterprise Lokal)* | Custom quote PEPM; estimasi pasar **Rp 20.000 – Rp 40.000+ / karyawan / bln** (+ *implementation fee*) | Fitur HRIS luas, namun **berbayar per kepala tiap bulan** dan memerlukan integrasi terpisah/add-on untuk masuk ke ERP & General Ledger Odoo. |
| **Gadjian + Hadirr** *(Kombinasi Payroll + Absensi GPS/Shift)* | **Gadjian Sukses:** ±**Rp 20.000**/krywn/bln (PPh 21 & BPJS)<br>**Hadirr:** mulai **Rp 12.500**/krywn/bln (*liveness* add-on)<br>*Gabungan setara:* **±Rp 32.500 / karyawan / bln** | Untuk menyamai fitur absensi selfie GPS + shift + payroll PPh 21 & BPJS milik NusaHR, harus berlangganan 2 produk terpisah dan belum menyatu native dengan `account.move` Odoo. |
| **KaryaOne** | ±**Rp 15.000 / karyawan / bln** | HRIS & payroll lokal, namun terpisah dari ERP Odoo (Accounting, Inventory, Sales, MRP). |
| **CATAPA** *(Payroll + Time Mgmt)* | **Rp 9.900** (Payroll) s.d. **Rp 12.800 / karyawan / bln** (Payroll + Time Mgmt) | Ditagih berdasar puncak karyawan aktif bulanan; tidak menyertakan Kiosk Odoo / konektor ZKTeco ADMS native ke ERP Odoo. |
| **Nusawork** *(Paket Advanced)* | **Rp 8.000 – Rp 15.000 / karyawan / bln** *(tagihan tahunan, belum PPN)* | Sudah mendukung PPh 21 TER, BPJS, & absensi face/GPS, tetapi **tidak memiliki Auto-Jurnal GL native Odoo** maupun e-Bupot Coretax XML di dalam ERP. |
| **Odoo Enterprise Resmi** *(Paket Custom + Light User)* | **Full User:** **Rp 203.000 – Rp 255.000** / user / bln<br>**Light User (Employees Managed):** **±Rp 45.000 – Rp 55.000** / krywn / bln<br>+ Jasa implementasi lokal **Rp 15 jt – Rp 50 jt+** | Paket standar Odoo Enterprise **belum memiliki** PPh 21 TER PP 58/2023, BPJS 2026, e-Bupot Coretax XML, maupun integrasi ZKTeco/ADMS tanpa modul lokal tambahan. |
| **Add-on Payroll Indonesia di Odoo Apps Store** *(Pihak Ketiga)* | Sekali beli mulai **$149+ USD** (~Rp 2,38 jt+ per versi) | Umumnya fokus payroll/PPh 21 dasar; jarang menyatukan Pinjaman + Shift 4-pola + ZKTeco/ADMS + Mobile PWA Selfie Geofence + Kiosk + e-Bupot XML. |
| **NusaHR Free (`hr_payroll_indonesia`)** | Freemium (`LGPL-3`) — **$0 USD** *(Trial 5 Hari)* | PPh 21 TER `PP 58/2023` + Rekonsiliasi Des Ps. 17, BPJS 2026, PHK/Pensiun/PKWT (+ Input Manual), Slip Gaji + Auto-Jurnal GL, 3 Dashboard, Mobile PWA & Kiosk untuk evaluasi cepat. |
| **NusaHR PRO (`hr_payroll_indonesia_pro`)** | **$100** (v18) / **$110** (v19) / **$115 USD** (v20) sekali beli Apps Store; atau Direct B2B **Rp 1,6–1,95 jt/thn** | **Unlimited Karyawan & Unlimited Users** di Odoo CE dengan 40+ fitur HRIS, Payroll, Pajak Coretax, Absensi Omnichannel, & Auto-Jurnal GL native. |

---

## 2. Struktur Harga Resmi Lintas Versi: Odoo 18.0 vs 19.0 vs 20.0 CE

### A. Jalur 1 — Odoo Apps Store (`apps.odoo.com` Global USD — Sekali Beli per Versi)

| Versi Odoo | Status Rilis & Arsitektur | Harga NusaHR Free | Harga NusaHR PRO | Alasan Penyesuaian Biaya |
|---|---|---|---|---|
| **Odoo 18.0 CE** | `18.0.7.1.0` (Free) / `18.0.1.1.0` (PRO) — *Flagship Production* | **$0 USD** (`LGPL-3`, Trial 5 Hari) | **$100 USD** (~Rp 1,60 jt) | Masih **33% lebih hemat** dibanding add-on HR lokal pihak ketiga ($149+) dengan fitur 2× lebih lengkap (kini termasuk PHK, Pensiun & Kompensasi PKWT). |
| **Odoo 19.0 CE** | `19.0.2.0.0` (Free) / `19.0.1.1.0` (PRO) — *Modernized ORM (`hr.version`, `res.groups.privilege`, `models.Constraint`, `jsonrpc`)* | **$0 USD** (`LGPL-3`, Trial 5 Hari) | **$110 USD** *(+$10 USD / ~Rp 1,76 jt)* | Mencakup refactoring besar dari `hr.contract` ke `hr.version` + delegasi field di `hr.employee`, PHK/Pensiun/PKWT & grup privilege Odoo 19. |
| **Odoo 20.0 CE** | `20.0.2.0.0` (Free) / `20.0.1.1.0` (PRO) — *Next-Gen (`ir.access.csv`, `hr.work.entry.type`, `hr.time.rule`, `t-out`, `get_str/set_str`)* | **$0 USD** (`LGPL-3`, Trial 5 Hari) | **$115 USD** *(+$15 USD / ~Rp 1,84 jt)* | Mencakup migrasi mendalam ke security terpadu `ir.access.csv`, struktur work entry/time rule, PHK/Pensiun/PKWT, QWeb `t-out`, & dukungan umur versi terpanjang. |

---

### B. Jalur 2 — Direct B2B On-Premise Indonesia *(Unlimited Karyawan & Unlimited Users per PT/DB)*

Cocok untuk perusahaan Indonesia yang ingin **invoice lokal (IDR)**, update tarif PPh/BPJS/Coretax tahunan, dan dukungan implementasi langsung:

| Paket B2B Direct | Odoo 18.0 CE | Odoo 19.0 CE | Odoo 20.0 CE | Cakupan & Keunggulan |
|---|---|---|---|---|
| **NusaHR PRO Annual (Per PT/DB)** | **Rp 1.600.000 / thn** | **Rp 1.800.000 / thn** | **Rp 1.950.000 / thn** | **Unlimited Karyawan & Users**, semua 40+ fitur PRO terbuka, update tarif BPJS/PTKP/Coretax tahunan, & support email/WA. |
| **NusaHR PRO Perpetual (Sekali Beli On-Prem)** | **Rp 3.500.000** | **Rp 3.900.000** | **Rp 4.500.000** | Lisensi permanen untuk 1 perusahaan/DB di versi Odoo terkait + gratis update bugfix & patch regulasi 12 bulan pertama. |
| **Cross-Version Upgrade Pass (18→19 / 19→20)** | — | **Diskon 40%** dari selisih | **Diskon 40%** dari harga versi baru | Memudahkan klien Odoo 18/19 yang bermigrasi ke versi Odoo lebih baru tanpa membayar penuh dari awal. |
| **Bundle Power Trio Ekosistem Nusa Suite** | **Rp 8.500.000 / thn** | **Rp 9.500.000 / thn** | **Rp 10.500.000 / thn** | **NusaHR PRO + NusaAccounting Complete Suite (15 Modul) + NusaBoard Executive Dashboard** + Multi-Company + SLA Prioritas. |

---

### C. Jalur 3 — Cloud SaaS Managed Hosting *(VPS Terkelola — Anti-Pembajakan Source)*

Harga sudah termasuk server VPS terisolasi, SSL, backup harian otomatis, maintenance server ADMS Flask (port 8068), dan seluruh fitur **NusaHR PRO**:

| Tier Karyawan | Odoo 18.0 | Odoo 19.0 / 20.0 | Sudah Termasuk |
|---|---|---|---|
| **Starter (s/d 25 Karyawan)** | **Rp 350.000 / bln** *(Rp 3,8 jt/thn)* | **Rp 399.000 / bln** *(Rp 4,3 jt/thn)* | Payroll PPh 21 TER, BPJS 2026, Slip PDF, Auto-Jurnal GL, Mobile PWA + Kiosk. |
| **Business (s/d 100 Karyawan)** | **Rp 650.000 / bln** *(Rp 7,0 jt/thn)* | **Rp 750.000 / bln** *(Rp 8,1 jt/thn)* | Semua fitur Starter + Server ADMS ZKTeco Push, Shift 4-Pola, Pinjaman, e-Bupot & SPT XML. |
| **Corporate (Unlimited Karyawan + Power Trio)** | **Rp 1.500.000 / bln** | **Rp 1.750.000 / bln** | Dedicated VPS + **NusaHR PRO + NusaAccounting + NusaBoard Executive Dashboard**. |

---

### D. Jalur 4 — Jasa Implementasi, Setup Mesin & Customisasi *(One-Time Fee)*

| Layanan | Estimasi Biaya | Cakupan Pekerjaan |
|---|---|---|
| **Setup & Onboarding Standar** | **Rp 2.500.000 – Rp 5.000.000** | Setup data karyawan, PTKP, komponen tunjangan kontrak/version, mapping akun GL Payroll, & training tim HR (2 sesi). |
| **Integrasi Mesin Absensi & ADMS Cloud** | **Rp 1.500.000 – Rp 3.500.000** | Konfigurasi ZKTeco TCP/UDP atau Flask ADMS Cloud Push (`run_adms.py`), mapping PIN karyawan, & zona Geofence GPS. |
| **Migrasi Data & Custom Slip/Aturan Khusus** | **Mulai Rp 3.500.000** | Import histori gaji/saldo pinjaman, custom QWeb slip/laporan, atau integrasi API bank/ERP eksternal. |

---

## 3. Simulasi Total Biaya Tahunan Lintas Skala Karyawan

| Skala Perusahaan | SaaS Ekonomis *(CATAPA / Nusawork: Rp 12,8–15 rb/krywn/bln)* | SaaS Lengkap *(Gadjian+Hadirr / Talenta: Rp 25–32,5 rb/krywn/bln)* | Odoo Enterprise *(5 Full User Rp 203–255 rb + Light User Rp 45–55 rb/krywn/bln)* | **NusaHR PRO *(Odoo 18/19/20 CE — Unlimited Karyawan)*** |
|---|---|---|---|---|
| **25 Karyawan** | Rp 3,84 jt – Rp 4,5 jt / thn | Rp 7,5 jt – Rp 9,75 jt / thn | ~Rp 25,7 jt – Rp 31,8 jt / thn | **Rp 1,6 jt – Rp 1,95 jt / thn** *(atau $100–$115 sekali beli)* |
| **50 Karyawan** | Rp 7,68 jt – Rp 9,0 jt / thn | Rp 15,0 jt – Rp 19,5 jt / thn | ~Rp 39,2 jt – Rp 48,3 jt / thn | **Rp 1,6 jt – Rp 1,95 jt / thn** *(Hemat 80–95%)* |
| **100 Karyawan** | Rp 15,36 jt – Rp 18,0 jt / thn | Rp 30,0 jt – Rp 39,0 jt / thn | ~Rp 66,2 jt – Rp 81,3 jt / thn | **Rp 1,6 jt – Rp 1,95 jt / thn** *(Hemat 90–97%)* |
| **250 Karyawan** | Rp 38,4 jt – Rp 45,0 jt / thn | Rp 75,0 jt – Rp 97,5 jt / thn | ~Rp 147,2 jt – Rp 180,3 jt / thn | **Rp 1,6 jt – Rp 1,95 jt / thn** *(Hemat >95%)* |

---

## 4. Checklist Kesiapan Komersial (Pre-Launch Checklist)

| # | Item Kesiapan | Status | Tindakan Lanjutan |
|---|---|---|---|
| 1 | **Pemisahan Free (`LGPL-3`) vs PRO (`hr_payroll_indonesia_pro`)** | ✅ Siap | `hr_payroll_indonesia` memiliki `TrialMixin` 5 hari 3-layer bypass-proof; `hr_payroll_indonesia_pro` menonaktifkan batas trial secara permanen. |
| 2 | **Kesiapan Multi-Versi Odoo 18, 19, & 20 CE** | ✅ Siap | Branch terpisah untuk `18.0`, `19.0`, dan `20.0` dengan **56 Automated Unit Tests (76 sub-tests)** (`test_pph21`, `test_bpjs`, `test_payslip`, `test_thr`, `test_termination`, `test_attendance`, `test_csv_parser`, `test_employee`). |
| 3 | **Sinkronisasi Harga Odoo 18 ($100), 19 ($110) & 20 ($115) di Manifest PRO** | ✅ Selesai | `hr_payroll_indonesia_pro/__manifest__.py` dan `static/description/index.html` di ketiga versi sudah diperbarui ke `100.0`, `110.0`, dan `115.0` USD. |
| 4 | **Keamanan Secret & Repo Komersial** | ⚠️ Wajib Cek | Pastikan repo `hr_payroll_indonesia_pro` (`HRIS_ODOO18`) berstatus **Private** di GitHub dan gunakan secret produksi unik untuk `hr_payroll_indonesia.trial_secret` pada deployment SaaS. |
| 5 | **Materi Penjualan & Bukti Uji** | ✅ Siap | Gunakan [NUSAHR_PROMO_BROCHURE_18_19_20.pdf](NUSAHR_PROMO_BROCHURE_18_19_20.pdf), [PROMO_MEDIA_KIT.md](PROMO_MEDIA_KIT.md), [promo_showcase.html](promo/promo_showcase.html), dan `hr_payroll_indonesia/docs/UAT_PROOF_NUSAHR.pdf`. |
