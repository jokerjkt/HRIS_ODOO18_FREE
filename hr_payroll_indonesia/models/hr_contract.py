# -*- coding: utf-8 -*-
"""
Contract / Version Extension
==========================
Extend hr.version (pengganti hr.contract di Odoo 19+) untuk field tunjangan Indonesia,
dan ekspos juga pada hr.employee melalui mekanisme delegasi _inherits.
"""
from odoo import models, fields


class HrVersion(models.Model):
    _inherit = 'hr.version'

    x_tunjangan_tetap = fields.Float(
        string='Tunjangan Tetap (Rp)',
        help='Tunjangan tetap bulanan yang menjadi komponen upah dasar BPJS',
    )
    x_tunjangan_tidak_tetap = fields.Float(
        string='Tunjangan Tidak Tetap (Rp)',
        help='Tunjangan tidak tetap/bulanan',
    )


class HrEmployeeContractFields(models.Model):
    _inherit = 'hr.employee'

    x_tunjangan_tetap = fields.Float(
        related='version_id.x_tunjangan_tetap',
        inherited=True,
        readonly=False,
        groups='hr.group_hr_manager',
    )
    x_tunjangan_tidak_tetap = fields.Float(
        related='version_id.x_tunjangan_tidak_tetap',
        inherited=True,
        readonly=False,
        groups='hr.group_hr_manager',
    )
