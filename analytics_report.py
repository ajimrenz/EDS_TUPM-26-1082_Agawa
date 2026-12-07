from pathlib import Path
import sqlite3

p = Path(__file__).resolve().parent / 'instance' / 'analytics.sqlite3'
if not p.exists():
    print('No optional page counts recorded.')
else:
    with sqlite3.connect(p) as conn:
        for day, page, views in conn.execute('SELECT day,page,views FROM page_counts ORDER BY day DESC,page'):
            print(f'{day}  {page:12} {views}')
