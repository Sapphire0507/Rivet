from pathlib import Path
import json,os
os.chdir(Path(__file__).resolve().parents[1])
def load(s):return json.loads(Path(s).read_text())
def write(f,t):p=Path(f);p.parent.mkdir(exist_ok=True,parents=True);p.write_text(t+'\n')
rows=load('resources/registry.json')
search=[];idx=[]
for cat in sorted({a['category'] for a in rows}):
 items=sorted([a for a in rows if a['category']==cat],key=lambda a:a['name'])
 idx.append(f'- [{cat}](categories/{cat}.md) · {len(items)}')
 lines=[]
 for a in items:
  status='review' if a['usageStatus'].startswith('Reference') else 'candidate'
  lines.append(f"- [{a['name']}](../{a['note']}) · {a['version']} · {status} · {a['description'][:105]}")
  search.append([a['id'],a['name'],cat,status,a['description'][:120],'resources/'+a['note']])
 write('resources/categories/'+cat+'.md','# '+cat.title()+'\n\n'+'\n'.join(lines))
write('resources/registry-index.md','# Package routes\n\n[Evidence rules](sources-and-licensing.md) · [Reference sites](standards.md) · [Case studies](../benchmarks/README.md)\n\n'+'\n'.join(idx))
for a in load('resources/capabilities.json'):search.append([a['id'],a['name'],a['library'],a['category'],'historical','resources/capabilities.json'])
for folder,pattern in [('recipes','B*.md'),('skills','*/SKILL.md')]:
 lines=[]
 for f in sorted(Path(folder).glob(pattern)):
  title=next(x[2:] for x in f.read_text().splitlines() if x.startswith('# '))
  lines.append(f'- [{title}]({f.relative_to(folder)})');search.append([folder,title,str(f)])
 write(folder+'/index.md','# '+folder.title()+'\n\n'+'\n'.join(lines))
for d in ['patterns','examples','templates','guides']:
 for f in sorted(Path(d).glob('*')):
  if f.is_file() and f.name!='index.md':search.append([d,f.stem,str(f)])
write('search.json',json.dumps(search,ensure_ascii=False,indent=1))
