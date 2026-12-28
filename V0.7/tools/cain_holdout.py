import json,tempfile
from pathlib import Path
from genesis.cain_virtual import run,verify
rows=[]
for seed in [91811,29031,40817,117851,72737,90693]:
 for kind in ['broad','tall']:
  with tempfile.TemporaryDirectory() as d:
   r=run(Path(d)/'cain-profile.json',kind,seed,native_first=True)
   if r['status']=='verified':
    assert verify(r['receipt']) and r['receipt']['kind']==kind and r['receipt']['nearest']>=.12 and r['simulation_evaluations']<=3
   rows.append({'seed':seed,'goal':kind,'status':r['status'],'native_evaluations':r.get('native_evaluations'),'native_replays':r.get('native_replays'),'planner_used':r.get('planner_used',0),'simulation_evaluations':r.get('simulation_evaluations',0),'verification_replays':r.get('verification_replays',0)})
print(json.dumps({'scope':'Virtual morphology objective, native-first with explicitly extra bounded fallback; not equal total simulator budget nor superiority of optimizer.','cases':len(rows),'native_preserved':sum(x['status']=='native_preserved' for x in rows),'fallback_verified':sum(x['status']=='verified' for x in rows),'abstained':sum(x['status']=='abstained' for x in rows),'rows':rows},indent=2))
