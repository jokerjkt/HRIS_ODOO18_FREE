# -*- coding: utf-8 -*-
"""
BPJS Computation Engine
========================
Menghitung iuran BPJS Ketenagakerjaan dan BPJS Kesehatan.

Referensi:
- PP No. 44 Tahun 2015 (JKK, JKM)
- PP No. 46 Tahun 2015 (JHT)
- PP No. 45 Tahun 2015 (JP)
- Perpres No. 75 Tahun 2019 (BPJS Kesehatan)
- PerBPJS No. 6 Tahun 2023 (update rate BPJS Kesehatan)
"""
from odoo import models, fields, api

# ── Rate BPJS Ketenagakerjaan ────────────────────────────────────────────────
BPJS_TK_RATES = {
    'JHT': {'employee': 0.02,  'employer': 0.037},   # Jaminan Hari Tua
    'JP':  {'employee': 0.01,  'employer': 0.02},    # Jaminan Pensiun
    'JKM': {'employee': 0.0,   'employer': 0.003},   # Jaminan Kematian
}

# Batas upah JP efektif Maret 2026 (diupdate tiap tahun oleh pemerintah; bisa dioverride via ir.config_parameter)
JP_MAX_WAGE = 11_086_300   # Rp 11.086.300/bulan (SE BPJS TK 2026)

# ── Rate BPJS Kesehatan ──────────────────────────────────────────────────────
BPJS_KES_EMPLOYEE_RATE = 0.01   # 1% ditanggung karyawan
BPJS_KES_EMPLOYER_RATE = 0.04   # 4% ditanggung perusahaan
BPJS_KES_MAX_WAGE      = 12_000_000  # Rp 12.000.000/bulan


def _normalize_bpjs_rate(val, fallback):
    """Normalisasi nilai rate (mendukung desimal 0.0024 maupun persen 0.24)."""
    if not val or val <= 0:
        return fallback
    return val / 100.0 if val > 0.1 else val


class HrBpjs(models.Model):
    """
    Model bantu untuk menyimpan rincian iuran BPJS per slip gaji.
    """
    _name = 'hr.bpjs'
    _description = 'Rincian Iuran BPJS'
    _order = 'payslip_id desc'

    payslip_id = fields.Many2one(
        'hr.payslip',
        string='Slip Gaji',
        required=True,
        ondelete='cascade',
    )
    employee_id = fields.Many2one(
        'hr.employee',
        related='payslip_id.employee_id',
        store=True,
    )
    upah_dasar = fields.Float('Upah Dasar Penghitungan (Rp)')

    # ── BPJS Ketenagakerjaan — Karyawan ──────────────────────────────────────
    jht_emp  = fields.Float('JHT Karyawan (2%) Rp')
    jp_emp   = fields.Float('JP Karyawan (1%) Rp')
    total_tk_emp = fields.Float('Total Potongan TK Karyawan (Rp)')

    # ── BPJS Ketenagakerjaan — Perusahaan ────────────────────────────────────
    jkk_comp = fields.Float('JKK Perusahaan (Rp)')
    jkm_comp = fields.Float('JKM Perusahaan (0.3%) Rp')
    jht_comp = fields.Float('JHT Perusahaan (3.7%) Rp')
    jp_comp  = fields.Float('JP Perusahaan (2%) Rp')
    total_tk_comp = fields.Float('Total Kontribusi TK Perusahaan (Rp)')

    # ── BPJS Kesehatan ────────────────────────────────────────────────────────
    bpjs_kes_emp  = fields.Float('BPJS Kes Karyawan (1%) Rp')
    bpjs_kes_comp = fields.Float('BPJS Kes Perusahaan (4%) Rp')
    upah_kes_base = fields.Float('Upah Dasar BPJS Kes (capped Rp 12jt)')

    # ── Total ─────────────────────────────────────────────────────────────────
    total_potongan_karyawan = fields.Float('Total Potongan Karyawan (Rp)')
    total_kontribusi_perusahaan = fields.Float('Total Kontribusi Perusahaan (Rp)')
    note = fields.Text('Keterangan')

    # ────────────────────────────────────────────────────────────────────────
    # Business Logic
    # ────────────────────────────────────────────────────────────────────────

    @api.model
    def compute_for_payslip(self, payslip, lines_dict):
        """
        Entry point utama — hitung semua komponen BPJS untuk satu payslip.

        :param payslip: record hr.payslip
        :param lines_dict: dict {code: amount}
        :return: dict berisi semua nilai BPJS (untuk dipakai salary rules)
        """
        emp = payslip.employee_id

        # Upah dasar = gaji pokok + tunjangan tetap
        upah_dasar = (
            lines_dict.get('IDN_BASIC', 0.0)
            + lines_dict.get('IDN_TUNJ_TETAP', 0.0)
        )

        # ── BPJS Ketenagakerjaan ──────────────────────────────────────────
        jkk_class = emp.bpjs_tk_jkk_class or 'I'
        rate_rec = self.env['hr.bpjs.rate'].search(
            [('code', '=', jkk_class)], limit=1
        )
        jht_emp_rate  = _normalize_bpjs_rate(rate_rec.jht_rate_employee, BPJS_TK_RATES['JHT']['employee']) if rate_rec else BPJS_TK_RATES['JHT']['employee']
        jht_comp_rate = _normalize_bpjs_rate(rate_rec.jht_rate_employer, BPJS_TK_RATES['JHT']['employer']) if rate_rec else BPJS_TK_RATES['JHT']['employer']
        jp_emp_rate   = _normalize_bpjs_rate(rate_rec.jp_rate_employee, BPJS_TK_RATES['JP']['employee']) if rate_rec else BPJS_TK_RATES['JP']['employee']
        jp_comp_rate  = _normalize_bpjs_rate(rate_rec.jp_rate_employer, BPJS_TK_RATES['JP']['employer']) if rate_rec else BPJS_TK_RATES['JP']['employer']
        jkk_rate      = _normalize_bpjs_rate(rate_rec.jkk_rate, 0.0024) if rate_rec else 0.0024
        jkm_rate      = _normalize_bpjs_rate(rate_rec.jkm_rate, BPJS_TK_RATES['JKM']['employer']) if rate_rec else BPJS_TK_RATES['JKM']['employer']

        params = self.env['ir.config_parameter'].sudo()
        try:
            jp_max_wage = float(params.get_str('hr_payroll_indonesia.bpjs_jp_max_wage', str(JP_MAX_WAGE)) or JP_MAX_WAGE)
        except (TypeError, ValueError):
            jp_max_wage = JP_MAX_WAGE
        try:
            kes_max_wage = float(params.get_str('hr_payroll_indonesia.bpjs_kes_max_wage', str(BPJS_KES_MAX_WAGE)) or BPJS_KES_MAX_WAGE)
        except (TypeError, ValueError):
            kes_max_wage = BPJS_KES_MAX_WAGE

        # JHT
        jht_emp  = upah_dasar * jht_emp_rate
        jht_comp = upah_dasar * jht_comp_rate

        # JP — upah dibatasi jp_max_wage
        upah_jp = min(upah_dasar, jp_max_wage)
        jp_emp   = upah_jp * jp_emp_rate
        jp_comp  = upah_jp * jp_comp_rate

        # JKK — rate sesuai kelompok risiko karyawan
        jkk_comp = upah_dasar * jkk_rate

        # JKM
        jkm_comp = upah_dasar * jkm_rate

        total_tk_emp  = jht_emp + jp_emp
        total_tk_comp = jkk_comp + jkm_comp + jht_comp + jp_comp

        # ── BPJS Kesehatan ────────────────────────────────────────────────
        upah_kes = min(upah_dasar, kes_max_wage)
        bpjs_kes_emp  = upah_kes * BPJS_KES_EMPLOYEE_RATE
        bpjs_kes_comp = upah_kes * BPJS_KES_EMPLOYER_RATE

        total_potongan     = total_tk_emp + bpjs_kes_emp
        total_kontribusi   = total_tk_comp + bpjs_kes_comp

        # Simpan rincian
        existing = self.search([('payslip_id', '=', payslip.id)], limit=1)
        vals = {
            'payslip_id':               payslip.id,
            'upah_dasar':               upah_dasar,
            'jht_emp':                  jht_emp,
            'jp_emp':                   jp_emp,
            'total_tk_emp':             total_tk_emp,
            'jkk_comp':                 jkk_comp,
            'jkm_comp':                 jkm_comp,
            'jht_comp':                 jht_comp,
            'jp_comp':                  jp_comp,
            'total_tk_comp':            total_tk_comp,
            'bpjs_kes_emp':             bpjs_kes_emp,
            'bpjs_kes_comp':            bpjs_kes_comp,
            'upah_kes_base':            upah_kes,
            'total_potongan_karyawan':  total_potongan,
            'total_kontribusi_perusahaan': total_kontribusi,
            'note': f'Upah dasar: {upah_dasar:,.0f} | JP cap: {upah_jp:,.0f} | Kes cap: {upah_kes:,.0f}',
        }
        if existing:
            existing.write(vals)
        else:
            self.create(vals)

        return {
            'IDN_BPJS_TK_JHT_EMP':  jht_emp,
            'IDN_BPJS_TK_JP_EMP':   jp_emp,
            'IDN_BPJS_TK_JKK':      jkk_comp,
            'IDN_BPJS_TK_JKM':      jkm_comp,
            'IDN_BPJS_TK_JHT_COMP': jht_comp,
            'IDN_BPJS_TK_JP_COMP':  jp_comp,
            'IDN_BPJS_KES_EMP':     bpjs_kes_emp,
            'IDN_BPJS_KES_COMP':    bpjs_kes_comp,
        }
