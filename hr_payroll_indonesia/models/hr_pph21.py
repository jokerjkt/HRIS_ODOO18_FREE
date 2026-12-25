# -*- coding: utf-8 -*-
"""
NusaHR — PPh 21 Computation Engine (TER + Pasal 17)
===================================================
Menghitung Pajak Penghasilan Pasal 21 sesuai regulasi Indonesia terbaru:
- PP No. 58 Tahun 2023 (Tarif Efektif Rata-Rata / TER Bulanan Kategori A, B, C)
- PMK No. 168/PMK.010/2023 (Masa Jan-Nov pakai TER, Desember rekonsiliasi Pasal 17)
- UU HPP No. 7 Tahun 2021 (Tarif Progresif Pasal 17: 5%-35%)
- PMK No. 101/PMK.010/2016 (PTKP)
- PMK No. 112/PMK.03/2022 & Coretax (NIK 16-digit sebagai NPWP)
"""
from odoo import models, fields, api
from .hr_employee import PTKP_VALUES


# ── Tarif Progresif PPh 21 (Pasal 17 UU HPP) ────────────────────────────────
TARIF_PPH21 = [
    (60_000_000,        0.05),
    (250_000_000,       0.15),
    (500_000_000,       0.25),
    (5_000_000_000,     0.30),
    (float('inf'),      0.35),
]

PTKP_TABLE = PTKP_VALUES

BIAYA_JABATAN_RATE = 0.05
BIAYA_JABATAN_MAX  = 6_000_000
BIAYA_JABATAN_MONTHLY_MAX = 500_000

TANPA_NPWP_SURCHARGE = 0.20

# ── Pemetaan PTKP ke Kategori TER (PP No. 58 Tahun 2023) ────────────────────
PTKP_TER_CATEGORY = {
    'TK/0': 'A',
    'TK/1': 'A',
    'K/0':  'A',
    'TK/2': 'B',
    'TK/3': 'B',
    'K/1':  'B',
    'K/2':  'B',
    'K/I/0': 'B',
    'K/I/1': 'B',
    'K/3':  'C',
    'K/I/2': 'C',
    'K/I/3': 'C',
}

# ── Tabel TER Bulanan Kategori A, B, C (Lampiran PP No. 58 Tahun 2023) ──────
TER_TABLE_A = [
    (5_400_000,      0.0000),
    (5_650_000,      0.0025),
    (5_950_000,      0.0050),
    (6_300_000,      0.0075),
    (6_750_000,      0.0100),
    (7_500_000,      0.0125),
    (8_550_000,      0.0150),
    (9_650_000,      0.0175),
    (10_050_000,     0.0200),
    (10_350_000,     0.0225),
    (10_700_000,     0.0250),
    (11_050_000,     0.0300),
    (11_600_000,     0.0350),
    (12_500_000,     0.0400),
    (13_750_000,     0.0500),
    (15_100_000,     0.0600),
    (16_950_000,     0.0700),
    (19_750_000,     0.0800),
    (24_150_000,     0.0900),
    (26_450_000,     0.1000),
    (28_000_000,     0.1100),
    (30_050_000,     0.1200),
    (32_400_000,     0.1300),
    (35_400_000,     0.1400),
    (39_100_000,     0.1500),
    (43_850_000,     0.1600),
    (47_800_000,     0.1700),
    (51_400_000,     0.1800),
    (56_300_000,     0.1900),
    (62_200_000,     0.2000),
    (68_600_000,     0.2100),
    (77_500_000,     0.2200),
    (89_000_000,     0.2300),
    (103_000_000,    0.2400),
    (125_000_000,    0.2500),
    (157_000_000,    0.2600),
    (206_000_000,    0.2700),
    (337_000_000,    0.2800),
    (454_000_000,    0.2900),
    (550_000_000,    0.3000),
    (695_000_000,    0.3100),
    (910_000_000,    0.3200),
    (1_400_000_000,  0.3300),
    (float('inf'),   0.3400),
]

TER_TABLE_B = [
    (6_200_000,      0.0000),
    (6_500_000,      0.0025),
    (6_850_000,      0.0050),
    (7_300_000,      0.0075),
    (9_200_000,      0.0100),
    (10_750_000,     0.0150),
    (11_250_000,     0.0200),
    (11_600_000,     0.0250),
    (12_600_000,     0.0300),
    (13_600_000,     0.0400),
    (14_950_000,     0.0500),
    (16_400_000,     0.0600),
    (18_450_000,     0.0700),
    (21_850_000,     0.0800),
    (26_000_000,     0.0900),
    (27_700_000,     0.1000),
    (29_350_000,     0.1100),
    (31_450_000,     0.1200),
    (33_950_000,     0.1300),
    (37_100_000,     0.1400),
    (41_100_000,     0.1500),
    (45_800_000,     0.1600),
    (49_500_000,     0.1700),
    (53_800_000,     0.1800),
    (58_500_000,     0.1900),
    (64_000_000,     0.2000),
    (71_000_000,     0.2100),
    (80_000_000,     0.2200),
    (93_000_000,     0.2300),
    (109_000_000,    0.2400),
    (129_000_000,    0.2500),
    (163_000_000,    0.2600),
    (211_000_000,    0.2700),
    (374_000_000,    0.2800),
    (459_000_000,    0.2900),
    (555_000_000,    0.3000),
    (704_000_000,    0.3100),
    (957_000_000,    0.3200),
    (1_405_000_000,  0.3300),
    (float('inf'),   0.3400),
]

TER_TABLE_C = [
    (6_600_000,      0.0000),
    (6_950_000,      0.0025),
    (7_350_000,      0.0050),
    (7_800_000,      0.0075),
    (8_850_000,      0.0100),
    (9_800_000,      0.0125),
    (10_950_000,     0.0150),
    (11_200_000,     0.0175),
    (12_050_000,     0.0200),
    (12_950_000,     0.0300),
    (14_150_000,     0.0400),
    (15_550_000,     0.0500),
    (17_050_000,     0.0600),
    (19_500_000,     0.0700),
    (22_700_000,     0.0800),
    (26_600_000,     0.0900),
    (28_100_000,     0.1000),
    (30_100_000,     0.1100),
    (32_600_000,     0.1200),
    (35_400_000,     0.1300),
    (38_900_000,     0.1400),
    (43_000_000,     0.1500),
    (47_400_000,     0.1600),
    (51_200_000,     0.1700),
    (55_800_000,     0.1800),
    (60_400_000,     0.1900),
    (66_700_000,     0.2000),
    (74_500_000,     0.2100),
    (83_200_000,     0.2200),
    (95_600_000,     0.2300),
    (110_000_000,    0.2400),
    (134_000_000,    0.2500),
    (169_000_000,    0.2600),
    (221_000_000,    0.2700),
    (390_000_000,    0.2800),
    (463_000_000,    0.2900),
    (561_000_000,    0.3000),
    (709_000_000,    0.3100),
    (965_000_000,    0.3200),
    (1_419_000_000,  0.3300),
    (float('inf'),   0.3400),
]

TER_TABLES = {
    'A': TER_TABLE_A,
    'B': TER_TABLE_B,
    'C': TER_TABLE_C,
}


def get_ter_category(ptkp_status):
    """Kembalikan kategori TER ('A', 'B', 'C') berdasarkan status PTKP."""
    return PTKP_TER_CATEGORY.get(ptkp_status or 'TK/0', 'A')


def get_ter_rate(category, monthly_gross):
    """Cari persentase tarif TER (desimal) untuk penghasilan bruto bulanan."""
    if monthly_gross <= 0:
        return 0.0
    table = TER_TABLES.get(category, TER_TABLE_A)
    for upper_limit, rate in table:
        if monthly_gross <= upper_limit:
            return rate
    return 0.3400


def hitung_pph21_ter(monthly_gross, ptkp_status='TK/0'):
    """Hitung PPh 21 bulanan menggunakan skema TER PP No. 58/2023."""
    if monthly_gross <= 0:
        return 0.0, 'A', 0.0
    category = get_ter_category(ptkp_status)
    rate = get_ter_rate(category, monthly_gross)
    return round(monthly_gross * rate), category, rate


TARIF_PPH21_FINAL_PESANGON = [
    (50_000_000,   0.00),
    (100_000_000,  0.05),
    (500_000_000,  0.15),
    (float('inf'), 0.25),
]

TARIF_PPH21_FINAL_PENSIUN_SEKALIGUS = [
    (50_000_000,   0.00),
    (float('inf'), 0.05),
]


def _compute_progressive_brackets(amount, brackets):
    """Hitung pajak progresif berlapis pada daftar (batas_atas, tarif)."""
    if amount <= 0:
        return 0.0
    pph = 0.0
    batas_bawah = 0.0
    for batas_atas, tarif in brackets:
        if amount <= batas_bawah:
            break
        lapisan = min(amount, batas_atas) - batas_bawah
        pph += lapisan * tarif
        batas_bawah = batas_atas
    return pph


def hitung_pph21_progresif(pkp_tahunan):
    """Hitung PPh 21 tahunan menggunakan tarif progresif berlapis Pasal 17."""
    return _compute_progressive_brackets(pkp_tahunan, TARIF_PPH21)


def hitung_pph21_final_sekaligus(gross_amount, scheme='pesangon', prev_gross_2yr=0.0):
    """Hitung PPh 21 Final Sekaligus sesuai PP No. 68 Tahun 2009 jo. PMK 168/2023.

    Mendukung akumulasi pembayaran bertahap dalam rentang 2 tahun kalender
    (pajak kumulatif dikurangi pajak atas porsi yang sudah dibayar sebelumnya).
    :param gross_amount: bruto pembayaran saat ini (Rp)
    :param scheme: 'pesangon' (0/5/15/25%) atau 'pensiun_tht' (0/5%)
    :param prev_gross_2yr: bruto pembayaran pesangon/pensiun sebelumnya dlm 2 th kalender
    :return: tuple (tax_amount, effective_rate_pct, detail_str)
    """
    if not gross_amount or gross_amount <= 0:
        return 0.0, 0.0, 'Bruto Rp 0 -> PPh 21 Final Rp 0'
    brackets = (
        TARIF_PPH21_FINAL_PENSIUN_SEKALIGUS
        if scheme == 'pensiun_tht'
        else TARIF_PPH21_FINAL_PESANGON
    )
    prev_val = max(prev_gross_2yr or 0.0, 0.0)
    tax_cum = _compute_progressive_brackets(prev_val + gross_amount, brackets)
    tax_prev = _compute_progressive_brackets(prev_val, brackets)
    tax_now = round(max(tax_cum - tax_prev, 0.0))
    eff_pct = round((tax_now / gross_amount) * 100.0, 2) if gross_amount > 0 else 0.0
    label = 'Manfaat Pensiun/THT (PP 68/2009)' if scheme == 'pensiun_tht' else 'Uang Pesangon (PP 68/2009)'
    detail = (
        f'{label} | Bruto: Rp {gross_amount:,.0f} '
        f'(Akumulasi 2th sebelumnya: Rp {prev_val:,.0f}) -> '
        f'PPh 21 Final: Rp {tax_now:,.0f} ({eff_pct:.2f}%)'
    )
    return tax_now, eff_pct, detail


class HrPph21(models.Model):
    _name = 'hr.pph21'
    _description = 'Rincian Kalkulasi PPh 21'
    _order = 'payslip_id desc'

    payslip_id = fields.Many2one(
        'hr.payslip', string='Slip Gaji',
        required=True, ondelete='cascade',
    )
    employee_id = fields.Many2one(
        'hr.employee', string='Karyawan',
        related='payslip_id.employee_id', store=True,
    )
    period_month = fields.Integer(string='Bulan', compute='_compute_period', store=True)
    period_year = fields.Integer(string='Tahun', compute='_compute_period', store=True)

    # ── Metode & TER (PP 58/2023 & PMK 168/2023) ─────────────────────────────
    calculation_method = fields.Selection([
        ('ter', 'TER Bulanan (PP 58/2023)'),
        ('pasal17', 'Pasal 17 (Rekonsiliasi Desember)'),
    ], string='Metode Hitung', default='ter')
    ter_category = fields.Selection([
        ('A', 'Kategori A'),
        ('B', 'Kategori B'),
        ('C', 'Kategori C'),
    ], string='Kategori TER')
    ter_rate = fields.Float(string='Tarif TER (%)', digits=(5, 2))

    # ── Komponen Penghasilan Bulanan ─────────────────────────────────────────
    gaji_pokok        = fields.Float('Gaji Pokok (Rp)')
    tunjangan_tetap   = fields.Float('Tunjangan Tetap (Rp)')
    tunjangan_lain    = fields.Float('Tunjangan Tidak Tetap (Rp)')
    overtime          = fields.Float('Lembur (Rp)')
    premi_asuransi_comp = fields.Float('Premi JKK/JKM/Kes Perusahaan (Rp)')
    penghasilan_bruto_reguler = fields.Float('Bruto Reguler Bulanan (Rp)')
    penghasilan_bruto_reguler_tahunan = fields.Float('Bruto Reguler Setahun (Rp)')

    # ── THR & Bonus ──────────────────────────────────────────────────────────
    bonus_thr         = fields.Float('Bonus / THR (Rp)')
    pph21_bonus_thr   = fields.Float('PPh 21 atas Bonus/THR (Rp)')

    # ── Penghasilan bruto total ──────────────────────────────────────────────
    penghasilan_bruto = fields.Float('Penghasilan Bruto Bulanan (Rp)')
    penghasilan_bruto_tahunan = fields.Float('Penghasilan Bruto Setahun (Rp)')

    # ── Pengurang ────────────────────────────────────────────────────────────
    biaya_jabatan     = fields.Float('Biaya Jabatan (Rp)')
    iuran_pensiun_emp = fields.Float('Iuran Pensiun Karyawan (Rp)')
    bpjs_tk_jht_emp   = fields.Float('JHT Karyawan (Rp)')
    bpjs_tk_jp_emp    = fields.Float('JP Karyawan (Rp)')
    total_pengurang   = fields.Float('Total Pengurang (Rp)')

    # ── PKP ──────────────────────────────────────────────────────────────────
    ptkp_status       = fields.Char('Status PTKP')
    ptkp_amount       = fields.Float('PTKP (Rp/tahun)')
    penghasilan_neto  = fields.Float('Penghasilan Neto Setahun (Rp)')
    pkp_tahunan       = fields.Float('PKP Setahun (Rp)')

    # ── PPh 21 ───────────────────────────────────────────────────────────────
    pph21_tahunan     = fields.Float('PPh 21 Setahun (Rp)')
    pph21_bulanan     = fields.Float('PPh 21 Bulan Ini (Sebelum Adj.) (Rp)')
    pph21_surcharge   = fields.Float('Surcharge Tanpa NPWP/NIK (Rp)')

    # ── PPh 21 final ─────────────────────────────────────────────────────────
    pph21_final       = fields.Float('PPh 21 Terutang Bulan Ini (Rp)')
    pph21_akumulasi_jan_nov = fields.Float('Akumulasi PPh 21 Jan-Nov (Rp)')
    is_december_adj   = fields.Boolean('Penyesuaian Desember')
    npwp_has          = fields.Boolean('Memiliki NPWP/NIK Valid')
    note              = fields.Text('Keterangan')

    @api.depends('payslip_id.date_from')
    def _compute_period(self):
        for rec in self:
            if rec.payslip_id and rec.payslip_id.date_from:
                rec.period_month = rec.payslip_id.date_from.month
                rec.period_year = rec.payslip_id.date_from.year
            else:
                rec.period_month = 0
                rec.period_year = 0

    @api.model
    def _get_jan_nov_records(self, employee_id, year, exclude_payslip_id=False):
        """Ambil seluruh record PPh 21 aktif masa Jan-Nov pada tahun pajak terkait."""
        domain = [
            ('employee_id', '=', employee_id),
            ('period_year', '=', year),
            ('period_month', '>=', 1),
            ('period_month', '<=', 11),
            ('payslip_id.state', '!=', 'cancel'),
        ]
        if exclude_payslip_id:
            domain.append(('payslip_id', '!=', exclude_payslip_id))
        return self.search(domain)

    @api.model
    def _get_akumulasi_pph21(self, employee_id, year, exclude_payslip_id=False):
        """Hitung total PPh 21 yang sudah dipotong dari Jan-Nov."""
        existing = self._get_jan_nov_records(employee_id, year, exclude_payslip_id=exclude_payslip_id)
        return sum(existing.mapped('pph21_final'))

    @api.model
    def _has_tax_identity(self, emp):
        """Sesuai PMK 112/2022 & Coretax, NPWP atau NIK 16-digit valid berfungsi sebagai TIN."""
        if emp.npwp_has:
            return True
        if emp.nik:
            digits = ''.join(filter(str.isdigit, emp.nik))
            if len(digits) == 16:
                return True
        return False

    @api.model
    def compute_for_payslip(self, payslip, lines_dict):
        """
        Entry point utama — menghitung PPh 21 sesuai PP 58/2023 & PMK 168/2023:
        - Masa Jan-Nov: Tarif Efektif Rata-Rata (TER Kategori A/B/C) × Bruto Sebulan
        - Masa Desember: Rekonsiliasi setahun Tarif Progresif Pasal 17 - Akumulasi Jan-Nov
        """
        emp = payslip.employee_id
        date_from = payslip.date_from

        # ── 1. Komponen Penghasilan & Premi Asuransi Perusahaan (Objek PPh 21) ─
        gaji_pokok  = lines_dict.get('IDN_BASIC', 0.0)
        tunj_tetap  = lines_dict.get('IDN_TUNJ_TETAP', 0.0)
        tunj_lain   = lines_dict.get('IDN_TUNJ_TIDAK_TETAP', 0.0)
        overtime    = lines_dict.get('IDN_OVERTIME', 0.0)
        bonus_thr   = lines_dict.get('IDN_BONUS', 0.0) + lines_dict.get('IDN_THR', 0.0)

        # JKK, JKM, dan BPJS Kesehatan yang dibayar perusahaan menambah bruto pajak
        jkk_comp = lines_dict.get('IDN_BPJS_TK_JKK', 0.0)
        jkm_comp = lines_dict.get('IDN_BPJS_TK_JKM', 0.0)
        kes_comp = lines_dict.get('IDN_BPJS_KES_COMP', 0.0)
        premi_comp = jkk_comp + jkm_comp + kes_comp

        bruto_reguler_bulanan = gaji_pokok + tunj_tetap + tunj_lain + overtime + premi_comp
        penghasilan_bruto = bruto_reguler_bulanan + bonus_thr

        jht_emp_month = lines_dict.get('IDN_BPJS_TK_JHT_EMP', 0.0)
        jp_emp_month  = lines_dict.get('IDN_BPJS_TK_JP_EMP', 0.0)

        ptkp_status = emp.ptkp_status or 'TK/0'
        ptkp_amount = PTKP_TABLE.get(ptkp_status, 54_000_000)
        has_tin = self._has_tax_identity(emp)

        is_december = date_from.month == 12
        ter_category = get_ter_category(ptkp_status)
        ter_rate_dec = get_ter_rate(ter_category, penghasilan_bruto)

        akumulasi_jan_nov = 0.0
        surcharge_annual = 0.0
        pph21_bonus_thr = 0.0

        if not is_december:
            # ── Masa Pajak Jan-Nov: TER (PP 58/2023) ─────────────────────────
            calculation_method = 'ter'
            pph21_bulanan = round(penghasilan_bruto * ter_rate_dec)
            pph21_final = pph21_bulanan
            if bonus_thr > 0 and penghasilan_bruto > 0:
                pph21_bonus_thr = round(pph21_bulanan * (bonus_thr / penghasilan_bruto))

            # Proyeksi tahunan untuk referensi UI / SPT sementara
            bruto_reguler_tahunan = bruto_reguler_bulanan * 12
            penghasilan_bruto_tahunan = bruto_reguler_tahunan + bonus_thr
            biaya_jabatan_tahunan = min(penghasilan_bruto_tahunan * BIAYA_JABATAN_RATE, BIAYA_JABATAN_MAX)
            jht_annual = jht_emp_month * 12
            jp_annual = jp_emp_month * 12
            total_pengurang_tahunan = biaya_jabatan_tahunan + jht_annual + jp_annual
            penghasilan_neto = max(penghasilan_bruto_tahunan - total_pengurang_tahunan, 0.0)
            pkp_tahunan = max(penghasilan_neto - ptkp_amount, 0.0)
            pkp_tahunan = (pkp_tahunan // 1000) * 1000
            pph21_tahunan = hitung_pph21_progresif(pkp_tahunan)
            biaya_jabatan_display = biaya_jabatan_tahunan / 12.0
            total_pengurang_display = total_pengurang_tahunan / 12.0
            note_text = (
                f'TER {ter_category} ({ter_rate_dec * 100:.2f}%) — {date_from.strftime("%B %Y")} '
                f'(PP 58/2023)'
            )
        else:
            # ── Masa Pajak Desember: Rekonsiliasi Tahunan Pasal 17 ───────────
            calculation_method = 'pasal17'
            jan_nov = self._get_jan_nov_records(
                emp.id, date_from.year, exclude_payslip_id=payslip.id
            )
            months_worked = min(len(jan_nov) + 1, 12)
            akumulasi_jan_nov = sum(jan_nov.mapped('pph21_final'))

            bruto_reguler_tahunan = sum(jan_nov.mapped('penghasilan_bruto_reguler')) + bruto_reguler_bulanan
            penghasilan_bruto_tahunan = sum(jan_nov.mapped('penghasilan_bruto')) + penghasilan_bruto

            biaya_jabatan_cap = min(BIAYA_JABATAN_MONTHLY_MAX * months_worked, BIAYA_JABATAN_MAX)
            biaya_jabatan_tahunan = min(penghasilan_bruto_tahunan * BIAYA_JABATAN_RATE, biaya_jabatan_cap)
            jht_annual = sum(jan_nov.mapped('bpjs_tk_jht_emp')) + jht_emp_month
            jp_annual = sum(jan_nov.mapped('bpjs_tk_jp_emp')) + jp_emp_month
            total_pengurang_tahunan = biaya_jabatan_tahunan + jht_annual + jp_annual

            penghasilan_neto = max(penghasilan_bruto_tahunan - total_pengurang_tahunan, 0.0)
            pkp_tahunan = max(penghasilan_neto - ptkp_amount, 0.0)
            pkp_tahunan = (pkp_tahunan // 1000) * 1000

            pph21_tahunan = hitung_pph21_progresif(pkp_tahunan)
            if not has_tin:
                surcharge_annual = round(pph21_tahunan * TANPA_NPWP_SURCHARGE)
                pph21_tahunan += surcharge_annual

            pph21_final = round(pph21_tahunan - akumulasi_jan_nov)
            pph21_bulanan = pph21_final
            biaya_jabatan_display = biaya_jabatan_tahunan / months_worked
            total_pengurang_display = total_pengurang_tahunan / months_worked
            note_text = (
                f'Rekonsiliasi Desember {date_from.year} ({months_worked} bulan, Pasal 17 UU HPP) — '
                f'Setahun: {pph21_tahunan:,.0f} | Dipotong Jan-Nov: {akumulasi_jan_nov:,.0f}'
            )

        # ── Simpan rincian ───────────────────────────────────────────────────
        existing = self.search([('payslip_id', '=', payslip.id)], limit=1)
        vals = {
            'payslip_id':                        payslip.id,
            'calculation_method':                calculation_method,
            'ter_category':                      ter_category,
            'ter_rate':                          round(ter_rate_dec * 100, 2),
            'gaji_pokok':                        gaji_pokok,
            'tunjangan_tetap':                   tunj_tetap,
            'tunjangan_lain':                    tunj_lain,
            'overtime':                          overtime,
            'premi_asuransi_comp':               premi_comp,
            'bonus_thr':                         bonus_thr,
            'penghasilan_bruto_reguler':         bruto_reguler_bulanan,
            'penghasilan_bruto_reguler_tahunan': bruto_reguler_tahunan,
            'penghasilan_bruto':                 penghasilan_bruto,
            'penghasilan_bruto_tahunan':         penghasilan_bruto_tahunan,
            'biaya_jabatan':                     biaya_jabatan_display,
            'bpjs_tk_jht_emp':                   jht_emp_month,
            'bpjs_tk_jp_emp':                    jp_emp_month,
            'total_pengurang':                   total_pengurang_display,
            'ptkp_status':                       ptkp_status,
            'ptkp_amount':                       ptkp_amount,
            'penghasilan_neto':                  penghasilan_neto,
            'pkp_tahunan':                       pkp_tahunan,
            'pph21_tahunan':                     pph21_tahunan,
            'pph21_bulanan':                     pph21_bulanan,
            'pph21_bonus_thr':                   pph21_bonus_thr,
            'pph21_surcharge':                   surcharge_annual,
            'pph21_final':                       pph21_final,
            'pph21_akumulasi_jan_nov':           akumulasi_jan_nov,
            'is_december_adj':                   is_december,
            'npwp_has':                          has_tin,
            'note':                              note_text,
        }
        if existing:
            existing.write(vals)
        else:
            self.create(vals)

        return pph21_final
