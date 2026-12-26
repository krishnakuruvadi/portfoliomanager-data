import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from update_share import in_csv_list, check_matching_symbols


def item(bse_id='', nse='', old_bse='', old_nse=''):
    return {'bse_security_id': bse_id, 'nse_symbol': nse,
            'old_bse_security_id': old_bse, 'old_nse_symbol': old_nse}


class TestInCsvList(unittest.TestCase):
    def test_exact_entry_matches(self):
        self.assertTrue(in_csv_list('CAMS', 'CAMS'))
        self.assertTrue(in_csv_list('B', 'A,B,C'))
        self.assertTrue(in_csv_list('B', 'A, B ,C'))

    def test_substring_does_not_match(self):
        self.assertFalse(in_csv_list('CAMS', 'CAMSONBIO'))
        self.assertFalse(in_csv_list('IDEA', 'IDEAL,XIDEA'))

    def test_empty_value_never_matches(self):
        self.assertFalse(in_csv_list('', ''))
        self.assertFalse(in_csv_list('', 'A,B'))


class TestCheckMatchingSymbols(unittest.TestCase):
    def test_matches_old_bse_id_exactly(self):
        orig = {'INE1': item(bse_id='NEW', old_bse='OLD1,OLD2')}
        self.assertEqual(check_matching_symbols(orig, item(bse_id='OLD2'))[0], 'INE1')

    def test_no_match_on_substring_of_old_bse_id(self):
        orig = {'INE1': item(bse_id='CAMSONBIO2', old_bse='CAMSONBIO')}
        self.assertEqual(check_matching_symbols(orig, item(bse_id='CAMS'))[0], None)

    def test_no_match_on_substring_of_old_nse_symbol(self):
        orig = {'INE1': item(nse='X', old_nse='IDEAL')}
        self.assertEqual(check_matching_symbols(orig, item(nse='IDEA'))[0], None)

    def test_matches_old_nse_symbol_exactly(self):
        orig = {'INE1': item(nse='X', old_nse='A,IDEA')}
        self.assertEqual(check_matching_symbols(orig, item(nse='IDEA'))[0], 'INE1')


if __name__ == '__main__':
    unittest.main()
