# -*- coding: utf-8 -*-
"""
Company Extension — Skala Usaha, BPJS & Kebijakan Pensiun NusaHR
==================================================================
Menyesuaikan kepatuhan regulasi berdasarkan skala perusahaan swasta:
- PP No. 7 Tahun 2021 (Kriteria Usaha Mikro, Kecil, Menengah, Besar)
- Perpres No. 109 Tahun 2013 (Penahapan kewajiban JKK, JKM, JHT, JP)
- PP No. 35 Tahun 2021 Pasal 16(6) & Pasal 59 (Mode kesepakatan Mikro/Kecil)
- PP No. 45 Tahun 2015 (Usia Pensiun BPJS JP: 59 tahun pada 2025-2027)
- PP No. 37 Tahun 2021 jo. PP No. 6 Tahun 2025 (JKP)
"""
from odoo import models, fields, api


COMPANY_SCALE_BPJS_DEFAULTS = {
    'micro':  {'jht': False, 'jp': False},
    'small':  {'jht': True,  'jp': False},
    'medium': {'jht': True,  'jp': True},
    'large':  {'jht': True,  'jp': True},
}


class ResCompany(models.Model):
    _inherit = 'res.company'

    nusahr_company_scale = fields.Selection(
        selection=[
            ('micro',  'Usaha Mikro (Modal <= Rp1M / Omzet <= Rp2M — Kesepakatan Pasal 59 & 16(6))'),
            ('small',  'Usaha Kecil (Modal <= Rp5M / Omzet <= Rp15M — Kesepakatan Pasal 59 & 16(6))'),
            ('medium', 'Usaha Menengah (Modal <= Rp10M / Omzet <= Rp50M — Wajib PP 35/2021 & 5 BPJS)'),
            ('large',  'Usaha Besar (Modal > Rp10M / Omzet > Rp50M — Wajib PP 35/2021 & 5 BPJS)'),
        ],
        string='Skala Usaha (PP 7/2021)',
        default='medium',
        required=True,
        help='Menentukan kewajiban rumus baku PP 35/2021 (Menengah/Besar) vs kesepakatan (Mikro/Kecil) '
             'serta kewajiban program BPJS JP/JHT sesuai Perpres 109/2013.',
    )
    nusahr_bpjs_jht_active = fields.Boolean(
        string='Ikut Program JHT BPJS TK',
        default=True,
        help='Wajib untuk Usaha Kecil, Menengah, dan Besar; opsional untuk Usaha Mikro (Perpres 109/2013).',
    )
    nusahr_bpjs_jp_active = fields.Boolean(
        string='Ikut Program JP (Jaminan Pensiun) BPJS TK',
        default=True,
        help='Wajib untuk Usaha Menengah & Besar; opsional untuk Usaha Mikro & Kecil (PP 45/2015 & Perpres 109/2013).',
    )
    nusahr_bpjs_jkp_active = fields.Boolean(
        string='Ikut Program JKP (Jaminan Kehilangan Pekerjaan)',
        default=True,
        help='PP 37/2021 jo. PP 6/2025: iuran 0,36% berasal dari rekomposisi JKK (0,14%) + subsidi Pemerintah (0,22%).',
    )
    nusahr_retirement_age = fields.Integer(
        string='Usia Pensiun Perusahaan (Tahun)',
        default=59,
        help='Usia pensiun sesuai PK/PP/PKB perusahaan (pemicu PHK Pensiun Pasal 56 PP 35/2021). '
             'Usia klaim BPJS JP mengikuti PP 45/2015 (59 tahun untuk 2025-2027).',
    )
    nusahr_umk_minimum = fields.Float(
        string='UMP / UMK Berlaku (Rp)',
        default=0.0,
        help='Batas bawah upah dasar pesangon sesuai Pasal 157 UU Cipta Kerja. '
             'Jika Upah Pokok + Tunjangan Tetap di bawah UMK ini, perhitungan pesangon memakai nilai UMK.',
    )

    @api.onchange('nusahr_company_scale')
    def _onchange_nusahr_company_scale(self):
        defaults = COMPANY_SCALE_BPJS_DEFAULTS.get(self.nusahr_company_scale or 'medium')
        if defaults:
            self.nusahr_bpjs_jht_active = defaults['jht']
            self.nusahr_bpjs_jp_active = defaults['jp']

    def _get_effective_bpjs_flags(self):
        """Kembalikan kepesertaan efektif JHT & JP sesuai aturan minimum Perpres 109/2013."""
        self.ensure_one()
        scale = self.nusahr_company_scale or 'medium'
        if scale in ('medium', 'large'):
            return {'jht': True, 'jp': True}
        if scale == 'small':
            return {'jht': True, 'jp': bool(self.nusahr_bpjs_jp_active)}
        return {
            'jht': bool(self.nusahr_bpjs_jht_active),
            'jp': bool(self.nusahr_bpjs_jp_active),
        }
