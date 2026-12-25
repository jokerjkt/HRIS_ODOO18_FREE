# -*- coding: utf-8 -*-
"""
NusaHR — Engine PHK, Pensiun & Kompensasi PKWT Indonesia
=========================================================
Mengimplementasikan perhitungan hak berakhirnya hubungan kerja secara menyeluruh:
- UU No. 6 Tahun 2023 (Cipta Kerja — Pasal 156 & Pasal 157 Komponen Upah + Batas Bawah UMK)
- Putusan MK No. 168/PUU-XXI/2023 (Formula pesangon sebagai batas "paling sedikit")
- PP No. 35 Tahun 2021:
  * Pasal 15-16 : Uang Kompensasi berakhirnya PKWT
  * Pasal 40    : Tabel Uang Pesangon (UP), UPMK, dan UPH
  * Pasal 41-57 : Faktor pengali per alasan PHK (termasuk Pensiun Pasal 56 = 1.75x UP)
  * Pasal 58    : Perhitungan/offset iuran program pensiun (DPLK) pemberi kerja
  * Pasal 59    : Mode kesepakatan khusus Usaha Mikro & Usaha Kecil
- PP No. 7 Tahun 2021 (Kriteria Skala Usaha Mikro, Kecil, Menengah, Besar)
- PP No. 45 Tahun 2015 (Usia Pensiun BPJS JP: 59 tahun pada 2025-2027)
- PP No. 37 Tahun 2021 jo. PP No. 6 Tahun 2025 (JKP 60% upah maks Rp 5jt x 6 bln)
- Perpres No. 82 Tahun 2018 jo. Perpres No. 59 Tahun 2024 (JKN BPJS Kesehatan 6 bln pasca-PHK)
- PP No. 68 Tahun 2009 jo. PMK No. 168 Tahun 2023 (PPh 21 Final Sekaligus & TER PKWT)
"""
from datetime import timedelta
from dateutil.relativedelta import relativedelta

from odoo import models, fields, api
from odoo.exceptions import UserError, ValidationError

from .hr_bpjs import (
    BPJS_JKN_PHK_MONTHS,
    compute_jkp_estimate,
    get_bpjs_jp_pension_age,
)
from .hr_pph21 import (
    hitung_pph21_final_sekaligus,
    hitung_pph21_ter,
)

# ── Tabel Masa Kerja PP No. 35 Tahun 2021 ─────────────────────────────────────
# Pasal 40 ayat (2): (batas_tahun_eksklusif, bulan_upah)
UP_YEARS_TABLE = [
    (1, 1.0),
    (2, 2.0),
    (3, 3.0),
    (4, 4.0),
    (5, 5.0),
    (6, 6.0),
    (7, 7.0),
    (8, 8.0),
    (float('inf'), 9.0),
]

# Pasal 40 ayat (3): (batas_tahun_eksklusif, bulan_upah)
UPMK_YEARS_TABLE = [
    (3, 0.0),
    (6, 2.0),
    (9, 3.0),
    (12, 4.0),
    (15, 5.0),
    (18, 6.0),
    (21, 7.0),
    (24, 8.0),
    (float('inf'), 10.0),
]

# ── Matriks Alasan PHK / Pensiun / PKWT (PP 35/2021) ──────────────────────────
TERMINATION_REASON_CONFIG = {
    'pensiun': {
        'label': 'Memasuki Usia Pensiun (Pasal 56)',
        'pasal': 'Pasal 56 PP 35/2021',
        'type': 'pensiun',
        'up_mult': 1.75,
        'upmk_mult': 1.0,
        'uang_pisah': False,
        'jkp': False,
        'jkn_6m': False,
    },
    'meninggal': {
        'label': 'Pekerja Meninggal Dunia (Pasal 57)',
        'pasal': 'Pasal 57 PP 35/2021',
        'type': 'phk',
        'up_mult': 2.0,
        'upmk_mult': 1.0,
        'uang_pisah': False,
        'jkp': False,
        'jkn_6m': False,
    },
    'sakit_berkepanjangan': {
        'label': 'Sakit Berkepanjangan / Cacat Kecelakaan Kerja >= 12 Bln (Pasal 55)',
        'pasal': 'Pasal 55 PP 35/2021',
        'type': 'phk',
        'up_mult': 2.0,
        'upmk_mult': 1.0,
        'uang_pisah': False,
        'jkp': False,
        'jkn_6m': True,
    },
    'merger': {
        'label': 'Merger / Peleburan / Pemisahan Tidak Lanjut Kerja (Pasal 41)',
        'pasal': 'Pasal 41 PP 35/2021',
        'type': 'phk',
        'up_mult': 1.0,
        'upmk_mult': 1.0,
        'uang_pisah': False,
        'jkp': True,
        'jkn_6m': True,
    },
    'akuisisi': {
        'label': 'Pengambilalihan / Akuisisi Perusahaan (Pasal 42 ayat 1)',
        'pasal': 'Pasal 42 ayat (1) PP 35/2021',
        'type': 'phk',
        'up_mult': 1.0,
        'upmk_mult': 1.0,
        'uang_pisah': False,
        'jkp': True,
        'jkn_6m': True,
    },
    'akuisisi_tolak': {
        'label': 'Akuisisi Ubah Syarat & Pekerja Tidak Bersedia (Pasal 42 ayat 2)',
        'pasal': 'Pasal 42 ayat (2) PP 35/2021',
        'type': 'phk',
        'up_mult': 0.5,
        'upmk_mult': 1.0,
        'uang_pisah': False,
        'jkp': True,
        'jkn_6m': True,
    },
    'efisiensi_cegah_rugi': {
        'label': 'Efisiensi untuk Mencegah Kerugian (Pasal 43 ayat 1)',
        'pasal': 'Pasal 43 ayat (1) PP 35/2021',
        'type': 'phk',
        'up_mult': 1.0,
        'upmk_mult': 1.0,
        'uang_pisah': False,
        'jkp': True,
        'jkn_6m': True,
    },
    'efisiensi_rugi': {
        'label': 'Efisiensi Karena Perusahaan Mengalami Kerugian (Pasal 43 ayat 2)',
        'pasal': 'Pasal 43 ayat (2) PP 35/2021',
        'type': 'phk',
        'up_mult': 0.5,
        'upmk_mult': 1.0,
        'uang_pisah': False,
        'jkp': True,
        'jkn_6m': True,
    },
    'tutup_rugi': {
        'label': 'Perusahaan Tutup Karena Rugi 2 Tahun / Force Majeure (Pasal 44 ayat 1)',
        'pasal': 'Pasal 44 ayat (1) PP 35/2021',
        'type': 'phk',
        'up_mult': 0.5,
        'upmk_mult': 1.0,
        'uang_pisah': False,
        'jkp': True,
        'jkn_6m': True,
    },
    'tutup_bukan_rugi': {
        'label': 'Perusahaan Tutup Bukan Karena Kerugian (Pasal 44 ayat 2)',
        'pasal': 'Pasal 44 ayat (2) PP 35/2021',
        'type': 'phk',
        'up_mult': 1.0,
        'upmk_mult': 1.0,
        'uang_pisah': False,
        'jkp': True,
        'jkn_6m': True,
    },
    'force_majeure_tutup': {
        'label': 'Keadaan Memaksa (Force Majeure) Perusahaan Tutup (Pasal 45 ayat 1)',
        'pasal': 'Pasal 45 ayat (1) PP 35/2021',
        'type': 'phk',
        'up_mult': 0.5,
        'upmk_mult': 1.0,
        'uang_pisah': False,
        'jkp': True,
        'jkn_6m': True,
    },
    'force_majeure_buka': {
        'label': 'Force Majeure Tidak Mengakibatkan Perusahaan Tutup (Pasal 45 ayat 2)',
        'pasal': 'Pasal 45 ayat (2) PP 35/2021',
        'type': 'phk',
        'up_mult': 0.75,
        'upmk_mult': 1.0,
        'uang_pisah': False,
        'jkp': True,
        'jkn_6m': True,
    },
    'pkpu': {
        'label': 'Perusahaan dalam Keadaan PKPU (Pasal 46)',
        'pasal': 'Pasal 46 PP 35/2021',
        'type': 'phk',
        'up_mult': 0.5,
        'upmk_mult': 1.0,
        'uang_pisah': False,
        'jkp': True,
        'jkn_6m': True,
    },
    'pailit': {
        'label': 'Perusahaan Pailit (Pasal 47)',
        'pasal': 'Pasal 47 PP 35/2021',
        'type': 'phk',
        'up_mult': 0.5,
        'upmk_mult': 1.0,
        'uang_pisah': False,
        'jkp': True,
        'jkn_6m': True,
    },
    'pelanggaran_pengusaha': {
        'label': 'Permohonan PHK Pekerja Karena Pelanggaran Pengusaha (Pasal 48)',
        'pasal': 'Pasal 48 PP 35/2021',
        'type': 'phk',
        'up_mult': 1.0,
        'upmk_mult': 1.0,
        'uang_pisah': False,
        'jkp': True,
        'jkn_6m': True,
    },
    'phi_tolak': {
        'label': 'Putusan PHI Menolak Permohonan PHK Pekerja (Pasal 49)',
        'pasal': 'Pasal 49 PP 35/2021',
        'type': 'phk',
        'up_mult': 0.0,
        'upmk_mult': 0.0,
        'uang_pisah': True,
        'jkp': False,
        'jkn_6m': False,
    },
    'resign': {
        'label': 'Mengundurkan Diri Atas Kemauan Sendiri / Resign (Pasal 50)',
        'pasal': 'Pasal 50 PP 35/2021',
        'type': 'phk',
        'up_mult': 0.0,
        'upmk_mult': 0.0,
        'uang_pisah': True,
        'jkp': False,
        'jkn_6m': False,
    },
    'mangkir': {
        'label': 'Mangkir >= 5 Hari Berturut-Turut & Dipanggil 2x (Pasal 51)',
        'pasal': 'Pasal 51 PP 35/2021',
        'type': 'phk',
        'up_mult': 0.0,
        'upmk_mult': 0.0,
        'uang_pisah': True,
        'jkp': False,
        'jkn_6m': True,
    },
    'pelanggaran_sp3': {
        'label': 'Pelanggaran PK/PP/PKB Setelah SP 1, 2, 3 (Pasal 52 ayat 1)',
        'pasal': 'Pasal 52 ayat (1) PP 35/2021',
        'type': 'phk',
        'up_mult': 0.5,
        'upmk_mult': 1.0,
        'uang_pisah': False,
        'jkp': True,
        'jkn_6m': True,
    },
    'pelanggaran_mendesak': {
        'label': 'Pelanggaran Bersifat Mendesak / Berat (Pasal 52 ayat 2)',
        'pasal': 'Pasal 52 ayat (2) PP 35/2021',
        'type': 'phk',
        'up_mult': 0.0,
        'upmk_mult': 0.0,
        'uang_pisah': True,
        'jkp': False,
        'jkn_6m': True,
    },
    'ditahan_non_rugi': {
        'label': 'Ditahan Pihak Berwajib Bukan Merugikan Perusahaan (Pasal 54)',
        'pasal': 'Pasal 54 ayat (1)/(4) PP 35/2021',
        'type': 'phk',
        'up_mult': 0.0,
        'upmk_mult': 1.0,
        'uang_pisah': False,
        'jkp': False,
        'jkn_6m': True,
    },
    'ditahan_rugi': {
        'label': 'Ditahan / Diputus Bersalah Merugikan Perusahaan (Pasal 54)',
        'pasal': 'Pasal 54 ayat (2)/(5) PP 35/2021',
        'type': 'phk',
        'up_mult': 0.0,
        'upmk_mult': 0.0,
        'uang_pisah': True,
        'jkp': False,
        'jkn_6m': True,
    },
    'pkwt_selesai': {
        'label': 'Berakhirnya Masa Kontrak PKWT (Pasal 15-16)',
        'pasal': 'Pasal 15-16 PP 35/2021',
        'type': 'pkwt',
        'up_mult': 0.0,
        'upmk_mult': 0.0,
        'uang_pisah': False,
        'jkp': False,
        'jkn_6m': False,
    },
}


def _lookup_years_months(years, table):
    """Cari jumlah bulan upah berdasarkan masa kerja (tahun) dari tabel PP 35/2021."""
    for max_yr, months in table:
        if years < max_yr:
            return months
    return table[-1][1]


def compute_tenure_breakdown(join_date, termination_date):
    """Hitung rincian masa kerja inklusif (tahun, sisa bulan, sisa hari, total bulan)."""
    if not join_date or not termination_date or termination_date < join_date:
        return 0, 0, 0, 0
    delta = relativedelta(termination_date + timedelta(days=1), join_date)
    years = max(delta.years, 0)
    months_rem = max(delta.months, 0)
    days_rem = max(delta.days, 0)
    total_months = (years * 12) + months_rem
    return years, months_rem, days_rem, total_months


class HrTermination(models.Model):
    _name = 'hr.termination'
    _description = 'PHK, Pensiun & Kompensasi PKWT'
    _inherit = ['mail.thread', 'trial.mixin']
    _order = 'termination_date desc, id desc'

    name = fields.Char(string='Nomor Dokumen', readonly=True, copy=False, default='/')
    employee_id = fields.Many2one(
        'hr.employee',
        string='Karyawan',
        required=True,
        tracking=True,
    )
    department_id = fields.Many2one(
        'hr.department',
        related='employee_id.department_id',
        store=True,
    )
    company_id = fields.Many2one(
        'res.company',
        string='Perusahaan',
        default=lambda self: self.env.company,
        required=True,
    )
    company_scale = fields.Selection(
        related='company_id.nusahr_company_scale',
        string='Skala Usaha',
        store=True,
    )
    version_id = fields.Many2one(
        'hr.version',
        string='Kontrak / Versi Acuan',
        domain="[('employee_id', '=', employee_id)]",
    )

    # ── Jenis & Alasan Berakhir Kerja ────────────────────────────────────────
    settlement_type = fields.Selection(
        selection=[
            ('phk', 'PHK (PKWTT — Pesangon / UPMK / UPH)'),
            ('pensiun', 'Pensiun (Pasal 56 PP 35/2021)'),
            ('pkwt', 'Berakhirnya PKWT (Kompensasi Pasal 15-16)'),
        ],
        string='Kategori Penyelesaian',
        required=True,
        default='phk',
        tracking=True,
    )
    termination_reason = fields.Selection(
        selection=[(k, v['label']) for k, v in TERMINATION_REASON_CONFIG.items()],
        string='Alasan & Dasar Pasal (PP 35/2021)',
        required=True,
        default='efisiensi_cegah_rugi',
        tracking=True,
    )
    legal_basis_label = fields.Char(
        string='Dasar Hukum',
        compute='_compute_amounts',
        store=True,
    )
    calculation_mode = fields.Selection(
        selection=[
            ('auto', 'Formula Baku PP 35/2021 (+ Batas Minimum Putusan MK 168/2023)'),
            ('manual', 'Kesepakatan / Input Manual (Pasal 59 / Pasal 16(6) / PKB)'),
        ],
        string='Mode Perhitungan',
        default='auto',
        required=True,
        tracking=True,
    )
    allow_below_minimum_settlement = fields.Boolean(
        string='Sepakat di Bawah Minimum (PB Tertulis)',
        help='Untuk Usaha Menengah/Besar: centang hanya jika terdapat Perjanjian Bersama (PB) sah '
             'yang menyepakati nominal di bawah ketentuan minimum PP 35/2021 jo. Putusan MK 168/2023.',
    )

    # ── Tanggal & Masa Kerja ─────────────────────────────────────────────────
    join_date = fields.Date(string='Tanggal Mulai Kerja', required=True)
    termination_date = fields.Date(
        string='Tanggal Efektif Berakhir',
        required=True,
        default=fields.Date.today,
        tracking=True,
    )
    tenure_years = fields.Integer(string='Masa Kerja (Tahun)', compute='_compute_amounts', store=True)
    tenure_months_rem = fields.Integer(string='Sisa Bulan', compute='_compute_amounts', store=True)
    tenure_total_months = fields.Integer(string='Total Masa Kerja (Bulan)', compute='_compute_amounts', store=True)
    tenure_display = fields.Char(string='Rincian Masa Kerja', compute='_compute_amounts', store=True)

    # ── Komponen Upah Dasar (Pasal 157 UU Cipta Kerja) ───────────────────────
    wage_basic = fields.Float(string='Gaji Pokok (Rp)')
    wage_fixed_allowance = fields.Float(string='Tunjangan Tetap (Rp)')
    wage_manual_override = fields.Float(
        string='Upah Dasar Manual (Rp)',
        help='Isi jika upah acuan berbeda dari Gaji Pokok + Tunjangan Tetap di kontrak.',
    )
    umk_minimum = fields.Float(related='company_id.nusahr_umk_minimum', string='UMK Perusahaan (Rp)')
    umk_floor_applied = fields.Boolean(string='Menggunakan Lantai UMK', compute='_compute_amounts', store=True)
    wage_basis = fields.Float(
        string='Upah Acuan Pesangon (Rp)',
        compute='_compute_amounts',
        store=True,
        help='Upah Pokok + Tunjangan Tetap (minimal UMK bila diset) sesuai Pasal 157 UU Cipta Kerja.',
    )

    # ── Perhitungan Formula Otomatis PP 35/2021 ──────────────────────────────
    up_base_months = fields.Float(string='Bulan Dasar UP', compute='_compute_amounts', store=True)
    up_multiplier = fields.Float(string='Pengali UP', compute='_compute_amounts', store=True)
    up_auto = fields.Float(string='UP Kalkulasi (Rp)', compute='_compute_amounts', store=True)

    upmk_base_months = fields.Float(string='Bulan Dasar UPMK', compute='_compute_amounts', store=True)
    upmk_multiplier = fields.Float(string='Pengali UPMK', compute='_compute_amounts', store=True)
    upmk_auto = fields.Float(string='UPMK Kalkulasi (Rp)', compute='_compute_amounts', store=True)

    pkwt_auto = fields.Float(string='Kompensasi PKWT Kalkulasi (Rp)', compute='_compute_amounts', store=True)

    # ── Rincian UPH (Pasal 40 ayat 4) ────────────────────────────────────────
    unused_leave_days = fields.Float(string='Sisa Cuti Belum Gugur (Hari)')
    uph_leave_divisor = fields.Float(string='Pembagi Upah Harian Cuti', default=21.0)
    uph_leave_amount = fields.Float(string='Nilai Penggantian Cuti (Rp)', compute='_compute_amounts', store=True)
    uph_return_cost = fields.Float(string='Biaya/Ongkos Pulang (Rp)')
    uph_other = fields.Float(string='UPH Lainnya sesuai PK/PP/PKB (Rp)')
    uph_auto = fields.Float(string='UPH Kalkulasi (Rp)', compute='_compute_amounts', store=True)

    # ── Sisi Manual / Override (UMKM Pasal 59 & Putusan MK > Minimum) ────────
    up_manual = fields.Float(string='UP Manual / Kesepakatan (Rp)')
    upmk_manual = fields.Float(string='UPMK Manual / Kesepakatan (Rp)')
    uph_manual = fields.Float(string='UPH Manual / Kesepakatan (Rp)')
    uang_pisah_amount = fields.Float(string='Uang Pisah sesuai PK/PP/PKB (Rp)')
    pkwt_manual = fields.Float(string='Kompensasi PKWT Manual (Rp)')

    up_used = fields.Float(string='Uang Pesangon Final (Rp)', compute='_compute_amounts', store=True)
    upmk_used = fields.Float(string='UPMK Final (Rp)', compute='_compute_amounts', store=True)
    uph_used = fields.Float(string='UPH Final (Rp)', compute='_compute_amounts', store=True)
    pkwt_used = fields.Float(string='Kompensasi PKWT Final (Rp)', compute='_compute_amounts', store=True)

    # ── Offset Program Pensiun / DPLK (Pasal 58 PP 35/2021) ──────────────────
    dplk_offset_amount = fields.Float(
        string='Offset Manfaat Pensiun / DPLK Pemberi Kerja (Rp)',
        help='Pasal 58 PP 35/2021: iuran program pensiun porsi pemberi kerja mengurangi UP + UPMK + Uang Pisah.',
    )
    employer_benefit_after_dplk = fields.Float(
        string='Kewajiban UP/UPMK/Uang Pisah Setelah Offset DPLK (Rp)',
        compute='_compute_amounts',
        store=True,
    )
    statutory_minimum_core = fields.Float(
        string='Batas Minimum PP 35/2021 (UP + UPMK)',
        compute='_compute_amounts',
        store=True,
    )
    gross_amount = fields.Float(
        string='Total Hak Bruto Dibayarkan (Rp)',
        compute='_compute_amounts',
        store=True,
    )

    # ── Perpajakan (PP 68/2009 Final & PMK 168/2023 TER PKWT) ─────────────────
    tax_scheme = fields.Selection(
        selection=[
            ('final_pesangon', 'PPh 21 Final Pesangon (PP 68/2009: 0%/5%/15%/25%)'),
            ('final_pensiun_tht', 'PPh 21 Final Pensiun/THT/JHT Sekaligus (PP 68/2009: 0%/5%)'),
            ('non_final_ter', 'PPh 21 Tidak Final / TER (PMK 168/2023 — Kompensasi PKWT)'),
            ('exempt', 'Bebas / Disesuaikan Manual'),
        ],
        string='Skema Pajak PPh 21',
        default='final_pesangon',
        required=True,
    )
    prev_severance_2yr = fields.Float(
        string='Akumulasi Pesangon 2 Tahun Kalender Sebelumnya (Rp)',
        help='PP 68/2009: pembayaran bertahap maks 2 tahun kalender dihitung kumulatif lapisannya.',
    )
    pph21_auto = fields.Float(string='PPh 21 Kalkulasi (Rp)', compute='_compute_tax_and_net', store=True)
    pph21_manual = fields.Float(string='PPh 21 Override Manual (Rp)')
    pph21_amount = fields.Float(string='Potongan PPh 21 Final (Rp)', compute='_compute_tax_and_net', store=True)
    pph21_effective_rate = fields.Float(string='Tarif Efektif (%)', digits=(5, 2), compute='_compute_tax_and_net', store=True)
    pph21_detail = fields.Char(string='Rincian Pajak', compute='_compute_tax_and_net', store=True)

    # ── Pinjaman Karyawan & Penerimaan Bersih ────────────────────────────────
    deduct_active_loan = fields.Boolean(string='Potong Sisa Pinjaman Karyawan', default=True)
    loan_remaining_auto = fields.Float(string='Sisa Hutang Pinjaman Aktif (Rp)', compute='_compute_tax_and_net', store=True)
    loan_deduction = fields.Float(string='Potongan Pelunasan Pinjaman (Rp)', compute='_compute_tax_and_net', store=True)
    net_amount = fields.Float(string='Total Diterima Bersih / Take-Home (Rp)', compute='_compute_tax_and_net', store=True)

    # ── Sinkronisasi BPJS (JP, JHT, JKP, BPJS Kesehatan 6 Bln) ───────────────
    employee_age_years = fields.Integer(string='Usia Saat Berakhir (Th)', compute='_compute_bpjs_checklist', store=True)
    jp_pension_age = fields.Integer(string='Usia Pensiun BPJS JP (PP 45/2015)', compute='_compute_bpjs_checklist', store=True)
    bpjs_jp_claim_ready = fields.Boolean(string='Siap Klaim Manfaat BPJS JP', compute='_compute_bpjs_checklist', store=True)
    jkp_eligible = fields.Boolean(string='Memenuhi Syarat Klaim JKP (PP 6/2025)', compute='_compute_bpjs_checklist', store=True)
    jkp_monthly_benefit = fields.Float(string='Estimasi Manfaat JKP / Bulan (Rp)', compute='_compute_bpjs_checklist', store=True)
    jkn_6m_eligible = fields.Boolean(string='Hak BPJS Kesehatan 6 Bln Bebas Iuran', compute='_compute_bpjs_checklist', store=True)
    bpjs_offboarding_note = fields.Text(string='Checklist Administrasi BPJS', compute='_compute_bpjs_checklist', store=True)

    # ── Offboarding Kontrak & Jurnal Akuntansi GL ────────────────────────────
    close_contract_on_paid = fields.Boolean(string='Tutup Kontrak & Catat Tgl Keluar saat Dibayar', default=True)
    auto_post_journal = fields.Boolean(string='Buat Jurnal GL Otomatis saat Konfirmasi', default=True)
    journal_id = fields.Many2one(
        'account.journal',
        string='Jurnal Umum',
        domain="[('type', '=', 'general'), ('company_id', '=', company_id)]",
    )
    move_id = fields.Many2one('account.move', string='Jurnal Akuntansi (GL)', readonly=True, copy=False)
    move_state = fields.Selection(related='move_id.state', string='Status Jurnal', store=False)
    note = fields.Text(string='Catatan / Nomor Surat Keputusan / PB')

    state = fields.Selection(
        selection=[
            ('draft', 'Draft'),
            ('confirmed', 'Dikonfirmasi'),
            ('paid', 'Sudah Dibayar'),
            ('cancelled', 'Dibatalkan'),
        ],
        string='Status',
        default='draft',
        tracking=True,
        copy=False,
    )

    # ────────────────────────────────────────────────────────────────────────
    # Onchange Defaults
    # ────────────────────────────────────────────────────────────────────────

    @api.onchange('employee_id')
    def _onchange_employee_id(self):
        if not self.employee_id:
            return
        emp = self.employee_id
        self.company_id = emp.company_id or self.env.company
        self.join_date = emp.join_date or fields.Date.today()
        self.dplk_offset_amount = emp.dplk_employer_balance or 0.0

        version = emp.version_id or self.env['hr.version'].search([
            ('employee_id', '=', emp.id),
        ], order='id desc', limit=1)
        if version:
            self.version_id = version.id
            self.wage_basic = version.wage or 0.0
            self.wage_fixed_allowance = version.x_tunjangan_tetap or 0.0
            if not emp.join_date and version.contract_date_start:
                self.join_date = version.contract_date_start

        scale = (self.company_id.nusahr_company_scale or 'medium')
        self.calculation_mode = 'manual' if scale in ('micro', 'small') else 'auto'

        if emp.employee_contract_type == 'contract':
            self.settlement_type = 'pkwt'
            self.termination_reason = 'pkwt_selesai'
            self.tax_scheme = 'non_final_ter'

    @api.onchange('settlement_type')
    def _onchange_settlement_type(self):
        if self.settlement_type == 'pensiun':
            self.termination_reason = 'pensiun'
            self.tax_scheme = 'final_pesangon'
        elif self.settlement_type == 'pkwt':
            self.termination_reason = 'pkwt_selesai'
            self.tax_scheme = 'non_final_ter'
        else:
            if self.termination_reason in ('pensiun', 'pkwt_selesai'):
                self.termination_reason = 'efisiensi_cegah_rugi'
            self.tax_scheme = 'final_pesangon'

    @api.onchange('termination_reason')
    def _onchange_termination_reason(self):
        cfg = TERMINATION_REASON_CONFIG.get(self.termination_reason)
        if cfg:
            self.settlement_type = cfg['type']
            self.tax_scheme = 'non_final_ter' if cfg['type'] == 'pkwt' else 'final_pesangon'

    # ────────────────────────────────────────────────────────────────────────
    # Compute: Masa Kerja, Komponen Upah, Pesangon, UPMK, UPH, PKWT, DPLK
    # ────────────────────────────────────────────────────────────────────────

    @api.depends(
        'employee_id', 'employee_id.is_wni', 'company_id', 'company_id.nusahr_company_scale',
        'company_id.nusahr_umk_minimum', 'settlement_type', 'termination_reason',
        'calculation_mode', 'join_date', 'termination_date',
        'wage_basic', 'wage_fixed_allowance', 'wage_manual_override',
        'unused_leave_days', 'uph_leave_divisor', 'uph_return_cost', 'uph_other',
        'up_manual', 'upmk_manual', 'uph_manual', 'uang_pisah_amount', 'pkwt_manual',
        'dplk_offset_amount',
    )
    def _compute_amounts(self):
        for rec in self:
            cfg = TERMINATION_REASON_CONFIG.get(rec.termination_reason, {})
            rec.legal_basis_label = cfg.get('pasal', 'PP 35/2021')

            years, months_rem, _days_rem, total_months = compute_tenure_breakdown(
                rec.join_date, rec.termination_date
            )
            rec.tenure_years = years
            rec.tenure_months_rem = months_rem
            rec.tenure_total_months = total_months
            rec.tenure_display = f'{years} tahun {months_rem} bulan ({total_months} bln)'

            raw_wage = (
                rec.wage_manual_override
                if rec.wage_manual_override > 0
                else (rec.wage_basic or 0.0) + (rec.wage_fixed_allowance or 0.0)
            )
            umk = rec.company_id.nusahr_umk_minimum if rec.company_id else 0.0
            if umk > 0 and raw_wage < umk:
                wage_basis = umk
                rec.umk_floor_applied = True
            else:
                wage_basis = max(raw_wage, 0.0)
                rec.umk_floor_applied = False
            rec.wage_basis = wage_basis

            # UPH (Pasal 40 ayat 4)
            divisor = rec.uph_leave_divisor if rec.uph_leave_divisor and rec.uph_leave_divisor > 0 else 21.0
            leave_val = round((wage_basis / divisor) * max(rec.unused_leave_days or 0.0, 0.0))
            rec.uph_leave_amount = leave_val
            rec.uph_auto = leave_val + max(rec.uph_return_cost or 0.0, 0.0) + max(rec.uph_other or 0.0, 0.0)

            # UP & UPMK & PKWT formula
            is_pkwt = (rec.settlement_type == 'pkwt')
            is_wni = rec.employee_id.is_wni if rec.employee_id else True
            if is_pkwt:
                rec.up_base_months = 0.0
                rec.up_multiplier = 0.0
                rec.up_auto = 0.0
                rec.upmk_base_months = 0.0
                rec.upmk_multiplier = 0.0
                rec.upmk_auto = 0.0
                # Pasal 15-16 PP 35/2021: min 1 bulan, dikecualikan untuk TKA
                if total_months >= 1 and is_wni:
                    rec.pkwt_auto = round((total_months / 12.0) * wage_basis)
                else:
                    rec.pkwt_auto = 0.0
            else:
                up_m = _lookup_years_months(years, UP_YEARS_TABLE)
                upmk_m = _lookup_years_months(years, UPMK_YEARS_TABLE)
                up_mult = cfg.get('up_mult', 0.0)
                upmk_mult = cfg.get('upmk_mult', 0.0)
                rec.up_base_months = up_m
                rec.up_multiplier = up_mult
                rec.up_auto = round(up_m * up_mult * wage_basis)
                rec.upmk_base_months = upmk_m
                rec.upmk_multiplier = upmk_mult
                rec.upmk_auto = round(upmk_m * upmk_mult * wage_basis)
                rec.pkwt_auto = 0.0

            rec.statutory_minimum_core = rec.up_auto + rec.upmk_auto

            # Apply manual mode / overrides
            is_manual = (rec.calculation_mode == 'manual')
            rec.up_used = rec.up_manual if (is_manual or rec.up_manual > 0) else rec.up_auto
            rec.upmk_used = rec.upmk_manual if (is_manual or rec.upmk_manual > 0) else rec.upmk_auto
            rec.uph_used = rec.uph_manual if (is_manual or rec.uph_manual > 0) else rec.uph_auto
            rec.pkwt_used = rec.pkwt_manual if (is_manual or rec.pkwt_manual > 0) else rec.pkwt_auto

            if is_pkwt:
                rec.employer_benefit_after_dplk = 0.0
                rec.gross_amount = rec.pkwt_used + rec.uph_used
            else:
                core_benefit = rec.up_used + rec.upmk_used + max(rec.uang_pisah_amount or 0.0, 0.0)
                dplk = max(rec.dplk_offset_amount or 0.0, 0.0)
                after_dplk = max(core_benefit - dplk, 0.0)
                rec.employer_benefit_after_dplk = after_dplk
                rec.gross_amount = after_dplk + rec.uph_used

    # ────────────────────────────────────────────────────────────────────────
    # Compute: PPh 21 Final (PP 68/2009) / TER PKWT, Pinjaman, & Bersih
    # ────────────────────────────────────────────────────────────────────────

    @api.depends(
        'employee_id', 'employee_id.ptkp_status', 'gross_amount',
        'wage_basis', 'tax_scheme', 'prev_severance_2yr', 'pph21_manual',
        'deduct_active_loan', 'state',
    )
    def _compute_tax_and_net(self):
        Loan = self.env['hr.loan']
        for rec in self:
            gross = max(rec.gross_amount or 0.0, 0.0)
            if rec.tax_scheme == 'exempt' or gross <= 0:
                tax_auto, eff_pct, detail = 0.0, 0.0, 'Bebas pemotongan pajak / Rp 0'
            elif rec.tax_scheme in ('final_pesangon', 'final_pensiun_tht'):
                scheme = 'pensiun_tht' if rec.tax_scheme == 'final_pensiun_tht' else 'pesangon'
                tax_auto, eff_pct, detail = hitung_pph21_final_sekaligus(
                    gross, scheme=scheme, prev_gross_2yr=rec.prev_severance_2yr
                )
            else:
                # Non-final TER (PMK 168/2023) untuk Kompensasi PKWT: selisih TER gabungan vs gaji rutin
                ptkp = rec.employee_id.ptkp_status if rec.employee_id else 'TK/0'
                base_reg = max(rec.wage_basis or 0.0, 0.0)
                tax_with_comp, cat, rate_with = hitung_pph21_ter(base_reg + gross, ptkp)
                tax_reg_only, _, _ = hitung_pph21_ter(base_reg, ptkp)
                tax_auto = max(tax_with_comp - tax_reg_only, 0.0)
                eff_pct = round((tax_auto / gross) * 100.0, 2) if gross > 0 else 0.0
                detail = (
                    f'TER Tidak Final Kat {cat} (PMK 168/2023) | '
                    f'Bruto Gabungan Rp {base_reg + gross:,.0f} ({rate_with * 100:.2f}%) -> '
                    f'Tambahan PPh Kompensasi PKWT: Rp {tax_auto:,.0f}'
                )

            rec.pph21_auto = tax_auto
            tax_final = rec.pph21_manual if rec.pph21_manual > 0 else tax_auto
            rec.pph21_amount = tax_final
            rec.pph21_effective_rate = round((tax_final / gross) * 100.0, 2) if gross > 0 else 0.0
            rec.pph21_detail = detail

            # Hitung sisa pinjaman aktif saat masih Draft; kunci potongan saat Confirmed/Paid
            if rec.state == 'draft':
                loan_rem = 0.0
                if rec.employee_id:
                    running_loans = Loan.search([
                        ('employee_id', '=', rec.employee_id.id),
                        ('state', '=', 'running'),
                        ('remaining', '>', 0),
                    ])
                    loan_rem = sum(running_loans.mapped('remaining'))
                rec.loan_remaining_auto = loan_rem
                after_tax = max(gross - tax_final, 0.0)
                loan_ded = min(loan_rem, after_tax) if rec.deduct_active_loan else 0.0
                rec.loan_deduction = loan_ded
                rec.net_amount = max(after_tax - loan_ded, 0.0)
            else:
                after_tax = max(gross - tax_final, 0.0)
                loan_ded = rec.loan_deduction if rec.deduct_active_loan else 0.0
                rec.loan_deduction = loan_ded
                rec.net_amount = max(after_tax - loan_ded, 0.0)

    # ────────────────────────────────────────────────────────────────────────
    # Compute: Checklist BPJS (JP 59 th, JKP 60%, JHT, BPJS Kes 6 bln)
    # ────────────────────────────────────────────────────────────────────────

    @api.depends(
        'employee_id', 'employee_id.birthday', 'employee_id.is_wni',
        'employee_id.bpjs_tk_months_24m', 'company_id', 'company_id.nusahr_company_scale',
        'company_id.nusahr_bpjs_jp_active', 'company_id.nusahr_bpjs_jht_active',
        'company_id.nusahr_bpjs_jkp_active', 'company_id.nusahr_retirement_age',
        'termination_date', 'termination_reason', 'settlement_type', 'wage_basis',
    )
    def _compute_bpjs_checklist(self):
        for rec in self:
            emp = rec.employee_id
            comp = rec.company_id or self.env.company
            term_dt = rec.termination_date or fields.Date.today()
            jp_age = get_bpjs_jp_pension_age(term_dt)
            rec.jp_pension_age = jp_age

            age_years = 30
            if emp and emp.birthday:
                age_years = max(relativedelta(term_dt, emp.birthday).years, 0)
            rec.employee_age_years = age_years

            flags = comp._get_effective_bpjs_flags() if hasattr(comp, '_get_effective_bpjs_flags') else {'jht': True, 'jp': True}
            rec.bpjs_jp_claim_ready = bool(flags['jp'] and emp and emp.birthday and age_years >= jp_age)

            cfg = TERMINATION_REASON_CONFIG.get(rec.termination_reason, {})
            contrib_24m = emp.bpjs_tk_months_24m if emp else 0
            is_wni = emp.is_wni if emp else True
            jkp_res = compute_jkp_estimate(
                upah_dasar=rec.wage_basis,
                contrib_months_24m=contrib_24m,
                is_wni=is_wni,
                age_years=age_years,
                jkp_active=comp.nusahr_bpjs_jkp_active,
                reason_eligible=cfg.get('jkp', False),
            )
            rec.jkp_eligible = jkp_res['eligible']
            rec.jkp_monthly_benefit = jkp_res['monthly_benefit']
            rec.jkn_6m_eligible = bool(cfg.get('jkn_6m', False))

            notes = []
            scale_label = dict(comp._fields['nusahr_company_scale'].selection).get(comp.nusahr_company_scale, comp.nusahr_company_scale)
            notes.append(f'Skala Usaha: {scale_label}')
            if flags['jht']:
                notes.append('• JHT (PP 60/2015): Saldo JHT dapat dicairkan penuh setelah masa tunggu 1 bulan nonaktif.')
            else:
                notes.append('• JHT: Perusahaan Mikro belum mengaktifkan program JHT.')

            if flags['jp']:
                if emp and emp.birthday:
                    if rec.bpjs_jp_claim_ready:
                        notes.append(f'• JP (PP 45/2015): Usia {age_years} th >= batas JP {jp_age} th — siap klaim manfaat pensiun.')
                    else:
                        notes.append(
                            f'• JP (PP 45/2015): Usia saat berakhir {age_years} th < batas JP {jp_age} th (2025-2027); '
                            f'manfaat bulanan JP baru dapat diklaim saat usia {jp_age} tahun.'
                        )
                else:
                    notes.append(f'• JP (PP 45/2015): Usia pensiun JP saat ini {jp_age} th (isi Tanggal Lahir untuk cek otomatis).')
            else:
                notes.append('• JP (Perpres 109/2013): Opsional/nonaktif untuk skala Usaha Mikro/Kecil.')

            if rec.jkp_eligible:
                notes.append(
                    f'• JKP (PP 6/2025): LAYAK KLAIM 60% upah = Rp {rec.jkp_monthly_benefit:,.0f}/bln '
                    f'maks 6 bln (cap upah Rp 5jt, batas klaim 6 bln sejak PHK via SIAPKerja).'
                )
            else:
                notes.append(
                    f'• JKP (PP 6/2025): Belum memenuhi klaim (alasan PHK={cfg.get("jkp", False)}, '
                    f'masa iur 24 bln={contrib_24m}/12 bln, usia={age_years} th).'
                )

            if rec.jkn_6m_eligible:
                notes.append(
                    f'• BPJS Kesehatan (Perpres 59/2024): Berhak jaminan JKN {BPJS_JKN_PHK_MONTHS} bulan tanpa iuran '
                    f'— wajib unggah bukti lapor PHK/PB/PHI ke e-Dabu.'
                )
            else:
                notes.append('• BPJS Kesehatan: Tidak masuk skema jaminan PHK 6 bulan (lanjutkan PBPU mandiri / PBI).')

            rec.bpjs_offboarding_note = '\n'.join(notes)

    # ────────────────────────────────────────────────────────────────────────
    # CRUD & Validations
    # ────────────────────────────────────────────────────────────────────────

    @api.model_create_multi
    def create(self, vals_list):
        self._enforce_trial()
        for vals in vals_list:
            if not vals.get('name') or vals['name'] == '/':
                vals['name'] = self.env['ir.sequence'].next_by_code('hr.termination') or 'PHK-001'
        return super().create(vals_list)

    def _validate_statutory_minimum(self):
        """Pastikan Usaha Menengah/Besar tidak di bawah batas minimum PP 35/2021 jo. Putusan MK 168/2023."""
        for rec in self:
            if (
                rec.company_scale in ('medium', 'large')
                and rec.settlement_type != 'pkwt'
                and not rec.allow_below_minimum_settlement
                and (rec.up_used + rec.upmk_used + rec.dplk_offset_amount) + 1.0 < rec.statutory_minimum_core
            ):
                raise ValidationError(
                    'Untuk Usaha Menengah/Besar, jumlah UP + UPMK (termasuk offset DPLK Pasal 58) '
                    f'tidak boleh di bawah batas paling sedikit PP 35/2021 jo. Putusan MK 168/2023 '
                    f'(Rp {rec.statutory_minimum_core:,.0f}). Centang "Sepakat di Bawah Minimum (PB Tertulis)" '
                    'jika memang ada Perjanjian Bersama yang sah.'
                )

    # ────────────────────────────────────────────────────────────────────────
    # Accounting GL (account.move) & Loan/Contract Offboarding
    # ────────────────────────────────────────────────────────────────────────

    def _create_accounting_move(self):
        """Buat dan posting jurnal akuntansi pesangon/pensiun/PKWT ke GL Odoo / NusaAccounting."""
        self.ensure_one()
        if self.move_id and self.move_id.state == 'posted':
            return self.move_id
        if self.gross_amount <= 0:
            return False

        company = self.company_id or self.env.company
        journal = self.journal_id or self.env['account.journal'].sudo().search([
            ('type', '=', 'general'),
            ('company_id', '=', company.id),
        ], limit=1)
        if not journal:
            return False

        payslip_helper = self.env['hr.payslip']
        acc_beban_phk = payslip_helper._find_account(company, ['610006', '610001'], ['expense', 'expense_direct_cost'])
        acc_hutang_gaji = payslip_helper._find_account(company, ['211011'], ['liability_current', 'liability_payable'])
        acc_hutang_pph21 = payslip_helper._find_account(company, ['211007'], ['liability_current', 'liability_payable'])
        acc_piutang_emp = payslip_helper._find_account(company, ['113002', '211011'], ['asset_receivable', 'asset_current', 'liability_current'])

        if not acc_beban_phk or not acc_hutang_gaji:
            return False

        partner_id = self.employee_id.work_contact_id.id if self.employee_id.work_contact_id else False
        lines = []

        def add_line(account, label, debit=0.0, credit=0.0):
            debit = round(debit, 2)
            credit = round(credit, 2)
            if debit == 0.0 and credit == 0.0:
                return
            vals = {'name': label, 'account_id': account.id, 'debit': debit, 'credit': credit}
            if partner_id:
                vals['partner_id'] = partner_id
            lines.append((0, 0, vals))

        type_label = dict(self._fields['settlement_type'].selection).get(self.settlement_type, 'PHK')
        add_line(acc_beban_phk, f'{type_label} Bruto - {self.employee_id.name}', debit=self.gross_amount)
        if self.pph21_amount > 0:
            add_line(acc_hutang_pph21 or acc_hutang_gaji, f'Hutang PPh 21 ({self.tax_scheme}) - {self.employee_id.name}', credit=self.pph21_amount)
        if self.loan_deduction > 0:
            add_line(acc_piutang_emp or acc_hutang_gaji, f'Pelunasan Pinjaman - {self.employee_id.name}', credit=self.loan_deduction)
        add_line(acc_hutang_gaji, f'Hutang Penyelesaian Kerja Bersih - {self.employee_id.name}', credit=self.net_amount)

        move_vals = {
            'move_type': 'entry',
            'date': self.termination_date or fields.Date.today(),
            'journal_id': journal.id,
            'company_id': company.id,
            'ref': f'{self.name} ({self.employee_id.name})',
            'line_ids': lines,
        }
        if 'backdate_reason' in self.env['account.move']._fields:
            today_dt = fields.Date.context_today(self)
            move_date = move_vals['date']
            if move_date and (today_dt - move_date).days > 7:
                move_vals['backdate_reason'] = f'Posting jurnal {self.name} ({self.employee_id.name})'

        if self.move_id and self.move_id.state == 'draft':
            self.move_id.line_ids.unlink()
            self.move_id.write(move_vals)
            move = self.move_id
        else:
            move = self.env['account.move'].sudo().create(move_vals)
        move.action_post()
        self.move_id = move.id
        return move

    def _settle_active_loans(self):
        """Lunasi cicilan pinjaman aktif sebesar loan_deduction saat pembayaran."""
        for rec in self:
            if not rec.deduct_active_loan or rec.loan_deduction <= 0:
                continue
            remaining_to_apply = rec.loan_deduction
            loans = self.env['hr.loan'].search([
                ('employee_id', '=', rec.employee_id.id),
                ('state', '=', 'running'),
                ('remaining', '>', 0),
            ], order='loan_date asc, id asc')
            for loan in loans:
                if remaining_to_apply <= 0:
                    break
                unpaid_lines = loan.loan_line_ids.filtered(lambda l: not l.paid).sorted('sequence')
                for line in unpaid_lines:
                    if remaining_to_apply <= 0:
                        break
                    if remaining_to_apply >= line.amount:
                        line.write({'paid': True, 'paid_date': rec.termination_date or fields.Date.today()})
                        remaining_to_apply -= line.amount
                    else:
                        # Pecah sebagian pelunasan jika saldo bersih hanya menutup sebagian cicilan
                        sisa_line = line.amount - remaining_to_apply
                        line.write({
                            'amount': remaining_to_apply,
                            'paid': True,
                            'paid_date': rec.termination_date or fields.Date.today(),
                        })
                        self.env['hr.loan.line'].create({
                            'loan_id': loan.id,
                            'sequence': line.sequence + 1,
                            'due_date': line.due_date,
                            'amount': sisa_line,
                            'paid': False,
                        })
                        remaining_to_apply = 0.0
                if not unpaid_lines and remaining_to_apply > 0 and loan.remaining > 0:
                    pay_full = min(remaining_to_apply, loan.remaining)
                    self.env['hr.loan.line'].create({
                        'loan_id': loan.id,
                        'sequence': len(loan.loan_line_ids) + 1,
                        'due_date': rec.termination_date or fields.Date.today(),
                        'amount': pay_full,
                        'paid': True,
                        'paid_date': rec.termination_date or fields.Date.today(),
                    })
                    remaining_to_apply -= pay_full
                if loan.remaining <= 0:
                    loan.action_done()

    # ────────────────────────────────────────────────────────────────────────
    # Workflow Actions
    # ────────────────────────────────────────────────────────────────────────

    def action_confirm(self):
        self._enforce_trial()
        self._validate_statutory_minimum()
        for rec in self:
            if rec.state != 'draft':
                raise UserError('Hanya dokumen berstatus Draft yang dapat dikonfirmasi.')
            rec.state = 'confirmed'
            if rec.auto_post_journal and rec.gross_amount > 0:
                rec._create_accounting_move()

    def action_mark_paid(self):
        self._enforce_trial()
        for rec in self:
            if rec.state != 'confirmed':
                raise UserError('Konfirmasi dokumen terlebih dahulu sebelum menandai sudah dibayar.')
            rec._settle_active_loans()
            if rec.close_contract_on_paid:
                rec.employee_id.sudo().write({'termination_date': rec.termination_date})
                version = rec.version_id or rec.employee_id.version_id
                if version:
                    vvals = {}
                    if not version.contract_date_start:
                        vvals['contract_date_start'] = rec.join_date or rec.termination_date
                    if not version.contract_date_end or version.contract_date_end > rec.termination_date:
                        vvals['contract_date_end'] = rec.termination_date
                    if vvals:
                        version.sudo().write(vvals)
            rec.state = 'paid'

    def action_cancel(self):
        for rec in self:
            if rec.state == 'paid':
                raise UserError('Dokumen yang sudah dibayar tidak dapat dibatalkan.')
            if rec.move_id:
                if rec.move_id.state == 'posted':
                    rec.move_id.sudo().button_draft()
                if rec.move_id.state == 'draft':
                    rec.move_id.sudo().button_cancel()
            rec.state = 'cancelled'

    def action_reset_draft(self):
        for rec in self:
            if rec.state == 'paid':
                raise UserError('Dokumen yang sudah dibayar tidak dapat dikembalikan ke Draft.')
            if rec.move_id and rec.move_id.state == 'posted':
                rec.move_id.sudo().button_draft()
            rec.state = 'draft'

    def action_open_journal(self):
        self.ensure_one()
        if not self.move_id:
            return False
        return {
            'type': 'ir.actions.act_window',
            'name': 'Jurnal Penyelesaian Kerja',
            'res_model': 'account.move',
            'view_mode': 'form',
            'res_id': self.move_id.id,
        }

    def action_print_settlement(self):
        self.ensure_one()
        return self.env.ref('hr_payroll_indonesia.action_report_hr_termination').report_action(self)
