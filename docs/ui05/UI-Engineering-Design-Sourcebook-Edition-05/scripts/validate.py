from pathlib import Path
import json,os,re
os.chdir(Path(__file__).resolve().parents[1])
files=[p for p in Path('.').rglob('*') if p.is_file() and p.parts[0] not in ['node_modules','.check','test-results','playwright-report','.git']]
for s in 'README.md AGENTS.md VALIDATION.md SOURCE_AUDIT.md MIGRATION_FROM_EDITION_04.md CHANGELOG.md TOKEN_EFFICIENCY_GUIDE.md EDITION_05_ARCHITECTURE.md resources/registry.json resources/registry-index.md resources/sources-and-licensing.md scripts/find.py scripts/build_indexes.py benchmarks/scorecard.md package-lock.json'.split():assert Path(s).is_file(),s
assert len(Path('AGENTS.md').read_text().splitlines())<=150
links=0
for p in files:
 assert p.stat().st_size>0,p
 if p.suffix=='.json':json.loads(p.read_text())
 if p.suffix!='.md':continue
 t=p.read_text()
 assert len(t.strip())>50 and not re.search(r'(?im)^\s*(TODO|TBD|FIXME)\b',t),p
 for x in re.findall(r'\]\(([^)]+)\)',t):
  if x.startswith(('http:','https:','#')):continue
  q=(p.parent/x.split('#')[0]).resolve()
  assert q.is_relative_to(Path.cwd()) and q.exists(),(p,x)
  links+=1
def load(f):return json.loads(Path(f).read_text())
r=load('resources/registry.json')
assert len(r)==len(set(x['id'] for x in r))==len(set(x['name'] for x in r))==len(set(x['evidence']['tarball'] for x in r))
for a in r:
 assert a.keys()==r[0].keys() and a['officialUrl'].startswith('https://') and a['description'] and (Path('resources')/a['note']).is_file(),a['id']
 if a['usageStatus'].startswith('Permissive'):assert a['license']==a['evidence']['packageMarker']==a['evidence']['repositoryMarker']
caps={a['id'] for a in load('resources/capabilities.json')}
assert len(caps)==103
for item in load('search.json'):assert Path(item[-1]).is_file(),item
for pattern,n,required in [('skills/*/SKILL.md',17,['description:','Field exercise','Implementation procedure','Common failure and repair','Acceptance criteria','Worked example','Apply and verify']),('recipes/B*.md',40,['Primary job','anti-pattern','Journey and component hierarchy','Desktop','Tablet','Mobile','Data requirements','Core domain','Motion and accessibility','Implementation','Acceptance edge cases'])]:
 group=list(Path('.').glob(pattern));assert len(group)==n
 for f in group:
  s=f.read_text()
  for k in required:assert k in s,(f,k)
  for line in re.findall('Historical capability IDs: ([^.]+)',s):assert set(line.replace(' (custom terms)','').split(';')[0].split(', '))<=caps,(f,line)
for pattern,n in [('patterns/*.html',25),('examples/*.html',5),('benchmarks/briefs/*.md',8),('benchmarks/case-studies/*.md',13),('resources/notes/*.md',len(r))]:
 assert len(list(Path('.').glob(pattern)))==n
print(len(files),'files,',links,'internal links,',len(r),'unique packages,',len({a['category'] for a in r}),'categories. Structural checks passed.')
