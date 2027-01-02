#!/usr/bin/env python3
"""
Sanity checks for India/mf.csv, run by update_mf.sh after a refresh.

Catches the problems a refresh has previously introduced:
  * garbled (mojibake) or footnoted amfi_fund_type / amfi_category values
  * type/category values outside known_amfi_taxonomy.json
  * duplicate scheme codes
  * a fund house in mf.csv that the Kuvera fund-house mapping doesn't know
    about (e.g. AMFI renaming "Zerodha Mutual Fund" to "Zerodha CASE Mutual
    Fund"), which would make Kuvera matching silently stop working

Usage: python validate_mf.py [path/to/mf.csv]
Exit status is 1 if any problem is found.
"""
import csv
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from helpers.amfi_taxonomy import find_unapproved_taxonomy_rows
from helpers.mf_kuvera import Kuvera

GARBLE_MARKERS = ('â', '�', '**')


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent.parent / 'mf.csv'
    problems = []

    with path.open(newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))

    garbled = [r['code'] for r in rows
               if any(m in (r['amfi_fund_type'] + r['amfi_category']) for m in GARBLE_MARKERS)]
    if garbled:
        problems.append(
            f"{len(garbled)} rows have garbled/footnoted amfi_fund_type or amfi_category "
            f"(e.g. codes {garbled[:5]}). Merge fix-amfi-childrens-fund-mojibake and re-run.")

    unapproved = find_unapproved_taxonomy_rows(str(path))
    if unapproved:
        values = collections.Counter((field, value) for _, field, value in unapproved)
        problems.append(
            f"{len(unapproved)} rows use values outside known_amfi_taxonomy.json: "
            f"{dict(values.most_common(10))}. Add an alias (amfi_taxonomy.py) or, if it is "
            f"a legitimate new AMFI value, approve it in known_amfi_taxonomy.json.")

    dupes = [c for c, n in collections.Counter(r['code'] for r in rows).items() if n > 1]
    if dupes:
        problems.append(f"{len(dupes)} duplicate scheme codes, e.g. {dupes[:5]}")

    known_houses = set(Kuvera.get_amfi_kuvera_fund_house_mapping().values())
    # Only houses with at least one active (no end_date) scheme matter; defunct
    # houses such as Essel or IL&FS have nothing on Kuvera to map to.
    unmapped = collections.Counter(r['fund_house'] for r in rows
                                   if r['fund_house'] and not r['end_date']
                                   and r['fund_house'] not in known_houses)
    if unmapped:
        problems.append(
            "fund houses in mf.csv with no entry in get_amfi_kuvera_fund_house_mapping() "
            f"(helpers/mf_kuvera.py): {dict(unmapped.most_common(15))}. If AMFI renamed a "
            "house, update the mapping value; if it is new, add its Kuvera key.")

    if problems:
        print(f"VALIDATION FAILED for {path}:")
        for p in problems:
            print(f"  - {p}")
        return 1
    print(f"Validation passed for {path} ({len(rows)} rows).")
    return 0


if __name__ == '__main__':
    sys.exit(main())
