# HELP — NusaHR (Odoo 18 Indonesian HR & Payroll)

**Panduan Operasional Lengkap, Kepatuhan PPh 21 TER (`PP 58/2023`), BPJS 2026, e-Bupot Coretax, & Integrasi Nusa Suite**  
**Modul:** `hr_payroll_indonesia` (Free/Trial) & `hr_payroll_indonesia_pro` (Full) | **Versi:** `18.0.7.1.0` | **Diperbarui:** 25 Desember 2026

---

## 1. Akses Menu & Panduan In-App

Setelah login ke Odoo 18:
- **NusaHR Control Center (Admin):** App **NusaHR** → *NusaHR Control Center*
- **Dashboard HR:** **Dashboards** → *NusaHR Dashboard*
- **Dashboard Karyawan:** **Employees** → *NusaHR Saya*
- **Panduan In-App:** **Employees** → *Panduan NusaHR* (`hr_payroll_indonesia.help_guide`)

---

## 2. Setup Awal Wajib Sebelum Hitung Gaji

1. **Data Perusahaan (`Settings → Companies`):** Isi Nama Perusahaan, Alamat, Kota, dan **NPWP/VAT 16-digit** (dipakai pada Bukti Potong PDF & XML e-Bupot/SPT Coretax).
2. **Kode Departemen (`Employees → Departments`):** Isi `code` (mis. `ADM`, `SALES`, `OPS`) untuk format penomoran slip gaji otomatis `GJ.MM.YYYY/DDD/NNN`.
3. **Tarif BPJS (`Employees → Configuration → Tarif BPJS`):** Tinjau Kelompok Risiko JKK (`I` 0,24% s.d. `V` 1,74%) serta tarif JKM, JHT, dan JP (disimpan dalam skala desimal, ditampilkan dalam `%`).
4. **Batas Upah BPJS (Opsional via `Settings → Technical → System Parameters`):**
   - `hr_payroll_indonesia.bpjs_jp_max_wage` → default **`11086300`** (Rp 11.086.300/bulan efektif Maret 2026).
   - `hr_payroll_indonesia.bpjs_kes_max_wage` → default **`12000000`** (Rp 12.000.000/bulan).

---

## 3. Setup Karyawan & Kontrak

1. Buka **Employees → pilih karyawan → tab `NusaHR (Indonesia)`**:
   - **NIK (16 digit):** Sesuai KTP; otomatis diakui sebagai identitas perpajakan (TIN) apabila NPWP kosong (`PMK 112/PMK.03/2022`).
   - **NPWP:** 15 atau 16 digit (opsional jika NIK 16-digit sudah diisi).
   - **Status PTKP:** `TK/0`–`TK/3`, `K/0`–`K/3`, atau `K/I/0`–`K/I/3`.
   - **BPJS TK & Kesehatan:** Nomor kepesertaan, Kelompok Risiko JKK (`I`–`V`), dan Kelas BPJS Kesehatan.
   - **Tanggal Bergabung (`join_date`):** Dasar perhitungan masa kerja THR proporsional.
   - **Data Bank:** Nama bank, cabang, nomor rekening, dan atas nama.
2. Buka **Contracts** dan buat kontrak aktif (`Running`):
   - `Gaji Pokok` (`wage`)
   - `Tunjangan Tetap` (`x_tunjangan_tetap` — masuk upah dasar BPJS)
   - `Tunjangan Tidak Tetap` (`x_tunjangan_tidak_tetap`)

---

## 4. Perhitungan Pajak PPh 21 (`PP 58/2023` & `PMK 168/2023`)

1. **Pemetaan Kategori TER:**
   - **Kategori A:** `TK/0`, `TK/1`, `K/0`
   - **Kategori B:** `TK/2`, `TK/3`, `K/1`, `K/2`, `K/I/0`, `K/I/1`
   - **Kategori C:** `K/3`, `K/I/2`, `K/I/3`
2. **Masa Pajak Januari–November (`TER Bulanan`):**
   - `Bruto Pajak Bulanan = Gaji Pokok + Tunjangan Tetap + Tunjangan Tidak Tetap + Lembur + THR/Bonus + Premi JKK + Premi JKM + Premi BPJS Kesehatan Perusahaan`.
   - `PPh 21 = Bruto Pajak Bulanan × Tarif TER (A/B/C)`.
3. **Masa Pajak Desember (`Rekonsiliasi Pasal 17 UU HPP`):**
   - Menjumlahkan seluruh bruto & potongan JHT/JP karyawan Jan–Des.
   - Mengurangi Biaya Jabatan (`5%`, maksimal `Rp 500.000 × jumlah bulan kerja`, maks `Rp 6.000.000/tahun`) dan PTKP tahunan.
   - Menghitung pajak setahun dengan tarif progresif `5% / 15% / 25% / 30% / 35%`, lalu mengurangi total PPh 21 yang telah dipotong pada masa Jan–Nov.

---

## 5. Alur Operasional Payroll Bulanan & Tahunan

1. **Lembur:** `Employees → Lembur → Pengajuan Lembur Saya` → Submit → Atasan Approve di `Perlu Persetujuan`.
2. **THR (jika ada):** `Employees → THR → Generate THR Massal` → Konfirmasi → centang `Termasuk THR` pada slip gaji.
3. **Pinjaman Karyawan (jika ada):** `Employees → Pinjaman → Daftar Pinjaman` → Approve → Mulai Cicilan (`Running`); cicilan otomatis memotong `Gaji Bersih` pada slip gaji.
4. **Slip Gaji:** `Employees → Payroll → Daftar Slip Gaji` (atau `Buat Slip Gaji Massal`) → klik **Hitung Gaji** → tinjau tab *Penghasilan, PPh 21, BPJS, Lembur, THR, Akuntansi & Jurnal GL* → klik **Konfirmasi**.
5. **PHK, Pensiun & Kompensasi PKWT:** `Settings → Companies` (tab *NusaHR Skala & BPJS*) untuk atur Skala Usaha (`Mikro/Kecil` mode kesepakatan Pasal 59 vs `Menengah/Besar` wajib PP 35/2021 + MK 168/2023) & lantai UMK → buka `Employees → PHK & Pensiun` → pilih kategori & alasan → cek offset DPLK (`Pasal 58`), PPh 21 Final (`PP 68/2009`), checklist BPJS (`JP 59 th`, `JKP 60%`, `JKN 6 bln`), lalu **Konfirmasi & Posting GL** → **Tandai Dibayar & Tutup Kontrak**.
6. **BPJS Submission:** `Employees → Reporting → Rekap Iuran BPJS` → pilih TK/Kesehatan, Bulan, Tahun → **Generate Data Iuran** → **Generate CSV** untuk upload ke portal SIPP/Edabu.
7. **e-Bupot 21 & SPT Tahunan Coretax:** `Employees → Reporting → e-Bupot` / `SPT Tahunan` → **Ambil Data PPh 21 / Hitung SPT** → **Generate XML** (`KAP 411121-100`) → **Download XML** untuk upload ke Coretax DJP.

---

## 6. Auto-Jurnal Odoo Accounting & Add-on Ekosistem

- **Jurnal Akuntansi Otomatis (`account.move`):**
  Saat slip gaji dikonfirmasi (`Done`), NusaHR otomatis membuat & mem-posting `account.move` seimbang ke **Odoo Accounting** (menggunakan pemetaan kode COA standar PSAK maupun fallback aman ke akun beban & liabilitas Odoo):
  - **Debit (Beban):** `610001` Beban Gaji Pokok, `610002` Beban Tunjangan, `610003` Beban Lembur, `610005` Beban THR, `610007` Beban BPJS Kesehatan, `610008` Beban BPJS Ketenagakerjaan.
  - **Kredit (Liabilitas/Piutang):** `211007` PPh 21 Terutang, `211011` Hutang Gaji, `211023` Hutang BPJS Kesehatan, `211024` Hutang BPJS Ketenagakerjaan, `113002` Piutang Karyawan (cicilan pinjaman).
- **NusaBoard Executive Dashboard (`nusaboard_executive_dashboard` — Add-on Berbayar Terpisah):**
  Apabila add-on terpisah **NusaBoard** dibeli & diinstall, tab **NusaHR & Payroll** otomatis muncul di NusaBoard menampilkan KPI Total Biaya Payroll, Gaji Bersih, PPh 21, Iuran BPJS, Karyawan Aktif, Kehadiran Hari Ini, Rekap Departemen, dan daftar slip gaji interaktif.

---

## 7. FAQ & Troubleshooting

- **Mengapa tombol/fitur terkunci setelah 5 hari?**  
  Modul free (`hr_payroll_indonesia`) memiliki masa uji coba 5 hari. Install modul berbayar `hr_payroll_indonesia_pro` atau hubungi tim NusaHR untuk lisensi penuh.
- **Mengapa jurnal akuntansi tidak terbuat saat Konfirmasi slip gaji?**  
  Pastikan terdapat minimal satu jurnal bertipe *Miscellaneous (`general`)* pada perusahaan terkait, atau pilih manual pada tab *Akuntansi & Jurnal GL* sebelum Konfirmasi.
- **Bagaimana jika batas upah JP BPJS TK berubah di tahun berikutnya?**  
  Ubah nilai System Parameter `hr_payroll_indonesia.bpjs_jp_max_wage` tanpa perlu mengubah kode Python.

---

## 8. Dukungan

- **Tim NusaHR:** `susilojkt@gmail.com`
