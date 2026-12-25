# -*- coding: utf-8 -*-
from datetime import date, timedelta

from odoo.exceptions import UserError, ValidationError
from odoo.tests.common import TransactionCase

from ..models.hr_bpjs import get_bpjs_jp_pension_age


class TestTermination(TransactionCase):

    def setUp(self):
        super().setUp()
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
            'nik': '3171010101670001',
            'npwp': '09.254.294.3-407.000',
            'ptkp_status': 'K/1',
            'birthday': date(1967, 1, 15),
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

    def test_01_pensiun_pasal56_and_dplk_offset(self):
        """Pensiun Pasal 56 (1.75x UP + 1x UPMK + UPH) & offset DPLK Pasal 58."""
        # Masa kerja: 2016-01-01 s/d 2025-12-31 = 10 tahun penuh
        # UP (>=8 th): 9 bln x 1.75 = 15.75 x Rp 10jt = Rp 157.500.000
        # UPMK (9-<12 th): 4 bln x 1 = 4 x Rp 10jt = Rp 40.000.000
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
            'unused_leave_days': 0.0,
            'dplk_offset_amount': 50_000_000,
        })
        self.assertEqual(term.tenure_years, 10)
        self.assertAlmostEqual(term.wage_basis, 10_000_000)
        self.assertAlmostEqual(term.up_auto, 157_500_000)
        self.assertAlmostEqual(term.upmk_auto, 40_000_000)
        # (157.5jt + 40jt) - 50jt DPLK = 147.5jt
        self.assertAlmostEqual(term.employer_benefit_after_dplk, 147_500_000)
        self.assertAlmostEqual(term.gross_amount, 147_500_000)
        # PPh 21 Final Pesangon atas 147.5jt:
        # 0-50jt: 0 | 50-100jt (50jt * 5%): 2.5jt | 100-147.5jt (47.5jt * 15%): 7.125jt = 9.625jt
        self.assertAlmostEqual(term.pph21_amount, 9_625_000)
        self.assertAlmostEqual(term.net_amount, 137_875_000)

    def test_02_umk_floor_pasal157(self):
        """Pasal 157 UU Cipta Kerja: upah di bawah UMK dinaikkan ke lantai UMK."""
        self.company.nusahr_umk_minimum = 5_200_000
        term = self.env['hr.termination'].create({
            'employee_id': self.employee.id,
            'company_id': self.company.id,
            'settlement_type': 'phk',
            'termination_reason': 'efisiensi_cegah_rugi',
            'join_date': date(2025, 1, 1),
            'termination_date': date(2025, 6, 30),  # < 1 th -> UP = 1 bln
            'wage_basic': 3_500_000,
            'wage_fixed_allowance': 500_000,
        })
        self.assertTrue(term.umk_floor_applied)
        self.assertAlmostEqual(term.wage_basis, 5_200_000)
        self.assertAlmostEqual(term.up_auto, 5_200_000)

    def test_03_company_scale_small_vs_medium_and_bpjs_jp(self):
        """Skala Kecil: JP opsional & kesepakatan Pasal 59; Menengah: wajib MK 168/2023."""
        # 1) Skala Menengah: manual di bawah batas minimum wajib ditolak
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
        })
        with self.assertRaises(ValidationError):
            term_med.action_confirm()

        # Jika ada Perjanjian Bersama tertulis, diperbolehkan
        term_med.allow_below_minimum_settlement = True
        term_med.action_confirm()
        self.assertEqual(term_med.state, 'confirmed')

        # 2) Skala Usaha Kecil (PP 7/2021 + Pasal 59 PP 35/2021 + Perpres 109/2013)
        self.company.write({
            'nusahr_company_scale': 'small',
            'nusahr_bpjs_jp_active': False,
        })
        payslip = self.env['hr.payslip'].create({
            'employee_id': self.employee.id,
            'contract_id': self.contract.id,
            'date_from': '2026-01-01',
            'date_to': '2026-01-31',
        })
        bpjs_vals = self.env['hr.bpjs'].compute_for_payslip(
            payslip, {'IDN_BASIC': 8_000_000, 'IDN_TUNJ_TETAP': 2_000_000}
        )
        self.assertEqual(bpjs_vals['IDN_BPJS_TK_JP_EMP'], 0.0)
        self.assertEqual(bpjs_vals['IDN_BPJS_TK_JP_COMP'], 0.0)
        self.assertGreater(bpjs_vals['IDN_BPJS_TK_JHT_EMP'], 0.0)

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
        })
        term_small.action_confirm()
        self.assertEqual(term_small.state, 'confirmed')

    def test_04_pkwt_compensation_and_tka_rule(self):
        """Pasal 15-16 PP 35/2021: PKWT proporsional 6/12, <1 bln=0, TKA=0, pajak TER."""
        emp_pkwt = self.env['hr.employee'].create({
            'name': 'Sari PKWT',
            'ptkp_status': 'TK/0',
            'is_wni': True,
        })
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
        self.assertEqual(term_6m.tenure_total_months, 6)
        self.assertAlmostEqual(term_6m.pkwt_auto, 3_000_000)

        # < 1 bulan tidak dapat kompensasi PKWT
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
        self.assertEqual(term_short.pkwt_auto, 0.0)

        # TKA dikecualikan dari kompensasi PKWT (Pasal 15 ayat 5)
        emp_pkwt.is_wni = False
        term_tka = self.env['hr.termination'].create({
            'employee_id': emp_pkwt.id,
            'company_id': self.company.id,
            'settlement_type': 'pkwt',
            'termination_reason': 'pkwt_selesai',
            'join_date': date(2026, 1, 1),
            'termination_date': date(2026, 12, 31),
            'wage_basic': 12_000_000,
        })
        self.assertEqual(term_tka.pkwt_auto, 0.0)

    def test_05_pph21_final_2yr_cumulative_and_pension_tht(self):
        """PP 68/2009: akumulasi 2 tahun kalender pesangon & tarif 0%/5% pensiun THT."""
        # Tahap 1: Rp 40jt (0%), lalu Tahap 2: Rp 30jt -> akumulasi 70jt => porsi >50jt (20jt) * 5% = 1jt
        term_stage2 = self.env['hr.termination'].create({
            'employee_id': self.employee.id,
            'company_id': self.company.id,
            'settlement_type': 'phk',
            'termination_reason': 'resign',
            'calculation_mode': 'manual',
            'join_date': date(2020, 1, 1),
            'termination_date': date(2026, 3, 1),
            'wage_basic': 5_000_000,
            'uang_pisah_amount': 30_000_000,
            'prev_severance_2yr': 40_000_000,
            'tax_scheme': 'final_pesangon',
        })
        self.assertAlmostEqual(term_stage2.pph21_amount, 1_000_000)

        # Manfaat pensiun/THT sekaligus Rp 90jt -> 50jt @ 0% + 40jt @ 5% = Rp 2.000.000
        term_tht = self.env['hr.termination'].create({
            'employee_id': self.employee.id,
            'company_id': self.company.id,
            'settlement_type': 'pensiun',
            'termination_reason': 'pensiun',
            'calculation_mode': 'manual',
            'join_date': date(2020, 1, 1),
            'termination_date': date(2026, 3, 1),
            'wage_basic': 5_000_000,
            'up_manual': 90_000_000,
            'allow_below_minimum_settlement': True,
            'tax_scheme': 'final_pensiun_tht',
        })
        self.assertAlmostEqual(term_tht.pph21_amount, 2_000_000)

    def test_06_bpjs_jp59_jkp_pp6_2025_and_jkn_6m(self):
        """PP 45/2015 usia JP 59 (2026), JKP 60% cap 5jt (PP 6/2025), & JKN 6 bln."""
        self.assertEqual(get_bpjs_jp_pension_age(date(2026, 6, 1)), 59)
        self.assertEqual(get_bpjs_jp_pension_age(date(2028, 6, 1)), 60)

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
        self.assertFalse(term_jkp.bpjs_jp_claim_ready)
        self.assertTrue(term_jkp.jkp_eligible)
        self.assertAlmostEqual(term_jkp.jkp_monthly_benefit, 3_000_000)
        self.assertTrue(term_jkp.jkn_6m_eligible)

    def test_07_workflow_gl_loan_and_contract_offboarding(self):
        """Konfirmasi posting GL seimbang; Paid lunasi hr.loan & tutup hr.contract."""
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
        })
        self.assertAlmostEqual(term.loan_remaining_auto, 6_000_000)
        self.assertAlmostEqual(term.loan_deduction, 6_000_000)

        term.action_confirm()
        self.assertEqual(term.state, 'confirmed')
        if term.move_id:
            self.assertEqual(term.move_id.state, 'posted')
            debit = sum(term.move_id.line_ids.mapped('debit'))
            credit = sum(term.move_id.line_ids.mapped('credit'))
            self.assertAlmostEqual(debit, credit, places=2)

        expected_net = term.net_amount
        term.action_mark_paid()
        self.assertEqual(term.state, 'paid')
        self.assertEqual(loan.state, 'done')
        self.assertAlmostEqual(loan.remaining, 0.0)
        self.assertAlmostEqual(term.net_amount, expected_net)
        self.assertEqual(self.contract.state, 'close')
        self.assertEqual(self.employee.termination_date, date(2026, 1, 31))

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
        rendered, content_type = self.env['ir.actions.report']._render_qweb_pdf(
            'hr_payroll_indonesia.action_report_hr_termination', res_ids=[term.id]
        )
        self.assertIn(content_type, ('pdf', 'html'))
        if content_type == 'html':
            self.assertIn(b'RINCIAN PENYELESAIAN HUBUNGAN KERJA', rendered)
            self.assertIn(b'Budi Pensiun', rendered)
        else:
            self.assertTrue(rendered.startswith(b'%PDF'))
