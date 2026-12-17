# -*- coding: utf-8 -*-
import io
import csv
from odoo.tests.common import TransactionCase
from ..models.hr_attendance_connector_csv import (
    COLUMN_MAPS,
    STATUS_IN,
    STATUS_OUT,
    VERIFY_MAP,
)


class TestCsvParser(TransactionCase):

    def setUp(self):
        super().setUp()
        self.connector = self.env['hr.attendance.connector.csv']

    def _make_csv_text(self, rows):
        buf = io.StringIO()
        writer = csv.writer(buf)
        for row in rows:
            writer.writerow(row)
        return buf.getvalue()

    def test_auto_detect_zkteco(self):
        """Parse ZKTeco/generic CSV format via parse_file"""
        csv_text = self._make_csv_text([
            ['PIN', 'Date Time', 'Status', 'Verify'],
            ['1001', '2026-01-15 08:30:00', 'IN', 'fingerprint'],
        ])
        records = self.connector.parse_file(csv_text, 'zkteco.csv')
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]['employee_pin'], '1001')
        self.assertEqual(records[0]['punch_type'], '0')

    def test_auto_detect_generic(self):
        """Auto-detect generic Employee ID & DateTime columns"""
        csv_text = self._make_csv_text([
            ['Employee ID', 'Datetime', 'Status'],
            ['1001', '2026-01-15 08:30', 'IN'],
        ])
        records = self.connector.parse_file(csv_text, 'generic.csv')
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]['employee_pin'], '1001')

    def test_parse_csv_records(self):
        """Parse multiple IN/OUT CSV records"""
        csv_text = self._make_csv_text([
            ['User ID', 'Timestamp', 'Status'],
            ['1001', '2026-01-15 08:30:00', 'IN'],
            ['1001', '2026-01-15 17:00:00', 'OUT'],
            ['1002', '2026-01-15 08:45:00', 'IN'],
        ])
        records = self.connector.parse_file(csv_text, 'multi.csv')
        self.assertEqual(len(records), 3)
        self.assertEqual(records[0]['employee_pin'], '1001')
        self.assertEqual(records[0]['punch_type'], '0')
        self.assertEqual(records[1]['punch_type'], '1')

    def test_parse_status_mapping(self):
        """Status IN/OUT mapping"""
        self.assertIn('in', STATUS_IN)
        self.assertIn('check in', STATUS_IN)
        self.assertIn('out', STATUS_OUT)
        self.assertIn('check out', STATUS_OUT)
        self.assertIn('user_id', COLUMN_MAPS)

    def test_verify_mode_mapping(self):
        """Verify mode mapping"""
        self.assertIn('fingerprint', VERIFY_MAP)
        self.assertEqual(VERIFY_MAP['password'], '0')
