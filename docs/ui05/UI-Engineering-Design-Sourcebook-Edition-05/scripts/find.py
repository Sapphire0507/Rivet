from pathlib import Path
import json,sys
root=Path(__file__).resolve().parents[1]
args=sys.argv[1:]
if not args:sys.exit('Supply keywords or an ID')
for item in json.loads((root/'search.json').read_text()):
 if all(term.casefold() in ' '.join(item).casefold() for term in args):print(' · '.join(item))
