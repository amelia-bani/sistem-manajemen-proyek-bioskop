import unittest
import pandas as pd
from engine import contoh, validasi, cpm, pert

class TestEngine(unittest.TestCase):
    def test_baseline(self):
        t,d,p,_=cpm(contoh())
        self.assertEqual(d,24)
        self.assertEqual(p,[list('ABD GHIJKL'.replace(' ',''))])
        self.assertEqual(int(t.Kritis.sum()),9)
        self.assertEqual(t.set_index('ID').loc['F','Slack'],4)
    def test_pert(self):
        _,s,_=pert(contoh(),27)
        self.assertAlmostEqual(s.iloc[0].TE_proyek,25.4166666667)
        self.assertAlmostEqual(s.iloc[0].Varians_proyek,2.0625)
        self.assertAlmostEqual(s.iloc[0].Probabilitas,.8648760438)
    def test_scenarios(self):
        for act,new,duration,path in [('E',7,26,'ACEGHIJKL'),('G',6,26,'ABDGHIJKL'),('D',2,23,'ACEGHIJKL')]:
            df=contoh();df.loc[df.ID==act,'Durasi']=new
            _,d,p,_=cpm(df)
            self.assertEqual(d,duration);self.assertEqual(p,[list(path)])
    def test_two_critical_paths(self):
        df=contoh();df.loc[df.ID=='E','Durasi']=5
        _,d,p,_=cpm(df)
        self.assertEqual(d,24);self.assertEqual(len(p),2)
    def test_multiple_starts_ends(self):
        df=pd.DataFrame([['X','X','',2,1,2,3],['Y','Y','',3,2,3,4],['Z','Z','X',1,0,1,2]],columns=contoh().columns)
        t,d,p,_=cpm(df)
        self.assertEqual(d,3);self.assertEqual({tuple(x) for x in p},{('X','Z'),('Y',)})
    def test_reject_invalid(self):
        for kind in ['duplicate','missing','negative','cycle','self','pert','nan']:
            df=contoh()
            if kind=='duplicate':df.loc[1,'ID']='A'
            if kind=='missing':df.loc[1,'Predecessor']='XX'
            if kind=='negative':df.loc[1,'Durasi']=-1
            if kind=='cycle':df.loc[0,'Predecessor']='L'
            if kind=='self':df.loc[0,'Predecessor']='A'
            if kind=='pert':df.loc[0,'a']=8
            if kind=='nan':df.loc[0,'Durasi']=float('nan')
            with self.assertRaises(ValueError,msg=kind):validasi(df)
    def test_deterministic_pert(self):
        df=contoh();df['a']=df.Durasi;df['m']=df.Durasi;df['b']=df.Durasi
        _,s,_=pert(df,24)
        self.assertEqual(s.iloc[0].Probabilitas,1.)

if __name__=='__main__':
    unittest.main(verbosity=2)
