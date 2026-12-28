# -*- coding: utf-8 -*-
from datetime import date
from unittest.mock import patch

from odoo.exceptions import UserError, ValidationError
from odoo.tests.common import TransactionCase

from ..models.hr_bpjs import (
    BPJS_JKN_PHK_MONTHS,
    BPJS_JKP_BENEFIT_RATE,
    BPJS_JKP_MAX_MONTHS,
    BPJS_JKP_MAX_WAGE,
    get_bpjs_jp_pension_age,
)
from ..models.res_company import COMPANY_SCALE_BPJS_DEFAULTS


class TestTermination(TransactionCase):

    def setUp(self):
        super().setUp()
        # Pastikan uji tidak terblokir masa trial 5 hari jika dijalankan pada DB lama
        trial_patcher = patch.object(
            self.env.registry['trial.mixin'], '_is_trial_active', return_value=True
        )
        trial_patcher.start()
        self.addCleanup(trial_patcher.stop)

        self.company = self.env.company
        self.company.write({
            'nusahr_company_scale': 'medium',
            'nusahr_bpjs_jht_active': True,
            'nusahr_bpjs_jp_active': True,
            'nusahr_bpjs_jkp_active': True,
            'nusahr_retirement_age': 59,
            'nusahr_umk_minimum': 0.0,
        })
        self.employee = self.env['hr.employee'].create({
            'name': 'Budi Pensiun',
            'nik': '3171010101660001',
            'npwp': '09.254.294.3-407.000',
            'ptkp_status': 'K/1',
            'birthday': date(1966, 12, 1),
            'join_date': date(2016, 1, 1),
            'is_wni': True,
            'bpjs_tk_months_24m': 24,
            'dplk_employer_balance': 0.0,
        })
        self.contract = self.env['hr.contract'].create({
            'name': 'Kontrak PKWTT Budi',
            'employee_id': self.employee.id,
            'company_id': self.company.id,
            'wage': 8_000_000,
            'x_tunjangan_tetap': 2_000_000,
            'date_start': date(2016, 1, 1),
            'state': 'open',
        })

    def _ensure_gl_setup(self):
        """Pastikan jurnal umum dan akun COA tersedia agar action_confirm selalu memposting GL."""
        company = self.company
        Journal = self.env['account.journal'].sudo()
        journal = Journal.search([
            ('type', '=', 'general'),
            ('company_id', '=', company.id),
        ], limit=1)
        if not journal:
            code = next(
                (c for c in ('PHK1', 'PHK2', 'PHK3', 'PHK4', 'PHK5')
                 if not Journal.search_count([('code', '=', c)])),
                'PHK9',
            )
            journal = Journal.create({
                'name': 'Jurnal Umum PHK Test',
                'code': code,
                'type': 'general',
                'company_id': company.id,
            })

        payslip_helper = self.env['hr.payslip']
        Account = self.env['account.account'].sudo()
        specs = [
            (['610006', '610001'], ['expense', 'expense_direct_cost'], '610006', 'Beban PHK / Pesangon', 'expense'),
            (['113002', '211011'], ['asset_receivable', 'asset_current', 'liability_current'], '113002', 'Piutang Karyawan', 'asset_current'),
            (['211011'], ['liability_current', 'liability_payable'], '211011', 'Hutang Penyelesaian Kerja', 'liability_current'),
            (['211007'], ['liability_current', 'liability_payable'], '211007', 'Hutang PPh 21', 'liability_current'),
        ]
        for preferred_codes, fallback_types, new_code, new_name, new_type in specs:
            acc = payslip_helper._find_account(company, preferred_codes, fallback_types)
            if not acc:
                vals = {
                    'name': new_name,
                    'code': new_code,
                    'account_type': new_type,
                }
                if 'company_ids' in Account._fields:
                    vals['company_ids'] = [(6, 0, [company.id])]
                else:
                    vals['company_id'] = company.id
                Account.create(vals)

        if 'work_contact_id' in self.employee._fields and not self.employee.work_contact_id:
            partner = self.env['res.partner'].sudo().create({
                'name': self.employee.name,
                'company_id': company.id,
            })
            self.employee.sudo().write({'work_contact_id': partner.id})
        return journal

    # ────────────────────────────────────────────────────────────────────────
    # (1) Pensiun Pasal 56 PP 35/2021: 1.75x UP + 1x UPMK + UPH + DPLK + UMK
    # ────────────────────────────────────────────────────────────────────────

    def test_01_pensiun_pasal56_up_upmk_uph_dplk(self):
        """Pensiun Pasal 56 PP 35/2021 (1.75x UP + 1x UPMK + UPH) & offset DPLK Pasal 58."""
        # Masa kerja: 2016-01-01 s/d 2025-12-31 = 10 tahun penuh (120 bulan)
        # UP (>=8 th): 9 bln x 1.75 x Rp 10jt = Rp 157.500.000
        # UPMK (9-<12 th): 4 bln x 1.0 x Rp 10jt = Rp 40.000.000
        # UPH (Ps. 40 ayat 4): (10jt / 21 x 6 hr) + ongkos pulang 1.5jt + lainnya 0.5jt = Rp 4.857.143
        # Offset DPLK (Ps. 58): mengurangi UP + UPMK saja -> 197.5jt - 50jt = 147.5jt; bruto = 147.5jt + 4.857.143
        expected_leave = round((10_000_000 / 21.0) * 6.0)
        expected_uph = expected_leave + 1_500_000 + 500_000
        expected_after_dplk = 157_500_000 + 40_000_000 - 50_000_000
        expected_gross = expected_after_dplk + expected_uph
        expected_pph21 = round(50_000_000 * 0.05 + (expected_gross - 100_000_000) * 0.15)

        term = self.env['hr.termination'].create({
            'employee_id': self.employee.id,
            'company_id': self.company.id,
            'contract_id': self.contract.id,
            'settlement_type': 'pensiun',
            'termination_reason': 'pensiun',
            'join_date': date(2016, 1, 1),
            'termination_date': date(2025, 12, 31),
            'wage_basic': 8_000_000,
            'wage_fixed_allowance': 2_000_000,
            'unused_leave_days': 6.0,
            'uph_leave_divisor': 21.0,
            'uph_return_cost': 1_500_000,
            'uph_other': 500_000,
            'dplk_offset_amount': 50_000_000,
        })
        self.assertEqual(term.legal_basis_label, 'Pasal 56 PP 35/2021')
        self.assertEqual(term.tenure_years, 10)
        self.assertEqual(term.tenure_months_rem, 0)
        self.assertEqual(term.tenure_total_months, 120)
        self.assertFalse(term.umk_floor_applied)
        self.assertAlmostEqual(term.wage_basis, 10_000_000)
        self.assertAlmostEqual(term.up_base_months, 9.0)
        self.assertAlmostEqual(term.up_multiplier, 1.75)
        self.assertAlmostEqual(term.up_auto, 157_500_000)
        self.assertAlmostEqual(term.up_used, 157_500_000)
        self.assertAlmostEqual(term.upmk_base_months, 4.0)
        self.assertAlmostEqual(term.upmk_multiplier, 1.0)
        self.assertAlmostEqual(term.upmk_auto, 40_000_000)
        self.assertAlmostEqual(term.upmk_used, 40_000_000)
        self.assertAlmostEqual(term.statutory_minimum_core, 197_500_000)
        self.assertAlmostEqual(term.uph_leave_amount, expected_leave)
        self.assertAlmostEqual(term.uph_auto, expected_uph)
        self.assertAlmostEqual(term.uph_used, expected_uph)
        self.assertAlmostEqual(term.employer_benefit_after_dplk, expected_after_dplk)
        self.assertAlmostEqual(term.gross_amount, expected_gross)
        self.assertAlmostEqual(term.pph21_amount, expected_pph21)
        self.assertAlmostEqual(term.net_amount, expected_gross - expected_pph21)

        # Offset DPLK yang melampaui UP + UPMK tidak boleh negatif; UPH tetap dibayar penuh
        term_dplk_exceed = self.env['hr.termination'].create({
            'employee_id': self.employee.id,
            'company_id': self.company.id,
            'settlement_type': 'pensiun',
            'termination_reason': 'pensiun',
            'join_date': date(2016, 1, 1),
            'termination_date': date(2025, 12, 31),
            'wage_basic': 8_000_000,
            'wage_fixed_allowance': 2_000_000,
            'unused_leave_days': 0.0,
            'uph_return_cost': 2_000_000,
            'dplk_offset_amount': 250_000_000,
        })
        self.assertAlmostEqual(term_dplk_exceed.employer_benefit_after_dplk, 0.0)
        self.assertAlmostEqual(term_dplk_exceed.uph_used, 2_000_000)
        self.assertAlmostEqual(term_dplk_exceed.gross_amount, 2_000_000)
        self.assertAlmostEqual(term_dplk_exceed.pph21_amount, 0.0)
        self.assertAlmostEqual(term_dplk_exceed.net_amount, 2_000_000)

    def test_02_umk_floor_pasal157(self):
        """Pasal 157 UU Cipta Kerja: upah di bawah UMK dinaikkan ke lantai UMK."""
        self.company.nusahr_umk_minimum = 5_200_000

        # Kasus 1: PHK < 1 tahun dengan upah di bawah UMK -> naik ke UMK
        term_phk = self.env['hr.termination'].create({
            'employee_id': self.employee.id,
            'company_id': self.company.id,
            'settlement_type': 'phk',
            'termination_reason': 'efisiensi_cegah_rugi',
            'join_date': date(2025, 1, 1),
            'termination_date': date(2025, 6, 30),  # 6 bulan (<1 th) -> UP = 1 bln
            'wage_basic': 3_500_000,
            'wage_fixed_allowance': 500_000,
        })
        self.assertTrue(term_phk.umk_floor_applied)
        self.assertAlmostEqual(term_phk.wage_basis, 5_200_000)
        self.assertAlmostEqual(term_phk.up_auto, 5_200_000)
        self.assertAlmostEqual(term_phk.upmk_auto, 0.0)

        # Kasus 2: Pensiun Pasal 56 dengan upah di bawah UMK -> UP, UPMK, dan UPH memakai lantai UMK
        # Masa kerja 2021-01-01 s/d 2025-12-31 = 5 th -> UP 6 bln x 1.75 = Rp 54.600.000; UPMK 2 bln = Rp 10.400.000
        term_pensiun_umk = self.env['hr.termination'].create({
            'employee_id': self.employee.id,
            'company_id': self.company.id,
            'settlement_type': 'pensiun',
            'termination_reason': 'pensiun',
            'join_date': date(2021, 1, 1),
            'termination_date': date(2025, 12, 31),
            'wage_basic': 3_800_000,
            'wage_fixed_allowance': 400_000,
            'unused_leave_days': 3.0,
        })
        expected_leave_umk = round((5_200_000 / 21.0) * 3.0)
        self.assertTrue(term_pensiun_umk.umk_floor_applied)
        self.assertAlmostEqual(term_pensiun_umk.wage_basis, 5_200_000)
        self.assertAlmostEqual(term_pensiun_umk.up_auto, 54_600_000)
        self.assertAlmostEqual(term_pensiun_umk.upmk_auto, 10_400_000)
        self.assertAlmostEqual(term_pensiun_umk.uph_leave_amount, expected_leave_umk)
        self.assertAlmostEqual(term_pensiun_umk.gross_amount, 54_600_000 + 10_400_000 + expected_leave_umk)

        # Kasus 3: Upah pokok + tunjangan tetap >= UMK -> tidak memakai lantai UMK
        term_above_umk = self.env['hr.termination'].create({
            'employee_id': self.employee.id,
            'company_id': self.company.id,
            'settlement_type': 'phk',
            'termination_reason': 'efisiensi_cegah_rugi',
            'join_date': date(2024, 1, 1),
            'termination_date': date(2025, 12, 31),
            'wage_basic': 6_000_000,
            'wage_fixed_allowance': 500_000,
        })
        self.assertFalse(term_above_umk.umk_floor_applied)
        self.assertAlmostEqual(term_above_umk.wage_basis, 6_500_000)

    # ────────────────────────────────────────────────────────────────────────
    # (2) Skala Usaha Kecil vs Menengah (Perpres 109/2013, Pasal 59, MK 168/2023)
    # ────────────────────────────────────────────────────────────────────────

    def test_03_company_scale_small_vs_medium(self):
        """Skala Usaha Kecil vs Menengah: JP opsional (Perpres 109/2013), Pasal 59, & MK 168/2023."""
        self.assertEqual(COMPANY_SCALE_BPJS_DEFAULTS['medium'], {'jht': True, 'jp': True})
        self.assertEqual(COMPANY_SCALE_BPJS_DEFAULTS['small'], {'jht': True, 'jp': False})

        # 1) Skala Menengah (PP 7/2021): Perpres 109/2013 mewajibkan JP meski flag dimatikan
        self.company.write({
            'nusahr_company_scale': 'medium',
            'nusahr_bpjs_jp_active': False,
        })
        self.assertEqual(self.company._get_effective_bpjs_flags(), {'jht': True, 'jp': True})
        payslip_med = self.env['hr.payslip'].create({
            'employee_id': self.employee.id,
            'contract_id': self.contract.id,
            'date_from': '2026-01-01',
            'date_to': '2026-01-31',
        })
        bpjs_med = self.env['hr.bpjs'].compute_for_payslip(
            payslip_med, {'IDN_BASIC': 8_000_000, 'IDN_TUNJ_TETAP': 2_000_000}
        )
        self.assertAlmostEqual(bpjs_med['IDN_BPJS_TK_JP_EMP'], 100_000.0)
        self.assertAlmostEqual(bpjs_med['IDN_BPJS_TK_JP_COMP'], 200_000.0)
        self.company.nusahr_bpjs_jp_active = True

        # 2) Skala Menengah — Putusan MK 168/2023: tolak di bawah minimum tanpa allow_below_minimum_settlement
        term_med = self.env['hr.termination'].create({
            'employee_id': self.employee.id,
            'company_id': self.company.id,
            'settlement_type': 'phk',
            'termination_reason': 'efisiensi_cegah_rugi',
            'calculation_mode': 'manual',
            'join_date': date(2020, 1, 1),
            'termination_date': date(2025, 12, 31),
            'wage_basic': 10_000_000,
            'up_manual': 10_000_000,
            'upmk_manual': 0.0,
        })
        self.assertEqual(term_med.company_scale, 'medium')
        self.assertAlmostEqual(term_med.statutory_minimum_core, 100_000_000)
        with self.assertRaises(ValidationError):
            term_med.action_confirm()
        self.assertEqual(term_med.state, 'draft')

        # Dengan Perjanjian Bersama tertulis (allow_below_minimum_settlement=True), diperbolehkan
        term_med.allow_below_minimum_settlement = True
        term_med.action_confirm()
        self.assertEqual(term_med.state, 'confirmed')

        # Di Menengah, offset DPLK Pasal 58 yang menutup kekurangan memenuhi batas minimum MK 168/2023
        term_med_dplk = self.env['hr.termination'].create({
            'employee_id': self.employee.id,
            'company_id': self.company.id,
            'settlement_type': 'phk',
            'termination_reason': 'efisiensi_cegah_rugi',
            'calculation_mode': 'manual',
            'join_date': date(2020, 1, 1),
            'termination_date': date(2025, 12, 31),
            'wage_basic': 10_000_000,
            'up_manual': 70_000_000,
            'dplk_offset_amount': 30_000_000,
            'allow_below_minimum_settlement': False,
        })
        term_med_dplk.action_confirm()
        self.assertEqual(term_med_dplk.state, 'confirmed')

        # 3) Skala Usaha Kecil (PP 7/2021 + Perpres 109/2013 + Pasal 59 PP 35/2021)
        self.company.nusahr_company_scale = 'small'
        self.company._onchange_nusahr_company_scale()
        self.assertTrue(self.company.nusahr_bpjs_jht_active)
        self.assertFalse(self.company.nusahr_bpjs_jp_active)
        self.assertEqual(self.company._get_effective_bpjs_flags(), {'jht': True, 'jp': False})

        payslip_small = self.env['hr.payslip'].create({
            'employee_id': self.employee.id,
            'contract_id': self.contract.id,
            'date_from': '2026-01-01',
            'date_to': '2026-01-31',
        })
        bpjs_small_no_jp = self.env['hr.bpjs'].compute_for_payslip(
            payslip_small, {'IDN_BASIC': 8_000_000, 'IDN_TUNJ_TETAP': 2_000_000}
        )
        self.assertEqual(bpjs_small_no_jp['IDN_BPJS_TK_JP_EMP'], 0.0)
        self.assertEqual(bpjs_small_no_jp['IDN_BPJS_TK_JP_COMP'], 0.0)
        self.assertAlmostEqual(bpjs_small_no_jp['IDN_BPJS_TK_JHT_EMP'], 200_000.0)
        self.assertAlmostEqual(bpjs_small_no_jp['IDN_BPJS_TK_JHT_COMP'], 370_000.0)

        # Bila Usaha Kecil memilih ikut JP secara opsional, JP dihitung kembali
        self.company.nusahr_bpjs_jp_active = True
        bpjs_small_opt_jp = self.env['hr.bpjs'].compute_for_payslip(
            payslip_small, {'IDN_BASIC': 8_000_000, 'IDN_TUNJ_TETAP': 2_000_000}
        )
        self.assertAlmostEqual(bpjs_small_opt_jp['IDN_BPJS_TK_JP_EMP'], 100_000.0)
        self.assertAlmostEqual(bpjs_small_opt_jp['IDN_BPJS_TK_JP_COMP'], 200_000.0)
        self.company.nusahr_bpjs_jp_active = False

        # Pasal 59 PP 35/2021: kesepakatan manual di bawah minimum nasional diperbolehkan di Small
        term_small = self.env['hr.termination'].create({
            'employee_id': self.employee.id,
            'company_id': self.company.id,
            'settlement_type': 'phk',
            'termination_reason': 'efisiensi_cegah_rugi',
            'calculation_mode': 'manual',
            'join_date': date(2020, 1, 1),
            'termination_date': date(2025, 12, 31),
            'wage_basic': 10_000_000,
            'up_manual': 15_000_000,
            'upmk_manual': 5_000_000,
            'allow_below_minimum_settlement': False,
        })
        self.assertEqual(term_small.company_scale, 'small')
        self.assertAlmostEqual(term_small.up_used, 15_000_000)
        self.assertAlmostEqual(term_small.upmk_used, 5_000_000)
        self.assertAlmostEqual(term_small.statutory_minimum_core, 100_000_000)
        self.assertFalse(term_small.bpjs_jp_claim_ready)
        self.assertIn('Opsional/nonaktif untuk skala Usaha Mikro/Kecil', term_small.bpjs_offboarding_note)
        term_small.action_confirm()
        self.assertEqual(term_small.state, 'confirmed')

    # ────────────────────────────────────────────────────────────────────────
    # (3) Kompensasi PKWT Pasal 15-16 & Pajak Non-Final TER
    # ────────────────────────────────────────────────────────────────────────

    def test_04_pkwt_pasal15_16_proportional_tka_and_ter(self):
        """Pasal 15-16 PP 35/2021: PKWT 6/12, <1 bln=0, TKA=0 (is_wni=False), & pajak non_final_ter."""
        emp_pkwt = self.env['hr.employee'].create({
            'name': 'Sari PKWT',
            'ptkp_status': 'TK/0',
            'is_wni': True,
        })

        # 1) Proporsional 6/12 & pajak non_final_ter (PMK 168/2023)
        # wage_basis 6jt + kompensasi 3jt = 9jt (TER A 1.75% = 157.500) dikurangi TER reguler 6jt (0.75% = 45.000)
        # Tambahan PPh 21 = Rp 112.500 (tarif efektif 3.75%)
        term_6m = self.env['hr.termination'].create({
            'employee_id': emp_pkwt.id,
            'company_id': self.company.id,
            'settlement_type': 'pkwt',
            'termination_reason': 'pkwt_selesai',
            'tax_scheme': 'non_final_ter',
            'join_date': date(2026, 1, 1),
            'termination_date': date(2026, 6, 30),  # tepat 6 bulan
            'wage_basic': 6_000_000,
        })
        self.assertEqual(term_6m.legal_basis_label, 'Pasal 15-16 PP 35/2021')
        self.assertEqual(term_6m.tenure_total_months, 6)
        self.assertAlmostEqual(term_6m.up_auto, 0.0)
        self.assertAlmostEqual(term_6m.upmk_auto, 0.0)
        self.assertAlmostEqual(term_6m.pkwt_auto, 3_000_000)
        self.assertAlmostEqual(term_6m.pkwt_used, 3_000_000)
        self.assertAlmostEqual(term_6m.gross_amount, 3_000_000)
        self.assertEqual(term_6m.tax_scheme, 'non_final_ter')
        self.assertAlmostEqual(term_6m.pph21_amount, 112_500)
        self.assertAlmostEqual(term_6m.pph21_effective_rate, 3.75, places=2)
        self.assertIn('TER Tidak Final Kat A (PMK 168/2023)', term_6m.pph21_detail)
        self.assertAlmostEqual(term_6m.net_amount, 2_887_500)

        # 2) Masa kerja < 1 bulan = kompensasi PKWT Rp 0
        term_short = self.env['hr.termination'].create({
            'employee_id': emp_pkwt.id,
            'company_id': self.company.id,
            'settlement_type': 'pkwt',
            'termination_reason': 'pkwt_selesai',
            'tax_scheme': 'non_final_ter',
            'join_date': date(2026, 6, 10),
            'termination_date': date(2026, 6, 25),
            'wage_basic': 6_000_000,
        })
        self.assertEqual(term_short.tenure_total_months, 0)
        self.assertEqual(term_short.pkwt_auto, 0.0)
        self.assertEqual(term_short.pkwt_used, 0.0)
        self.assertEqual(term_short.gross_amount, 0.0)
        self.assertEqual(term_short.pph21_amount, 0.0)

        # 3) PKWT dengan total bruto gabungan di lapisan TER 0% (<= Rp5.400.000 untuk TK/0)
        term_ter_zero = self.env['hr.termination'].create({
            'employee_id': emp_pkwt.id,
            'company_id': self.company.id,
            'settlement_type': 'pkwt',
            'termination_reason': 'pkwt_selesai',
            'tax_scheme': 'non_final_ter',
            'join_date': date(2026, 1, 1),
            'termination_date': date(2026, 6, 30),
            'wage_basic': 2_500_000,
        })
        self.assertAlmostEqual(term_ter_zero.pkwt_auto, 1_250_000)
        self.assertAlmostEqual(term_ter_zero.pph21_amount, 0.0)
        self.assertAlmostEqual(term_ter_zero.net_amount, 1_250_000)
        self.assertIn('TER Tidak Final Kat A', term_ter_zero.pph21_detail)

        # 4) TKA (is_wni=False) dikecualikan dari kompensasi PKWT (Pasal 15 ayat 5)
        emp_tka = self.env['hr.employee'].create({
            'name': 'John TKA',
            'ptkp_status': 'TK/0',
            'is_wni': False,
        })
        term_tka = self.env['hr.termination'].create({
            'employee_id': emp_tka.id,
            'company_id': self.company.id,
            'settlement_type': 'pkwt',
            'termination_reason': 'pkwt_selesai',
            'tax_scheme': 'non_final_ter',
            'join_date': date(2026, 1, 1),
            'termination_date': date(2026, 12, 31),
            'wage_basic': 12_000_000,
        })
        self.assertEqual(term_tka.tenure_total_months, 12)
        self.assertEqual(term_tka.pkwt_auto, 0.0)
        self.assertEqual(term_tka.pkwt_used, 0.0)
        self.assertEqual(term_tka.gross_amount, 0.0)
        self.assertEqual(term_tka.pph21_amount, 0.0)

    # ────────────────────────────────────────────────────────────────────────
    # (4) PPh 21 Final PP 68/2009: Pesangon Bertingkat + Akumulasi 2th + Pensiun/THT
    # ────────────────────────────────────────────────────────────────────────

    def test_05_pph21_final_brackets_cumulative_2yr_and_pension_tht(self):
        """PP 68/2009: pesangon bertingkat (0/5/15/25%), akumulasi 2 tahun, & pensiun/THT 0%/5%."""
        base_common = {
            'employee_id': self.employee.id,
            'company_id': self.company.id,
            'join_date': date(2020, 1, 1),
            'termination_date': date(2026, 3, 1),
            'calculation_mode': 'manual',
        }

        # 1) Pesangon bertingkat (PP 68/2009): 0% (<=50jt), 5% (>50-100jt), 15% (>100-500jt), 25% (>500jt)
        term_b0 = self.env['hr.termination'].create({
            **base_common,
            'settlement_type': 'phk',
            'termination_reason': 'resign',
            'wage_basic': 5_000_000,
            'uang_pisah_amount': 45_000_000,
            'prev_severance_2yr': 0.0,
            'tax_scheme': 'final_pesangon',
        })
        self.assertAlmostEqual(term_b0.pph21_amount, 0.0)
        self.assertAlmostEqual(term_b0.pph21_effective_rate, 0.0)

        term_b5 = self.env['hr.termination'].create({
            **base_common,
            'settlement_type': 'phk',
            'termination_reason': 'resign',
            'wage_basic': 5_000_000,
            'uang_pisah_amount': 75_000_000,
            'prev_severance_2yr': 0.0,
            'tax_scheme': 'final_pesangon',
        })
        self.assertAlmostEqual(term_b5.pph21_amount, 1_250_000)  # 25jt * 5%
        self.assertAlmostEqual(term_b5.pph21_effective_rate, 1.67, places=2)
        self.assertAlmostEqual(term_b5.net_amount, 73_750_000)

        term_b4 = self.env['hr.termination'].create({
            **base_common,
            'settlement_type': 'phk',
            'termination_reason': 'resign',
            'wage_basic': 5_000_000,
            'uang_pisah_amount': 600_000_000,
            'prev_severance_2yr': 0.0,
            'tax_scheme': 'final_pesangon',
        })
        # 50jt*0% + 50jt*5% (2.5jt) + 400jt*15% (60jt) + 100jt*25% (25jt) = 87.5jt
        self.assertAlmostEqual(term_b4.pph21_amount, 87_500_000)
        self.assertAlmostEqual(term_b4.pph21_effective_rate, 14.58, places=2)
        self.assertAlmostEqual(term_b4.net_amount, 512_500_000)

        # 2) Akumulasi 2 tahun kalender sebelumnya (prev_severance_2yr)
        # Tahap 1: Rp 40jt (0%), Tahap 2: Rp 30jt -> akumulasi 70jt => porsi >50jt (20jt) * 5% = Rp 1jt
        term_cum_50 = self.env['hr.termination'].create({
            **base_common,
            'settlement_type': 'phk',
            'termination_reason': 'resign',
            'wage_basic': 5_000_000,
            'uang_pisah_amount': 30_000_000,
            'prev_severance_2yr': 40_000_000,
            'tax_scheme': 'final_pesangon',
        })
        self.assertAlmostEqual(term_cum_50.pph21_amount, 1_000_000)
        self.assertAlmostEqual(term_cum_50.pph21_effective_rate, 3.33, places=2)
        self.assertIn('Akumulasi 2th sebelumnya', term_cum_50.pph21_detail)

        # Akumulasi menembus lapisan 100jt: prev 80jt (pajak 1.5jt) + sekarang 70jt -> kumulatif 150jt (pajak 10jt) => 8.5jt
        term_cum_100 = self.env['hr.termination'].create({
            **base_common,
            'settlement_type': 'phk',
            'termination_reason': 'resign',
            'wage_basic': 5_000_000,
            'uang_pisah_amount': 70_000_000,
            'prev_severance_2yr': 80_000_000,
            'tax_scheme': 'final_pesangon',
        })
        self.assertAlmostEqual(term_cum_100.pph21_amount, 8_500_000)
        self.assertAlmostEqual(term_cum_100.pph21_effective_rate, 12.14, places=2)
        self.assertAlmostEqual(term_cum_100.net_amount, 61_500_000)

        # 3) Pensiun / THT sekaligus 0% (<=50jt) & 5% (>50jt) — PP 68/2009
        term_tht_0 = self.env['hr.termination'].create({
            **base_common,
            'settlement_type': 'pensiun',
            'termination_reason': 'pensiun',
            'wage_basic': 5_000_000,
            'up_manual': 45_000_000,
            'allow_below_minimum_settlement': True,
            'tax_scheme': 'final_pensiun_tht',
        })
        self.assertAlmostEqual(term_tht_0.pph21_amount, 0.0)
        self.assertAlmostEqual(term_tht_0.pph21_effective_rate, 0.0)

        # Manfaat pensiun/THT Rp 90jt -> 50jt @ 0% + 40jt @ 5% = Rp 2.000.000
        term_tht_5 = self.env['hr.termination'].create({
            **base_common,
            'settlement_type': 'pensiun',
            'termination_reason': 'pensiun',
            'wage_basic': 5_000_000,
            'up_manual': 90_000_000,
            'allow_below_minimum_settlement': True,
            'tax_scheme': 'final_pensiun_tht',
        })
        self.assertAlmostEqual(term_tht_5.pph21_amount, 2_000_000)
        self.assertAlmostEqual(term_tht_5.pph21_effective_rate, 2.22, places=2)
        self.assertAlmostEqual(term_tht_5.net_amount, 88_000_000)
        self.assertIn('Manfaat Pensiun/THT (PP 68/2009)', term_tht_5.pph21_detail)

    # ────────────────────────────────────────────────────────────────────────
    # (5) BPJS JP Usia 59 (2026), JKP 60% PP 6/2025 (cap 5jt), & JKN 6 bln
    # ────────────────────────────────────────────────────────────────────────

    def test_06_bpjs_jp59_jkp_pp6_2025_and_jkn_6m(self):
        """BPJS JP usia 59 (2026), JKP 60% PP 6/2025 (cap Rp5jt), & JKN 6 bulan."""
        self.assertEqual(get_bpjs_jp_pension_age(date(2025, 6, 1)), 59)
        self.assertEqual(get_bpjs_jp_pension_age(date(2026, 6, 1)), 59)
        self.assertEqual(get_bpjs_jp_pension_age(date(2027, 12, 31)), 59)
        self.assertEqual(get_bpjs_jp_pension_age(date(2028, 6, 1)), 60)
        self.assertAlmostEqual(BPJS_JKP_BENEFIT_RATE, 0.60)
        self.assertEqual(BPJS_JKP_MAX_WAGE, 5_000_000)
        self.assertEqual(BPJS_JKP_MAX_MONTHS, 6)
        self.assertEqual(BPJS_JKN_PHK_MONTHS, 6)

        # 1) Pegawai usia 59 tahun pada 2026 -> siap klaim manfaat BPJS JP
        emp_59 = self.env['hr.employee'].create({
            'name': 'Hendra Usia 59',
            'birthday': date(1967, 5, 10),
            'join_date': date(2015, 1, 1),
            'is_wni': True,
            'bpjs_tk_months_24m': 24,
        })
        term_59 = self.env['hr.termination'].create({
            'employee_id': emp_59.id,
            'company_id': self.company.id,
            'settlement_type': 'pensiun',
            'termination_reason': 'pensiun',
            'join_date': date(2015, 1, 1),
            'termination_date': date(2026, 6, 30),
            'wage_basic': 8_000_000,
        })
        self.assertEqual(term_59.jp_pension_age, 59)
        self.assertEqual(term_59.employee_age_years, 59)
        self.assertTrue(term_59.bpjs_jp_claim_ready)
        self.assertFalse(term_59.jkp_eligible)
        self.assertFalse(term_59.jkn_6m_eligible)
        self.assertIn('siap klaim manfaat pensiun', term_59.bpjs_offboarding_note)

        # Usia 58 pada 2026 -> belum siap klaim BPJS JP
        emp_58 = self.env['hr.employee'].create({
            'name': 'Agus Usia 58',
            'birthday': date(1968, 6, 30),
            'join_date': date(2016, 1, 1),
            'is_wni': True,
            'bpjs_tk_months_24m': 24,
        })
        term_58 = self.env['hr.termination'].create({
            'employee_id': emp_58.id,
            'company_id': self.company.id,
            'settlement_type': 'phk',
            'termination_reason': 'efisiensi_rugi',
            'join_date': date(2016, 1, 1),
            'termination_date': date(2026, 6, 30),
            'wage_basic': 8_000_000,
        })
        self.assertEqual(term_58.employee_age_years, 58)
        self.assertEqual(term_58.jp_pension_age, 59)
        self.assertFalse(term_58.bpjs_jp_claim_ready)

        # 2) JKP 60% PP 6/2025 (cap Rp5jt -> Rp3jt/bln) & hak JKN 6 bulan pasca-PHK
        emp_young = self.env['hr.employee'].create({
            'name': 'Andi JKP',
            'birthday': date(1992, 5, 10),
            'join_date': date(2022, 1, 1),
            'is_wni': True,
            'bpjs_tk_months_24m': 18,
        })
        term_jkp = self.env['hr.termination'].create({
            'employee_id': emp_young.id,
            'company_id': self.company.id,
            'settlement_type': 'phk',
            'termination_reason': 'efisiensi_rugi',
            'join_date': date(2022, 1, 1),
            'termination_date': date(2026, 6, 30),
            'wage_basic': 9_000_000,
        })
        self.assertEqual(term_jkp.jp_pension_age, 59)
        self.assertEqual(term_jkp.employee_age_years, 34)
        self.assertFalse(term_jkp.bpjs_jp_claim_ready)
        self.assertTrue(term_jkp.jkp_eligible)
        self.assertAlmostEqual(term_jkp.jkp_monthly_benefit, 3_000_000)
        self.assertTrue(term_jkp.jkn_6m_eligible)
        self.assertIn('LAYAK KLAIM 60% upah = Rp 3,000,000/bln', term_jkp.bpjs_offboarding_note)
        self.assertIn('Berhak jaminan JKN 6 bulan tanpa iuran', term_jkp.bpjs_offboarding_note)

        # Upah di bawah cap Rp5jt -> JKP tetap 60% dari upah aktual (4jt x 60% = 2.4jt)
        term_jkp_below_cap = self.env['hr.termination'].create({
            'employee_id': emp_young.id,
            'company_id': self.company.id,
            'settlement_type': 'phk',
            'termination_reason': 'efisiensi_rugi',
            'join_date': date(2022, 1, 1),
            'termination_date': date(2026, 6, 30),
            'wage_basic': 4_000_000,
        })
        self.assertTrue(term_jkp_below_cap.jkp_eligible)
        self.assertAlmostEqual(term_jkp_below_cap.jkp_monthly_benefit, 2_400_000)

        # 3) Syarat tidak terpenuhi: resign (JKP & JKN False), iur < 12 bln, usia >= 54, TKA
        term_resign = self.env['hr.termination'].create({
            'employee_id': emp_young.id,
            'company_id': self.company.id,
            'settlement_type': 'phk',
            'termination_reason': 'resign',
            'join_date': date(2022, 1, 1),
            'termination_date': date(2026, 6, 30),
            'wage_basic': 9_000_000,
        })
        self.assertFalse(term_resign.jkp_eligible)
        self.assertAlmostEqual(term_resign.jkp_monthly_benefit, 0.0)
        self.assertFalse(term_resign.jkn_6m_eligible)
        self.assertIn('Tidak masuk skema jaminan PHK 6 bulan', term_resign.bpjs_offboarding_note)

        emp_low_contrib = self.env['hr.employee'].create({
            'name': 'Iwan Iur Kurang',
            'birthday': date(1993, 1, 10),
            'join_date': date(2025, 9, 1),
            'is_wni': True,
            'bpjs_tk_months_24m': 6,
        })
        term_low_contrib = self.env['hr.termination'].create({
            'employee_id': emp_low_contrib.id,
            'company_id': self.company.id,
            'settlement_type': 'phk',
            'termination_reason': 'efisiensi_rugi',
            'join_date': date(2025, 9, 1),
            'termination_date': date(2026, 6, 30),
            'wage_basic': 7_000_000,
        })
        self.assertFalse(term_low_contrib.jkp_eligible)
        self.assertAlmostEqual(term_low_contrib.jkp_monthly_benefit, 0.0)
        self.assertTrue(term_low_contrib.jkn_6m_eligible)

        emp_54 = self.env['hr.employee'].create({
            'name': 'Dedi Usia 54',
            'birthday': date(1972, 1, 1),
            'join_date': date(2015, 1, 1),
            'is_wni': True,
            'bpjs_tk_months_24m': 24,
        })
        term_age54 = self.env['hr.termination'].create({
            'employee_id': emp_54.id,
            'company_id': self.company.id,
            'settlement_type': 'phk',
            'termination_reason': 'efisiensi_rugi',
            'join_date': date(2015, 1, 1),
            'termination_date': date(2026, 6, 30),
            'wage_basic': 8_000_000,
        })
        self.assertEqual(term_age54.employee_age_years, 54)
        self.assertFalse(term_age54.jkp_eligible)
        self.assertAlmostEqual(term_age54.jkp_monthly_benefit, 0.0)

        emp_tka = self.env['hr.employee'].create({
            'name': 'Kevin TKA JKP',
            'birthday': date(1990, 1, 1),
            'join_date': date(2022, 1, 1),
            'is_wni': False,
            'bpjs_tk_months_24m': 24,
        })
        term_tka_jkp = self.env['hr.termination'].create({
            'employee_id': emp_tka.id,
            'company_id': self.company.id,
            'settlement_type': 'phk',
            'termination_reason': 'efisiensi_rugi',
            'join_date': date(2022, 1, 1),
            'termination_date': date(2026, 6, 30),
            'wage_basic': 9_000_000,
        })
        self.assertFalse(term_tka_jkp.jkp_eligible)
        self.assertAlmostEqual(term_tka_jkp.jkp_monthly_benefit, 0.0)

    # ────────────────────────────────────────────────────────────────────────
    # (6) Workflow: GL account.move seimbang, pelunasan hr.loan, tutup kontrak
    # ────────────────────────────────────────────────────────────────────────

    def test_07_workflow_gl_loan_and_contract_offboarding(self):
        """action_confirm posting GL seimbang, pelunasan hr.loan, & action_mark_paid tutup hr.contract."""
        self._ensure_gl_setup()

        # Guard: dokumen draft belum bisa ditandai dibayar
        term_draft_guard = self.env['hr.termination'].create({
            'employee_id': self.employee.id,
            'company_id': self.company.id,
            'settlement_type': 'phk',
            'termination_reason': 'efisiensi_cegah_rugi',
            'join_date': date(2020, 1, 1),
            'termination_date': date(2026, 1, 31),
            'wage_basic': 8_000_000,
        })
        with self.assertRaises(UserError):
            term_draft_guard.action_mark_paid()

        # Pinjaman karyawan aktif (3 x Rp 2.000.000 = Rp 6.000.000)
        loan = self.env['hr.loan'].create({
            'employee_id': self.employee.id,
            'company_id': self.company.id,
            'loan_type': 'installment',
            'loan_amount': 6_000_000,
            'installment_amount': 2_000_000,
            'installment_months': 3,
        })
        loan.action_approve()
        loan.action_start()
        self.assertEqual(loan.state, 'running')
        self.assertAlmostEqual(loan.remaining, 6_000_000)
        self.assertEqual(len(loan.loan_line_ids), 3)
        self.assertEqual(self.contract.state, 'open')
        self.assertFalse(self.employee.termination_date)

        # Dokumen PHK dengan potongan pelunasan pinjaman aktif & penutupan kontrak otomatis
        # Masa kerja 6 th 1 bln -> UP 7 bln (70jt) + UPMK 3 bln (30jt) = 100jt; PPh 21 Final = 2.5jt; Pinjaman = 6jt; Net = 91.5jt
        term = self.env['hr.termination'].create({
            'employee_id': self.employee.id,
            'company_id': self.company.id,
            'contract_id': self.contract.id,
            'settlement_type': 'phk',
            'termination_reason': 'efisiensi_cegah_rugi',
            'join_date': date(2020, 1, 1),
            'termination_date': date(2026, 1, 31),
            'wage_basic': 8_000_000,
            'wage_fixed_allowance': 2_000_000,
            'deduct_active_loan': True,
            'close_contract_on_paid': True,
            'auto_post_journal': True,
        })
        self.assertTrue(term.name.startswith('PHK'))
        self.assertEqual(term.state, 'draft')
        self.assertAlmostEqual(term.loan_remaining_auto, 6_000_000)
        self.assertAlmostEqual(term.loan_deduction, 6_000_000)
        self.assertAlmostEqual(term.gross_amount, 100_000_000)
        self.assertAlmostEqual(term.pph21_amount, 2_500_000)
        self.assertAlmostEqual(term.net_amount, 91_500_000)

        # 1) action_confirm -> state confirmed & jurnal GL account.move terposting seimbang
        term.action_confirm()
        self.assertEqual(term.state, 'confirmed')
        self.assertTrue(term.move_id, 'Jurnal GL account.move wajib terbentuk saat action_confirm')
        self.assertEqual(term.move_id.move_type, 'entry')
        self.assertEqual(term.move_id.state, 'posted')
        self.assertEqual(term.move_id.date, date(2026, 1, 31))

        debit_total = sum(term.move_id.line_ids.mapped('debit'))
        credit_total = sum(term.move_id.line_ids.mapped('credit'))
        self.assertAlmostEqual(debit_total, credit_total, places=2)
        self.assertAlmostEqual(debit_total, 100_000_000.0, places=2)
        self.assertAlmostEqual(credit_total, 100_000_000.0, places=2)
        self.assertEqual(len(term.move_id.line_ids), 4)

        credited_amounts = sorted(round(c, 2) for c in term.move_id.line_ids.mapped('credit') if c > 0)
        self.assertEqual(credited_amounts, [2_500_000.0, 6_000_000.0, 91_500_000.0])

        journal_action = term.action_open_journal()
        self.assertEqual(journal_action['res_model'], 'account.move')
        self.assertEqual(journal_action['res_id'], term.move_id.id)

        with self.assertRaises(UserError):
            term.action_confirm()

        # 2) action_mark_paid -> lunasi hr.loan, tutup hr.contract open, & isi employee.termination_date
        expected_net = term.net_amount
        term.action_mark_paid()
        self.assertEqual(term.state, 'paid')
        self.assertEqual(loan.state, 'done')
        self.assertAlmostEqual(loan.total_paid, 6_000_000.0, places=2)
        self.assertAlmostEqual(loan.remaining, 0.0, places=2)
        self.assertTrue(all(l.paid and l.paid_date == date(2026, 1, 31) for l in loan.loan_line_ids))
        self.assertAlmostEqual(term.net_amount, expected_net, places=2)
        self.assertEqual(self.contract.state, 'close')
        self.assertEqual(self.contract.date_end, date(2026, 1, 31))
        self.assertEqual(self.employee.termination_date, date(2026, 1, 31))

        with self.assertRaises(UserError):
            term.action_cancel()

    # ────────────────────────────────────────────────────────────────────────
    # Tambahan: Render QWeb HTML & PDF laporan PHK/Pensiun/PKWT
    # ────────────────────────────────────────────────────────────────────────

    def test_08_pdf_report_render(self):
        """Template QWeb laporan PHK/Pensiun/PKWT ter-render tanpa error dan berisi nominal."""
        term = self.env['hr.termination'].create({
            'employee_id': self.employee.id,
            'company_id': self.company.id,
            'contract_id': self.contract.id,
            'settlement_type': 'pensiun',
            'termination_reason': 'pensiun',
            'join_date': date(2016, 1, 1),
            'termination_date': date(2025, 12, 31),
            'wage_basic': 8_000_000,
            'wage_fixed_allowance': 2_000_000,
        })
        rendered_html, content_type_html = self.env['ir.actions.report']._render_qweb_html(
            'hr_payroll_indonesia.action_report_hr_termination', [term.id]
        )
        self.assertEqual(content_type_html, 'html')
        html_text = rendered_html.decode('utf-8')
        self.assertIn('RINCIAN PENYELESAIAN HUBUNGAN KERJA', html_text)
        self.assertIn('Budi Pensiun', html_text)
        self.assertIn('157,500,000', html_text)

        rendered_pdf, content_type_pdf = self.env['ir.actions.report']._render_qweb_pdf(
            'hr_payroll_indonesia.action_report_hr_termination', res_ids=[term.id]
        )
        self.assertIn(content_type_pdf, ('pdf', 'html'))
        if content_type_pdf == 'html':
            self.assertIn(b'RINCIAN PENYELESAIAN HUBUNGAN KERJA', rendered_pdf)
        else:
            self.assertTrue(rendered_pdf.startswith(b'%PDF'))
