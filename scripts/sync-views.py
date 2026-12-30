"""Refresh camera measurements without touching hand-edited Blender files."""
import json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'blender'))
from collection_v3 import VIEWS
for k in sys.argv[1:] or VIEWS:
    assert k in VIEWS
    path=root/'characters'/k/'character.manifest.json'
    data=json.loads(path.read_text(encoding='utf8'))
    if data['stage']['framing']!=VIEWS[k]:
        data['stage']['framing']=VIEWS[k]
        path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
        print(k,VIEWS[k])
