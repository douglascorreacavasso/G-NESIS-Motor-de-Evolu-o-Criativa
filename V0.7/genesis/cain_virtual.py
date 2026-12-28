'''Purely virtual soft-shape animation, using the actual V0.7 simulator. No hardware export.'''
from __future__ import annotations
import argparse, hashlib, itertools, json, math, os, subprocess
from pathlib import Path
import numpy as np
from .physics import simulate,evolve,DIM
SCHEMA='genesis.cain-virtual-shape/1'
BRIDGE=Path(__file__).resolve().parent/'cain'/'bridge.cjs'
CELLS=list(itertools.product(range(1,4),repeat=4))
CLASSES=('wave-1','wave-2','wave-3')
STEPS=160
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def bridge(x):
 r=subprocess.run(['node',str(BRIDGE)],input=json.dumps(x,allow_nan=False),text=True,capture_output=True,timeout=15,check=True,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
 return json.loads(r.stdout)
def goal(kind,seed):
 if kind not in ('broad','tall','random') or type(seed) is not int or not 0<=seed<=10**9:raise ValueError('Objective or seed')
 return ('broad' if seed%2 else 'tall') if kind=='random' else kind
def genome(cell):
 if not isinstance(cell,(list,tuple)) or len(cell)!=4 or not all(type(x) is int and 1<=x<=3 for x in cell):raise ValueError('Cell')
 w,h,a,b=cell; amplitudes=[[.10]*6,[.16,-.16,.16,-.16,.16,-.16],[.22,.08,-.16,.22,.08,-.16]][a-1]; phases=[[0,.25,.5,.75,0,.25],[-.5,0,.5,0,-.5,0],[.75,-.75,.25,-.25,.5,-.5]][b-1]
 return amplitudes+phases+[[-.8,0,.8][w-1],[-.8,0,.8][h-1]]
def shape_ok(g,kind):
 ratio=2*(.30+.10*g[12])/(.45+.15*g[13])
 return ratio>=1.6 if kind=='broad' else ratio<=1.1
def measure(g,kind):
 if len(g)!=DIM or not np.isfinite(g).all() or (abs(np.array(g))>1).any():raise ValueError('Genome')
 r=simulate([g],'numpy',steps=STEPS,trace=True);a=np.asarray(r['frames'],dtype=float)
 if a.shape!=(16,4,2) or not np.isfinite(a).all():raise ValueError('Trace')
 ratio=float(np.ptp(a[0,:,0])/np.ptp(a[0,:,1]));expected=2*(.30+.10*g[12])/(.45+.15*g[13]);aspect=ratio>=1.6 if kind=='broad' else ratio<=1.1
 facts={'initial_aspect':ratio,'analytical_aspect':expected,'max_coord':float(np.abs(a).max()),'work':float(r['work'][0]),'contacts':float(r['contacts'][0]),'trace_frames':len(a),'trace_digest':digest(r['frames'])}
 ok=bool(aspect and shape_ok(g,kind) and abs(ratio-expected)<.025 and facts['max_coord']<3 and 0<=facts['work']<250 and facts['contacts']>0 and (a[:,:,1]>=.05-1e-10).all())
 return facts,ok
def contract(seed,kind,cell,budget):
 actions=[{'id':f'set-{i}-{n}','role':['prepare','adjust','combine','verify'][i],'requires':[[i,0,0]],'assign':[[i,n]],'delta':[]} for i in range(4) for n in range(1,4)]
 return {'version':3,'id':'genesis-'+digest([seed,kind,cell])[:20],'goal':'plan','context':{'domain':'virtual-learning','initial':[0]*4,'limits':[3]*4,'target':[[i,n,n] for i,n in enumerate(cell)],'actions':actions,'horizon':4},'constraints':{'budget':budget,'alternatives':1}}
def inventory(items):
 if not isinstance(items,list) or len(items)>65:raise ValueError('Inventory bounds')
 for r in items:
  if not isinstance(r,list) or len(r)!=DIM or not all(type(x) in (int,float) and math.isfinite(x) and -1<=x<=1 for x in r):raise ValueError('Inventory')
 return items
def novelty(g,inv):return min((float(np.linalg.norm(np.asarray(g)-np.asarray(x))/math.sqrt(DIM)) for x in inv),default=1.)
def generate(kind,seed,inv,preferences,budget=300,evaluations=3):
 k=goal(kind,seed);inv=inventory(inv)
 if type(budget) is not int or not 16<=budget<=1500 or type(evaluations) is not int or not 1<=evaluations<=6 or set(preferences)!=set(CLASSES) or any(type(v) not in (int,float) or not 0<=v<=1 for v in preferences.values()):raise ValueError('Budget or preferences')
 options=[(cell,genome(cell)) for cell in CELLS if shape_ok(genome(cell),k)]
 options=[(c,g) for c,g in options if novelty(g,inv)>=.12]
 options.sort(key=lambda z:(-preferences[CLASSES[z[0][2]-1]],-novelty(z[1],inv),digest([seed,z[0]])))
 used=0;attempts=0
 for cell,g in options:
  if budget-used<16 or attempts>=evaluations:break
  q=contract(seed,k,cell,budget-used);p=bridge({'op':'plan','q':q});
  if type(p['used']) is not int or not 0<=p['used']<=budget-used:raise ValueError('Planner budget')
  used+=p['used']
  if not p['alternative']:continue
  alt=p['alternative']
  if alt['state']!=list(cell):raise ValueError('Planner state')
  attempts+=1;facts,ok=measure(g,k)
  if not ok:continue
  rec={'schema':SCHEMA,'kind':k,'seed':seed,'cell':list(cell),'genome':g,'class':CLASSES[cell[2]-1],'inventory':inv,'nearest':novelty(g,inv),'proof':facts,'virtual_only':True,'physical_export':False,'planner_budget':budget,'planner_used':used,'attempts':attempts,'plan':q,'alternative':alt,'route':p['route']}
  rec['sha256']=digest(rec);return {'status':'verified','receipt':rec,'planner_used':used,'simulation_evaluations':attempts}
 return {'status':'abstained','planner_used':used,'simulation_evaluations':attempts}
def verify(r):
 if r.get('schema')!=SCHEMA or r.get('virtual_only') is not True or r.get('physical_export') is not False:raise ValueError('Scope')
 if r['kind'] not in ('broad','tall') or genome(r['cell'])!=r['genome'] or r['class']!=CLASSES[r['cell'][2]-1]:raise ValueError('Recipe')
 inv=inventory(r['inventory']);expected=novelty(r['genome'],inv);facts,ok=measure(r['genome'],r['kind'])
 if not ok or facts!=r['proof'] or abs(expected-r['nearest'])>1e-10 or expected<.12 or r['planner_used']>r['planner_budget'] or not 1<=r['attempts']<=6:raise ValueError('Numerical or novelty proof')
 q=r['plan'];expected_q=contract(r['seed'],r['kind'],r['cell'],q['constraints']['budget'])
 if q!=expected_q or r['alternative']['state']!=r['cell'] or not bridge({'op':'inspect','q':q,'alternative':r['alternative']}):raise ValueError('Planner replay')
 c=dict(r);h=c.pop('sha256')
 if digest(c)!=h:raise ValueError('Digest')
 return True
def read(profile):
 if not profile.exists():return {'schema':'genesis.cain-profile/1','recipes':[],'graph':None}
 d=json.loads(profile.read_text(encoding='utf8'))
 if d.get('schema')!='genesis.cain-profile/1' or not isinstance(d.get('recipes'),list) or len(d['recipes'])>64 or not all(verify(x) for x in d['recipes']):raise ValueError('Invalid profile; preserved')
 return d
def write(profile,d):
 text=json.dumps(d,ensure_ascii=True,allow_nan=False,indent=2)
 if len(text)>1600000:raise ValueError('Profile full')
 tmp=profile.with_name(profile.name+'.tmp')
 if tmp.exists():raise FileExistsError(tmp)
 profile.parent.mkdir(parents=True,exist_ok=True)
 with tmp.open('x',encoding='utf8') as f:f.write(text);f.flush();os.fsync(f.fileno())
 os.replace(tmp,profile)
def _run(profile,kind,seed,budget=300,native_first=False):
 profile=Path(profile);d=read(profile);k=goal(kind,seed);inv=[x['genome'] for x in d['recipes']];native=None
 if native_first:
  native=evolve('own',seed,8,1,'numpy',STEPS)
  facts,ok=measure(native['genome'],k)
  if ok and novelty(native['genome'],inv)>=.12:return {'status':'native_preserved','native_evaluations':native['evaluations'],'native_replays':2,'genome':native['genome'],'proof':facts}
  inv=inv+[native['genome']]
 prefs=bridge({'op':'preferences','graph':d['graph'],'goal':k})
 r=generate(kind,seed,inv,prefs,budget)
 if native is not None:r['native_evaluations']=native['evaluations'];r['native_replays']=2
 if r['status']=='verified':
  assert verify(r['receipt'])
  if len(d['recipes'])>=64:raise ValueError('Profile full')
  d['recipes'].append(r['receipt']);write(profile,d);r['verification_replays']=1
 return r
def _feedback(profile,receipt,useful):
 profile=Path(profile);d=read(profile);matches=[r for r in d['recipes'] if r['sha256']==receipt]
 if len(matches)!=1 or type(useful) is not bool:raise ValueError('Feedback requires local verified receipt')
 r=matches[0];result=bridge({'op':'feedback','graph':d['graph'],'goal':r['kind'],'cls':r['class'],'receipt':receipt,'useful':useful})
 if result['status']=='recorded':d['graph']=result['graph'];write(profile,d)
 return result['status']
def locked(profile,fn,*args,**kwargs):
 p=Path(profile).resolve();p.parent.mkdir(parents=True,exist_ok=True);lock=p.with_name(p.name+'.lock')
 with lock.open('x',encoding='ascii') as f:f.write('GENESIS-CAIN-R24')
 try:return fn(p,*args,**kwargs)
 finally:lock.unlink()
def run(profile,kind,seed,budget=300,native_first=False):return locked(profile,_run,kind,seed,budget,native_first)
def feedback(profile,receipt,useful):return locked(profile,_feedback,receipt,useful)
def main():
 p=argparse.ArgumentParser(description='GÊNESIS virtual shapes + CAIN R24 (not the full Studio)')
 p.add_argument('--profile',required=True,type=Path);p.add_argument('--goal',choices=['broad','tall','random'],default='random');p.add_argument('--seed',type=int,default=145);p.add_argument('--budget',type=int,default=300);p.add_argument('--native-first',action='store_true');p.add_argument('--feedback');p.add_argument('--useful',choices=['yes','no']);a=p.parse_args()
 if a.feedback:
  if a.useful is None:p.error('Explicit yes/no required')
  result={'status':feedback(a.profile,a.feedback,a.useful=='yes')}
 else:result=run(a.profile,a.goal,a.seed,a.budget,a.native_first)
 print(json.dumps(result,ensure_ascii=True,indent=2,allow_nan=False))
if __name__=='__main__':main()
