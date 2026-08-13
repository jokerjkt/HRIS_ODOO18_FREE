# -*- coding: utf-8 -*-
{
    'name': 'Indonesian HR Payroll (PPh 21 & BPJS)',
    'version': '18.0.7.0.0',
    'category': 'Human Resources/Payroll',
    'summary': 'Payroll Indonesia: PPh 21, BPJS, Lembur, THR, Pinjaman, e-Bupot, SPT Tahunan, API BPJS & DJP, Shift Scheduling, Dashboard, Attendance Device Integration, Geofence, Mobile PWA',
    'description': """
Modul HR Payroll Indonesia untuk Odoo 18
=========================================
Fitur utama:
- PPh 21 otomatis (tarif progresif 5%-35%)
- THR & Bonus dihitung PPh 21 terpisah
- Rekonsiliasi Desember (akumulasi Jan-Nov)
- BPJS Ketenagakerjaan (JKK, JKM, JHT, JP)
- BPJS Kesehatan
- Manajemen Lembur dengan validasi atasan
- Perhitungan THR (Tunjangan Hari Raya)
- Pinjaman Karyawan dengan cicilan otomatis dari slip gaji
- Bukti Potong 1721-A1/A2
- e-Bupot XML export untuk DJP
- SPT Tahunan PPh 21 aggregation
- E-Filing DJP (API integration)
- BPJS API integration (TK & Kes)
- BPJS CSV upload untuk SPT Management
- Rekap iuran BPJS
- Dashboard pribadi untuk setiap karyawan
- Shift Scheduling dengan rotasi (3-shift weekly, 4-shift daily)
- Bulk Assign Shift ke banyak karyawan
- Sistem role/grup 4 tingkat
- Integrasi Mesin Absensi (Multi-brand):
  - ZKTeco (Direct TCP/UDP via PyZK)
  - Solution, Fingerspot, ATT2000 (via CSV/Excel import)
  - ADMS Cloud Push (Flask server)
  - Generic CSV/Excel import untuk semua merek
- Mobile PWA + GPS + Selfie Attendance
- SAP Fiori-inspired UI/UX design
- Masa uji coba 5 hari (trial mode)
    """,
    'author': 'Susilo Raden',
    'website': 'https://www.linkedin.com/in/susilo-raden-68a19049',
    'license': 'LGPL-3',
    'depends': [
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
        'python': ['pyzk', 'openpyxl', 'requests'],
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
        'views/hr_employee_views.xml',
        'views/hr_department_views.xml',
        'views/hr_contract_views.xml',
        'views/hr_payslip_views.xml',
        'views/hr_payslip_payment_views.xml',
        'views/hr_overtime_views.xml',
        'views/hr_thr_views.xml',
        'views/hr_bpjs_rate_views.xml',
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
            'hr_payroll_indonesia/static/src/js/selfie_checkin.js',
            'hr_payroll_indonesia/static/src/xml/selfie_checkin.xml',
            'hr_payroll_indonesia/static/src/js/help_guide.js',
            'hr_payroll_indonesia/static/src/xml/help_guide.xml',
        ],
    },
    'post_init_hook': 'post_init_hook',
    'installable': True,
    'application': False,
    'auto_install': False,
    'images': ['static/description/icon.png'],
}
