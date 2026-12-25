/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, useState } from "@odoo/owl";

class HelpGuide extends Component {
    setup() {
        this.state = useState({
            activeSection: "setup",
        });

        this.sections = [
            { id: "setup", title: "Setup Awal & COA", icon: "fa-cog" },
            { id: "karyawan", title: "Setup Karyawan & Kontrak", icon: "fa-users" },
            { id: "payroll", title: "Payroll & PPh 21 TER", icon: "fa-money" },
            { id: "lembur", title: "Lembur (Overtime)", icon: "fa-clock-o" },
            { id: "thr", title: "THR", icon: "fa-gift" },
            { id: "phk", title: "PHK, Pensiun & PKWT", icon: "fa-balance-scale" },
            { id: "pinjaman", title: "Pinjaman Karyawan", icon: "fa-credit-card" },
            { id: "shift", title: "Shift Scheduling", icon: "fa-calendar" },
            { id: "absensi", title: "Absensi Device", icon: "fa-qrcode" },
            { id: "mobile", title: "Absensi Mobile (PWA)", icon: "fa-mobile" },
            { id: "ebupot", title: "e-Bupot & SPT PPh 21", icon: "fa-file-text" },
            { id: "bpjs", title: "BPJS TK & Kesehatan", icon: "fa-hospital-o" },
            { id: "integrasi", title: "Akuntansi GL & Add-on NusaBoard", icon: "fa-plug" },
            { id: "laporan", title: "Cetak Laporan", icon: "fa-print" },
            { id: "role", title: "Role & Hak Akses", icon: "fa-shield" },
        ];

        this.guides = {
            setup: {
                title: "Setup Awal Sistem NusaHR",
                regulasi: "Odoo 18 CE • Nusa Suite",
                note: "Pastikan data NPWP/VAT perusahaan, kode departemen, dan tarif BPJS sudah terisi sebelum menghitung slip gaji pertama.",
                steps: [
                    "Login sebagai Administrator atau HR Full Admin.",
                    "Lengkapi data Perusahaan di Settings → Companies (Nama, Alamat, dan NPWP/VAT 16-digit).",
                    "Buka Employees → Departments dan pastikan setiap departemen punya Kode Departemen (mis. SALES, ADM, OPS) untuk penomoran slip gaji GJ.MM.YYYY/DDD/NNN.",
                    "Cek Configuration → Tarif BPJS untuk memastikan kelompok risiko JKK (I–V) serta tarif JHT/JP/JKM sesuai bidang usaha.",
                    "Opsional (jika ada penyesuaian tahunan batas upah BPJS): atur System Parameters hr_payroll_indonesia.bpjs_jp_max_wage (default 2026: 11086300) dan hr_payroll_indonesia.bpjs_kes_max_wage (default: 12000000).",
                    "Pastikan minimal satu Jurnal Umum (Miscellaneous) serta akun beban & liabilitas gaji pada Odoo Accounting sudah aktif.",
                ],
            },
            karyawan: {
                title: "Setup Karyawan & Kontrak",
                regulasi: "PMK 101/2016 • PMK 112/2022",
                note: "NIK 16-digit yang valid diakui sebagai identitas pajak (TIN/NPWP) sesuai Coretax DJP.",
                steps: [
                    "Buka Employees → pilih karyawan → klik tab \"NusaHR (Indonesia)\".",
                    "Isi NIK (16 digit angka sesuai KTP) dan NPWP (15/16 digit jika tersedia).",
                    "Pilih Status PTKP yang benar (TK/0–TK/3, K/0–K/3, atau K/I/0–K/I/3) — status ini menentukan Kategori TER (A/B/C).",
                    "Isi No. Peserta BPJS TK, Kelompok Risiko JKK (I–V), No. Peserta BPJS Kesehatan, dan Kelas BPJS.",
                    "Isi Tanggal Bergabung (acuan masa kerja THR) serta data Bank (Nama Bank, No. Rekening, Atas Nama).",
                    "Buka Contracts → buat kontrak aktif (status Running/Open) dan isi Gaji Pokok, Tunjangan Tetap (dasar BPJS), serta Tunjangan Tidak Tetap.",
                ],
            },
            payroll: {
                title: "Proses Payroll & PPh 21 TER",
                regulasi: "PP 58/2023 • PMK 168/2023 • UU HPP",
                note: "Masa Jan–Nov memakai Tarif Efektif Rata-Rata (TER A/B/C) × Bruto Bulanan (termasuk premi JKK, JKM, & BPJS Kesehatan perusahaan). Masa Desember otomatis melakukan rekonsiliasi tahunan Pasal 17.",
                steps: [
                    "Buka Employees → Payroll → Daftar Slip Gaji → klik \"New\" (atau gunakan Payroll → Buat Slip Gaji Massal).",
                    "Pilih Karyawan dan Periode Gaji (date_from s.d. date_to), centang \"Termasuk THR\" bila slip menyertakan THR.",
                    "Klik \"Hitung Gaji\": sistem menghitung lembur approved, BPJS TK & Kesehatan, cicilan pinjaman aktif, serta PPh 21 (TER untuk Jan–Nov atau Rekonsiliasi Pasal 17 untuk Desember).",
                    "Periksa rincian pada tab Penghasilan, PPh 21 (Kategori & Tarif TER), BPJS, Lembur, THR, serta tab Akuntansi & Jurnal GL.",
                    "Klik \"Konfirmasi\" untuk memfinalisasi slip gaji dan mem-posting jurnal akuntansi otomatis ke General Ledger.",
                ],
            },
            lembur: {
                title: "Pengajuan & Persetujuan Lembur",
                regulasi: "Permenaker No. 5/2023",
                note: "Hanya lembur berstatus Approved pada rentang tanggal slip gaji yang otomatis ditarik saat klik Hitung Gaji.",
                steps: [
                    "Buka Employees → Lembur → Pengajuan Lembur Saya → klik \"New\".",
                    "Isi tanggal lembur, jam mulai/selesai, jenis hari (Hari Kerja / Libur / Hari Besar), alasan, dan uraian kegiatan.",
                    "Klik \"Submit ke Atasan\" agar pengajuan masuk ke antrean atasan.",
                    "Atasan membuka Lembur → Perlu Persetujuan untuk melakukan Approve atau Reject.",
                    "Saat HR memproses slip gaji periode tersebut, lembur yang sudah Approved otomatis terhubung dan masuk ke upah lembur.",
                ],
            },
            thr: {
                title: "THR (Tunjangan Hari Raya)",
                regulasi: "PP No. 36/2021",
                note: "Karyawan dengan masa kerja >= 12 bulan mendapat 1x gaji sebulan (Pokok + Tunjangan Tetap); 1–11 bulan dihitung proporsional (masa kerja / 12).",
                steps: [
                    "Pastikan Tanggal Bergabung (join_date) karyawan sudah terisi pada tab NusaHR (Indonesia).",
                    "Buka Employees → THR → Generate THR Massal untuk menghitung THR seluruh karyawan yang memenuhi syarat.",
                    "Isi Tahun Pajak, Jenis Hari Raya, dan Tanggal Pembayaran THR (minimal H-7 hari raya).",
                    "Klik \"Generate THR\" → tinjau daftar THR di THR → Daftar THR → Konfirmasi.",
                    "Sertakan nilai THR pada slip gaji (atau generate slip THR) agar pemotongan PPh 21 TER bulan tersebut terhitung otomatis.",
                ],
            },
            phk: {
                title: "PHK, Pensiun & Kompensasi PKWT",
                regulasi: "PP 35/2021 • Putusan MK 168/2023 • PP 68/2009 • PP 45/2015 • PP 6/2025",
                note: "Mendukung skala Usaha Mikro/Kecil (mode kesepakatan Pasal 59 & 16(6)) serta Usaha Menengah/Besar (batas minimum PP 35/2021 jo. Putusan MK 168/2023), offset DPLK Pasal 58, checklist BPJS JP (59 th) / JKP (60% upah) / JKN 6 bln, dan PPh 21 Final Sekaligus.",
                steps: [
                    "Atur Skala Usaha (Mikro/Kecil/Menengah/Besar), UMK minimum, dan usia pensiun perusahaan di Settings → Companies → tab NusaHR (Skala & BPJS).",
                    "Buka Employees → PHK & Pensiun → Semua PHK, Pensiun & PKWT → klik \"New\".",
                    "Pilih Karyawan dan Kategori Penyelesaian (PHK PKWTT / Pensiun Pasal 56 / Kompensasi PKWT Pasal 15-16) serta Alasan PHK.",
                    "Periksa masa kerja, upah acuan (Pokok + Tunjangan Tetap / lantai UMK), sisa cuti & biaya pulang (UPH), serta offset DPLK pemberi kerja (Pasal 58) — atau isi Override Manual untuk kesepakatan.",
                    "Cek tab Pajak PPh 21 Final & Pinjaman serta tab Sinkronisasi BPJS (JP 59 th, JKP 60%, JHT 1 bln, BPJS Kes 6 bln).",
                    "Klik \"Konfirmasi & Posting GL\" untuk membentuk jurnal akuntansi otomatis, lalu \"Tandai Dibayar & Tutup Kontrak\" saat transfer dilakukan.",
                ],
            },
            pinjaman: {
                title: "Pinjaman Karyawan & Cicilan Otomatis",
                regulasi: "Potongan Gaji & Piutang 113002",
                note: "Cicilan pinjaman berstatus Berjalan (Running) otomatis dipotong dari Gaji Bersih saat Hitung Gaji dan dikreditkan ke Piutang Karyawan (113002).",
                steps: [
                    "Buka Employees → Pinjaman → Daftar Pinjaman → klik \"New\".",
                    "Pilih Karyawan, Tipe Pinjaman (Cicilan Potong Gaji / Bayar Langsung), Jumlah Pinjaman, Cicilan/Bulan, dan Jumlah Bulan.",
                    "Klik \"Approve\" untuk menyetujui pengajuan pinjaman.",
                    "Klik \"Start / Mulai Cicilan\" agar jadwal cicilan (loan_line_ids) terbentuk dan status menjadi Berjalan.",
                    "Saat slip gaji periode cicilan dihitung, nilai cicilan otomatis terisi di field Cicilan Pinjaman dan mengurangi Gaji Bersih.",
                ],
            },
            shift: {
                title: "Shift Scheduling & Rotasi",
                regulasi: "3-Shift / 4-Shift Operasional",
                steps: [
                    "Atur master di Employees → Configuration → Tipe Shift (Pagi, Siang, Malam, Libur) beserta jam masuk/pulang.",
                    "Buat pola mingguan/harian di Configuration → Pola Rotasi Shift.",
                    "Tetapkan jadwal ke individu lewat Shift Scheduling → Assign Shift, atau massal lewat Generate Bulk Assign.",
                    "Pantau jadwal harian seluruh tim di Shift Scheduling → Jadwal Harian (tampilan List / Calendar).",
                ],
            },
            absensi: {
                title: "Integrasi Mesin Absensi (Finger / Face)",
                regulasi: "ZKTeco • Solution • Fingerspot • ATT2000",
                steps: [
                    "Buka Attendances → Mesin Absensi → Daftar Mesin → daftarkan perangkat (TCP/UDP PyZK, ADMS Cloud Push, atau File Import Only).",
                    "Untuk import manual: buka Attendances → Mesin Absensi → Import Absensi → unggah file CSV/Excel dari mesin.",
                    "Klik Preview → Import untuk mencocokkan ID mesin dengan data karyawan dan membuat record hr.attendance.",
                    "Audit log mentah dari perangkat dapat dilihat kapan saja di Mesin Absensi → Log dari Mesin.",
                ],
            },
            mobile: {
                title: "Absensi Mobile (PWA + GPS + Selfie)",
                regulasi: "Geofence Radius Verification",
                steps: [
                    "Admin mengatur titik koordinat kantor & radius (meter) di Attendances → Mesin Absensi → Zona Geofence.",
                    "Karyawan membuka Odoo lewat browser mobile (Chrome/Safari) lalu pilih Attendances → Absensi Mobile.",
                    "Izinkan akses Kamera dan Lokasi GPS pada browser.",
                    "Ambil foto selfie lalu klik Submit — sistem memvalidasi koordinat terhadap Zona Geofence dan mendeteksi Check-in / Check-out otomatis.",
                ],
            },
            ebupot: {
                title: "e-Bupot 21 & SPT Tahunan Coretax",
                regulasi: "Coretax DJP • KAP 411121-100",
                note: "XML e-Bupot dan SPT memakai identitas NPWP/NIK 16-digit perusahaan (dari company_id.vat) dan karyawan, dengan kode pajak PPh 21 (411121-100).",
                steps: [
                    "Pastikan slip gaji seluruh masa pajak tahun berjalan sudah dihitung (dan direkonsiliasi di bulan Desember).",
                    "Buka Employees → Reporting → e-Bupot → klik \"New\" (atau gunakan Wizard E-Filing).",
                    "Pilih Karyawan, Jenis Formulir (1721-A1 Tetap / 1721-A2 Tidak Tetap), dan Tahun Pajak.",
                    "Klik \"Ambil Data PPh 21\" → lengkapi Tanggal Pemotongan & Nama Penandatangan → klik \"Generate XML\".",
                    "Klik \"Download XML\" (atau \"Batch Export\") untuk diunggah ke portal Coretax DJP.",
                    "Untuk rekap SPT Tahunan: buka Employees → Reporting → SPT Tahunan → Hitung SPT → Konfirmasi → Generate XML SPT.",
                ],
            },
            bpjs: {
                title: "BPJS Ketenagakerjaan & Kesehatan",
                regulasi: "PP 44-46/2015 • Perpres 75/2019 • Cap JP 2026",
                note: "Batas upah default: BPJS Kesehatan Rp 12.000.000/bln (1% Karyawan, 4% Perusahaan) & JP BPJS TK Rp 11.086.300/bln (1% Karyawan, 2% Perusahaan). Dapat diubah via System Parameters.",
                steps: [
                    "Pastikan tarif JKK (Kelompok I–V), JKM, JHT, dan JP sesuai di Configuration → Tarif BPJS.",
                    "Hitung dan konfirmasi slip gaji bulan berjalan terlebih dahulu.",
                    "Buka Employees → Reporting → Rekap Iuran BPJS → klik \"New\".",
                    "Pilih Jenis Layanan (BPJS Ketenagakerjaan / BPJS Kesehatan), Bulan, dan Tahun → klik \"Generate Data Iuran\".",
                    "Klik \"Generate CSV\" untuk mengunduh file upload portal BPJS (SIPP / Edabu), atau \"Cetak Rekap\" untuk arsip PDF.",
                ],
            },
            integrasi: {
                title: "Integrasi Odoo Accounting GL & NusaBoard",
                regulasi: "Odoo Accounting GL • Add-on NusaBoard (Terpisah)",
                note: "Saat slip gaji dikonfirmasi (Done), NusaHR mem-posting jurnal akuntansi seimbang otomatis ke Odoo Accounting. Add-on berbayar terpisah NusaBoard otomatis menampilkan tab NusaHR & Payroll bila terpasang.",
                items: [
                    { role: "Jurnal Beban (Debit)", akses: "610001–610008 (atau fallback otomatis ke akun beban Odoo Accounting)" },
                    { role: "Jurnal Liabilitas (Kredit)", akses: "211007 PPh 21, 211011 Hutang Gaji, 211023/211024 BPJS, 113002 Pinjaman (atau fallback akun liabilitas Odoo)" },
                    { role: "Batasan Free vs PRO", akses: "Free: Trial 5 hari untuk payroll & dashboard; PRO (hr_payroll_indonesia_pro): Unlimited + Lembur, THR, Pinjaman, Shift, e-Bupot, SPT, BPJS CSV, ZKTeco/Geofence" },
                    { role: "NusaBoard Executive (Berbayar)", akses: "Add-on berbayar terpisah — tab 'NusaHR & Payroll' otomatis aktif jika NusaBoard terinstall" },
                ],
            },
            laporan: {
                title: "Cetak Laporan & Pembayaran Bank",
                regulasi: "QWeb PDF & CSV/Excel Export",
                steps: [
                    "Slip Gaji PDF: buka Daftar Slip Gaji → pilih slip → Print → Slip Gaji Indonesia.",
                    "Bukti Potong 1721-A1/A2: buka Slip Gaji → klik tombol \"Cetak Bukti Potong\" atau Print → Bukti Potong PPh 21.",
                    "Daftar Transfer Bank: buka Payroll → Daftar Pembayaran Gaji → Export Excel/CSV atau Print → Daftar Pembayaran Gaji via Bank.",
                    "Rekap Iuran BPJS: buka Reporting → Rekap Iuran BPJS → pilih batch → Print → Rekap Iuran BPJS.",
                ],
            },
            role: {
                title: "Role & Hak Akses (4 Tingkat)",
                regulasi: "Record Rules & Access Control",
                items: [
                    { role: "Pegawai (group_hr_user)", akses: "Akses NusaHR Saya, slip gaji & THR pribadi, absensi mobile, pengajuan lembur sendiri" },
                    { role: "Admin HR (group_hr_admin)", akses: "Kelola slip gaji, THR, pinjaman, shift, absensi mesin, e-Bupot, SPT, & submission BPJS" },
                    { role: "Supervisor (group_hr_supervisor)", akses: "Persetujuan lembur tim, review rekap iuran BPJS, dan laporan departemen" },
                    { role: "Full Admin (group_hr_full_admin)", akses: "Akses penuh termasuk NusaHR Control Center & konfigurasi Tarif BPJS" },
                ],
            },
        };
    }

    selectSection(sectionId) {
        this.state.activeSection = sectionId;
    }

    get currentGuide() {
        return this.guides[this.state.activeSection];
    }
}

HelpGuide.template = "hr_payroll_indonesia.HelpGuide";

registry.category("actions").add("hr_payroll_indonesia.help_guide", HelpGuide);
