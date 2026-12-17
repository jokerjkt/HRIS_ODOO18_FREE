# -*- coding: utf-8 -*-
from odoo.tests.common import TransactionCase


class TestPayslip(TransactionCase):

    def setUp(self):
        super().setUp()
        self.employee = self.env['hr.employee'].create({
            'name': 'Test Slip Gaji',
            'ptkp_status': 'TK/0',
            'bpjs_tk_jkk_class': 'II',
            'nik': '3171010101900001',
        })
        self.contract = self.env['hr.contract'].create({
            'name': 'Kontrak Gaji',
            'employee_id': self.employee.id,
            'wage': 10_000_000,
            'state': 'open',
        })

    def test_payslip_sequence_format(self):
        """Nomor slip gaji format GJ.MM.YYYY/DDD/NNN"""
        payslip = self.env['hr.payslip'].create({
            'employee_id': self.employee.id,
            'contract_id': self.contract.id,
            'date_from': '2026-03-01',
            'date_to': '2026-03-31',
        })
        self.assertTrue(payslip.name)
        self.assertIn('GJ.', payslip.name)

    def test_payslip_computation(self):
        """Payslip bisa dihitung dengan benar (BPJS + PPh 21 TER)"""
        payslip = self.env['hr.payslip'].create({
            'employee_id': self.employee.id,
            'contract_id': self.contract.id,
            'date_from': '2026-01-01',
            'date_to': '2026-01-31',
        })
        payslip.action_compute()
        self.assertEqual(payslip.state, 'computed')
        self.assertTrue(payslip.bpjs_ids)
        self.assertTrue(payslip.pph21_ids)
        self.assertGreater(payslip.pph21_amount, 0)
        self.assertGreater(payslip.net_wage, 0)

    def test_payslip_confirm_and_accounting_move(self):
        """Test draft -> computed -> done flow dan jurnal akuntansi seimbang"""
        payslip = self.env['hr.payslip'].create({
            'employee_id': self.employee.id,
            'contract_id': self.contract.id,
            'date_from': '2026-01-01',
            'date_to': '2026-01-31',
        })
        self.assertEqual(payslip.state, 'draft')
        payslip.action_compute()
        self.assertEqual(payslip.state, 'computed')
        payslip.action_confirm()
        self.assertEqual(payslip.state, 'done')
        if payslip.move_id:
            self.assertEqual(payslip.move_id.state, 'posted')
            debit = sum(payslip.move_id.line_ids.mapped('debit'))
            credit = sum(payslip.move_id.line_ids.mapped('credit'))
            self.assertAlmostEqual(debit, credit, places=2)
