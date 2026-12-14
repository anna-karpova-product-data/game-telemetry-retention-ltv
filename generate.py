import argparse
import random
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
ROOT = Path(__file__).resolve().parent

def generate(path: str, seed: int = 42) -> None:
    if Path(path).exists():
        raise FileExistsError('Database exists; remove it explicitly before regenerating')
    rng = random.Random(seed)
    with sqlite3.connect(path) as con:
        con.executescript((ROOT / 'sql/schema.sql').read_text())
        for i in range(300):
            player = f'p{i:04d}'
            registered = datetime(2026,1,1,tzinfo=timezone.utc)+timedelta(days=rng.randrange(120),hours=rng.randrange(24))
            def stamp(d): return d.strftime('%Y-%m-%dT%H:%M:%SZ')
            con.execute('INSERT INTO players VALUES (?,?)',(player,stamp(registered)))
            for day in range(31):
                if day and rng.random()>0.48*0.94**day: continue
                t=registered+timedelta(days=day,minutes=5)
                match=f'm{i}-{day}'
                opponent=rng.choice(['human','bot'])
                for suffix,kind,offset in [('s','session_start',0),('a','match_start',1),('b','match_end',9)]:
                    con.execute('INSERT INTO events VALUES (?,?,?,?,?,?)',(match+suffix,player,stamp(t+timedelta(minutes=offset)),kind,None if suffix=='s' else match,None if suffix=='s' else opponent))
                if rng.random()<0.08:
                    amount=rng.choice([199,499,999]); tid=f't{i}-{day}'
                    con.execute('INSERT INTO transactions VALUES (?,?,?,?,?,?)',(tid,player,stamp(t+timedelta(minutes=10)),'purchase',amount,None))
                    if rng.random()<0.1:
                        con.execute('INSERT INTO transactions VALUES (?,?,?,?,?,?)',(tid+'r',player,stamp(t+timedelta(hours=1)),'refund',-amount,tid))
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--database',required=True); p.add_argument('--seed',type=int,default=42); a=p.parse_args(); generate(a.database,a.seed)
