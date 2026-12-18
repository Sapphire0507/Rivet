"""Use python3 scripts/score.py review.json. Input is an array of evidence rows."""
import json,sys
from pathlib import Path
from statistics import mean
rubric=(Path(__file__).resolve().parents[1]/'benchmarks/scorecard.md').read_text()
keys=[l.split('|')[1].strip() for l in rubric.splitlines() if l.startswith('| ')][1:]
rows=json.load(open(sys.argv[1]))
assert len(rows)==len(keys) and {r['dimension'] for r in rows}==set(keys)
scores=[]
for r in rows:
 v=r['score']
 if v=='UNSEEN':sys.exit('Incomplete evidence')
 assert r['observation'].strip()
 if v=='N/A':continue
 assert r['evidence'].strip() and type(v)==int and 0<=v<=5
 scores.append(v)
if not scores:sys.exit('No rated dimensions')
print('Visual mean',round(mean(scores),2),'of 5 across',len(scores),'dimensions. No release verdict.')
