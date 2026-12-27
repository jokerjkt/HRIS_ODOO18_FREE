# -*- coding: utf-8 -*-
{
    'name': 'NusaHR Free — Indonesian HR & Payroll (PPh 21 & BPJS)',
    'version': '18.0.7.1.0',
    'category': 'Human Resources/Payroll',
    'summary': 'NusaHR Free (Evaluasi 5 Hari): PPh 21 TER PP 58/2023, BPJS 2026, PHK/Pensiun/PKWT (PP 35/2021 & MK 168/2023), Auto-Jurnal GL, Dashboard & Absensi Mobile/Kiosk',
    'description': """
NusaHR Free — Modul HR & Payroll Indonesia untuk Odoo 18 (Edisi Gratis / Evaluasi 5 Hari)
=========================================================================================

Fitur yang tersedia di NusaHR Free (evaluasi 5 hari):
- PPh 21 TER PP 58/2023 & PMK 168/2023 (Kategori A/B/C Jan-Nov) + Rekonsiliasi Pasal 17 Desember
- Inklusi premi JKK, JKM, dan BPJS Kesehatan perusahaan ke bruto pajak sesuai regulasi terbaru
- BPJS Ketenagakerjaan (JKK, JKM, JHT, JP batas upah 2026 Rp 11.086.300) & BPJS Kesehatan (cap Rp 12.000.000)
- Slip Gaji Indonesia, Daftar Pembayaran Gaji, & Bukti Potong 1721-A1/A2 PDF
- PHK, Pensiun & Kompensasi PKWT (PP 35/2021, Putusan MK 168/2023, PPh 21 Final PP 68/2009, BPJS JP/JKP/JKN, Skala Mikro–Besar + Override Manual)
- Auto-Jurnal Akuntansi GL langsung ke Odoo Accounting / Invoicing (account.move) saat konfirmasi slip gaji & pesangon
- Dashboard Internal NusaHR (Control Center, Dashboard HR, Dashboard Personal) & Panduan 15 Bagian
- Tampilan modern Absensi Mobile (PWA Selfie + GPS) & NusaHR Attendance Kiosk (during trial / PRO)

Membutuhkan NusaHR PRO (modul berbayar terpisah: hr_payroll_indonesia_pro):
- Menghapus batas trial 5 hari menjadi penggunaan produksi Unlimited
- Membuka permanen Lembur Workflow, THR Massal, Pinjaman Karyawan, Shift Scheduling, e-Bupot Coretax XML, SPT Tahunan XML, BPJS Submission CSV, serta konektor ZKTeco/CSV & Geofencing

Add-on Terpisah Berbayar Lainnya (tidak dibundel di modul Free):
- NusaBoard Executive Dashboard (nusaboard_executive_dashboard): dashboard analitik bisnis eksekutif lintas channel; memiliki tab opsional NusaHR & Payroll jika NusaBoard dibeli & diinstall terpisah.
    """,
    'author': 'Susilo Raden',
    'maintainer': 'Susilo Raden',
    'support': 'susilojkt@gmail.com',
    'website': 'https://nusasolutionsdigital.com',
    'live_test_url': 'https://demo.nusahr.id',
    'price': 0.0,
    'currency': 'USD',
    'license': 'LGPL-3',
    'depends': [
        'account',
        'hr',
        'hr_contract',
        'hr_work_entry',
        'hr_attendance',
        'hr_holidays',
        'hr_expense',
        'mail',
        'spreadsheet_dashboard',
    ],
    'external_dependencies': {
        'python': ['openpyxl', 'requests'],
    },
    'data': [
        # Security (groups first, then ACLs)
        'security/hr_role_security.xml',
        'security/hr_overtime_security.xml',
        'security/ir.model.access.csv',
        # Record Rules for data isolation
        'security/hr_attendance_security.xml',
        # Data
        'data/hr_bpjs_rate_data.xml',
        'data/hr_leave_type_data.xml',
        'data/hr_sequence_data.xml',
        'data/hr_shift_type_data.xml',
        # Views (order matters: define actions before they are referenced)
        'views/res_company_views.xml',
        'views/hr_employee_views.xml',
        'views/hr_department_views.xml',
        'views/hr_contract_views.xml',
        'views/hr_payslip_views.xml',
        'views/hr_payslip_payment_views.xml',
        'views/hr_overtime_views.xml',
        'views/hr_thr_views.xml',
        'views/hr_bpjs_rate_views.xml',
        'views/hr_termination_views.xml',
        # Shift Scheduling views
        'views/hr_shift_type_views.xml',
        'views/hr_shift_rotation_views.xml',
        'views/hr_shift_daily_views.xml',
        'views/hr_shift_assign_views.xml',
        # Attendance Device Integration
        'views/hr_attendance_device_views.xml',
        'views/hr_attendance_device_log_views.xml',
        'views/hr_attendance_views.xml',
        # Geo-fence
        'views/hr_attendance_geo_fence_views.xml',
        # Reports
        'report/hr_payslip_report.xml',
        'report/hr_bukti_potong_report.xml',
        'report/hr_bpjs_report.xml',
        'report/hr_bank_payment_report.xml',
        'report/hr_termination_report.xml',
        # Wizards
        'wizard/hr_thr_wizard_views.xml',
        'wizard/hr_payslip_generate_views.xml',
        'wizard/hr_shift_bulk_assign_views.xml',
        'wizard/hr_attendance_import_views.xml',
        # Personal Dashboard
        'views/hr_my_dashboard_views.xml',
        # HR User Dashboard
        'views/hr_user_dashboard_views.xml',
        # BPJS Submission actions (must be before dashboard which references them)
        'views/hr_bpjs_submission_actions.xml',
        # Dashboard Admin
        'views/dashboard_views.xml',
        'views/hr_loan_views.xml',
        # Phase 6: E-Filing DJP (must be before menu which references them)
        'views/hr_ebupot_views.xml',
        'views/hr_spt_tahunan_views.xml',
        # Phase 7: API BPJS
        'views/hr_bpjs_api_views.xml',
        # Wizards (Phase 6-7) — loaded before bpjs_submission which references download_csv
        'wizard/hr_efiling_wizard_views.xml',
        'views/hr_bpjs_submission_views.xml',
        # Menu (references all actions above)
        'views/menu_views.xml',
        # Security (ACL for TransientModel — loaded after Python models)
        'security/hr_payroll_security.xml',
        # PWA
        'views/pwa_views.xml',
    ],
    'demo': [
        'data/hr_demo_data.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'hr_payroll_indonesia/static/src/scss/hr_payroll_indonesia.scss',
            'hr_payroll_indonesia/static/src/scss/nusahr_attendance_kiosk.scss',
            'hr_payroll_indonesia/static/src/js/selfie_checkin.js',
            'hr_payroll_indonesia/static/src/xml/selfie_checkin.xml',
            'hr_payroll_indonesia/static/src/xml/kiosk_branding.xml',
            'hr_payroll_indonesia/static/src/js/help_guide.js',
            'hr_payroll_indonesia/static/src/xml/help_guide.xml',
        ],
        'hr_attendance.assets_public_attendance': [
            'hr_payroll_indonesia/static/src/scss/nusahr_attendance_kiosk.scss',
            'hr_payroll_indonesia/static/src/xml/kiosk_branding.xml',
        ],
    },
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'application': True,
    'auto_install': False,
    'images': [
        'static/description/banner.png',
        'static/description/main_screenshot.png',
        'static/description/img/01_control_center.png',
        'static/description/img/02_payslip_ter.png',
        'static/description/img/03_payslip_accounting.png',
        'static/description/img/04_ebupot_coretax.png',
        'static/description/img/05_panduan_nusahr.png',
        'static/description/img/06_nusaboard_hr.png',
        'static/description/img/07_bpjs_rekap.png',
        'static/description/img/08_absensi_mobile.png',
        'static/description/img/09_kiosk_mode.png',
    ],
}
