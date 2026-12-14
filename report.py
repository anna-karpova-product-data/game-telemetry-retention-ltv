import argparse
import csv
import sqlite3
import sys
from datetime import date
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def report(database: str, as_of: str) -> None:
    date.fromisoformat(as_of)
    with sqlite3.connect(f'file:{Path(database).resolve()}?mode=ro',uri=True) as con:
        issues=con.execute((ROOT/'sql/quality.sql').read_text()).fetchall()
        if issues: raise ValueError(f'Data quality issues: {issues[:10]}')
        cursor=con.execute((ROOT/'sql/cohorts.sql').read_text(),{'as_of':as_of})
        writer=csv.writer(sys.stdout); writer.writerow([c[0] for c in cursor.description]); writer.writerows(cursor)
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--database',required=True); p.add_argument('--as-of',required=True); a=p.parse_args(); report(a.database,a.as_of)
