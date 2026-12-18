"""Optional external check. Runs only on explicit invocation. Sends public URLs without project content."""
import json,concurrent.futures,urllib.request
from pathlib import Path
def check(row):
 try:
  with urllib.request.urlopen(row['url'],timeout=15) as r:return [row['url'],r.status]
 except Exception as e:return [row['url'],str(e)]
with concurrent.futures.ThreadPoolExecutor(4) as pool:
 print(json.dumps(list(pool.map(check,json.loads((Path(__file__).resolve().parents[1]/'resources/endpoint-checks.json').read_text()))),indent=2))
