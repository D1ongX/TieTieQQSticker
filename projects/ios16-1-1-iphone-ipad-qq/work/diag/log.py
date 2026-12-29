from pathlib import Path
import json
s=Path('C:/Users/ARCHIVE_USER/Downloads/TieTieTrial-2026-12-29-043631.ips').read_text(encoding='utf-8-sig');m=json.loads(s.splitlines()[0]);print({k:m.get(k) for k in ['app_name','app_version','slice_uuid','os_version','build_version']});d=json.loads(s.split(chr(10),1)[1]);
for k in ('exception','termination','asi','faultingThread','lastExceptionBacktrace','vmRegionInfo','ktriageinfo'):print(k,str(d.get(k))[:1800]);
for i,t in enumerate(d.get('threads',[])):
 if t.get('triggered') or i==0:
  for x in t.get('frames',[])[:40]:print(d['usedImages'][x['imageIndex']].get('name'),hex(x['imageOffset']),x.get('symbol',''),x.get('symbolLocation'))
  print('state',t.get('threadState',{}).get('esr'))
