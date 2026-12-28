import hashlib, json, tempfile, unittest
from pathlib import Path
from genesis.cain_virtual import *
class TestVirtual(unittest.TestCase):
 def test_directed_new_replay(self):
  inv=[]
  for g,s in [('broad',145),('tall',146),('random',147)]:
   r=generate(g,s,inv,dict.fromkeys(CLASSES,.5));self.assertEqual(r['status'],'verified');q=r['receipt'];self.assertTrue(verify(q));self.assertTrue(q['virtual_only']);self.assertFalse(q['physical_export']);self.assertGreaterEqual(q['nearest'],.12);self.assertLessEqual(q['planner_used'],300);inv.append(q['genome'])
 def test_native_first_and_same_goal(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);p=root/'cain.json';r=run(p,'tall',41,native_first=True);self.assertEqual(r['status'],'native_preserved');self.assertFalse(p.exists())
   r=run(p,'broad',41,native_first=True);self.assertEqual(r['status'],'verified');self.assertEqual(r['receipt']['kind'],'broad');self.assertEqual(r['native_evaluations'],16);self.assertTrue(verify(r['receipt']))
 def test_feedback_restart_novelty_isolation(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);p=root/'cain.json';alpha=root/'alpha.json';alpha.write_text('immutable')
   first=run(p,'broad',9)['receipt'];self.assertEqual(feedback(p,first['sha256'],True),'recorded');second=run(p,'broad',10)['receipt'];self.assertEqual(first['class'],second['class']);self.assertNotEqual(first['cell'],second['cell']);self.assertEqual(feedback(p,first['sha256'],False),'duplicate');self.assertEqual(alpha.read_text(),'immutable');self.assertEqual(len(read(p)['graph']['eventos']),1)
   before=p.read_bytes();with_bad=dict(second);with_bad['proof']=dict(second['proof'],work=-1)
   with self.assertRaises(ValueError):verify(with_bad)
   with self.assertRaises(ValueError):feedback(p,'f'*64,False)
   self.assertEqual(p.read_bytes(),before)
 def test_abstention_and_bad_inputs(self):
  inv=[genome(c) for c in CELLS if shape_ok(genome(c),'broad')]
  self.assertLessEqual(len(inv),65);r=generate('broad',5,inv,dict.fromkeys(CLASSES,.5));self.assertEqual(r['status'],'abstained')
  self.assertEqual(generate('tall',3,[],dict.fromkeys(CLASSES,.5),16)['status'],'abstained')
  with self.assertRaises(ValueError):generate('device',1,[],dict.fromkeys(CLASSES,.5))
 def test_source_pins(self):
  self.assertEqual(hashlib.sha256((BRIDGE.parent/'planner.cjs').read_bytes()).hexdigest(),'c54cf06603c864e7dbb878e14e7794f2ea9273d86d38981059ad5af43388820c');self.assertEqual(hashlib.sha256((BRIDGE.parent/'grafo.cjs').read_bytes()).hexdigest(),'cbce197f5fe1730c75f1cacce6e8ae876d83dc596560f00e472b8a159d7c40b5')
if __name__=='__main__':unittest.main()
