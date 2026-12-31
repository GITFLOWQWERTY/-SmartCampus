import unittest,tempfile,requests
from pathlib import Path
from platform_rules import ROOT,generate,read,save
from generate import cim_to_pim
from generate_student import cim_to_pim as extended
from servers import Pair

class Models(unittest.TestCase):
    def setUp(self):
        self.base=read(ROOT/'cim_student.json')
        self.extra=read(ROOT/'cim_extended.json')

    def test_rebuild(self):
        for key,model,rule in [('student',self.base,cim_to_pim),('extended',self.extra,extended)]:
            with tempfile.TemporaryDirectory() as folder:
                out=Path(folder)
                generate(model,rule,out)
                self.assertEqual(len(list(out.iterdir())),6)
                for file in out.iterdir():
                    self.assertEqual(file.read_bytes(),(ROOT/('generated_'+key)/file.name).read_bytes())
                for name in ['pim','web_psm','mobile_psm']:
                    self.assertEqual(read(out/(name+'.json')),read(ROOT/(name+'_'+key+'.json')))

    def test_invalid_capacity(self):
        for val in [0,True,-1,'45']:
            self.base['resources'][0]['seats']=val
            self.assertRaises(ValueError,cim_to_pim,self.base)

    def test_invalid_minimum(self):
        with Pair(ROOT/'generated_extended') as pair:
            for x in ['0','-1','abc','1.5','1000000000','']:
                for target in ['web','mobile']:
                    self.assertEqual(pair.snapshot(x)[target]['status'],422)

    def test_trace(self):
        trace=read(ROOT/'generated_extended/traceability.json')
        self.assertEqual(set(trace),{'R1','R2','R3','R4'})
        self.assertIn('1 <= min_capacity <= 999999999',trace['R4']['invariants'])
        self.assertIn('filterByCapacity',trace['R4']['operations'])
        for t,path in [('web','/api/resources'),('mobile','/mobile/summary')]:
            self.assertEqual(trace['R4']['routes'][t],path)
            self.assertIn('R4',read(ROOT/('generated_extended/'+t+'_psm.json'))['traces'])

    def test_http_targets(self):
        with Pair(ROOT/'generated_student') as pair:
            r=pair.snapshot()
            self.assertEqual(r['web']['status'],200)
            self.assertEqual(r['mobile']['status'],200)
            self.assertEqual(r['web']['body']['resources'],read(ROOT/'pim_student.json')['resources'])
            self.assertEqual(r['mobile']['body'],dict(count=2,seats=57))

    def test_change_to_http(self):
        self.extra['resources'][0]['seats']=48
        self.extra['resources'][1]['seats']=18
        with tempfile.TemporaryDirectory() as folder:
            generate(self.extra,extended,folder)
            with Pair(folder) as pair:
                r=pair.snapshot()
                self.assertEqual(r['web']['body']['resources'][0]['capacity'],48)
                self.assertEqual(pair.snapshot(46)['mobile']['body'],dict(count=1,seats=48,recommendation=dict(id='room-a',spare=2)))
                self.assertEqual(r['mobile']['body'],dict(count=2,seats=66))

    def test_filter(self):
        with Pair(ROOT/'generated_extended') as pair:
            for n,count,seats in [(12,2,57),(30,1,45),(45,1,45),(46,0,0)]:
                r=pair.snapshot(n)
                body=r['mobile']['body']
                expected={12:('room-b',0),30:('room-a',15),45:('room-a',0)}
                rec=dict(zip(['id','spare'],expected[n])) if n in expected else None
                self.assertEqual(body,dict(count=count,seats=seats,recommendation=rec))
                self.assertEqual(len(r['web']['body']['resources']),count)

    def test_tie(self):
        self.extra['resources'][1]['seats']=45
        self.extra['resources'].reverse()
        with tempfile.TemporaryDirectory() as folder:
            generate(self.extra,extended,folder)
            with Pair(folder) as pair:
                r=pair.snapshot(10)
                self.assertEqual(r['mobile']['body']['recommendation'],dict(id='room-a',spare=35))

    def test_recommendation(self):
        with Pair(ROOT/'generated_extended') as pair:
            r=pair.snapshot(10)
            self.assertEqual([x['id'] for x in r['web']['body']['resources']],['room-b','room-a'])
            self.assertEqual(r['mobile']['body']['recommendation'],dict(id='room-b',spare=2))
            for key in ('web','mobile'):
                self.assertEqual(r[key]['status'],200)

    def test_outage(self):
        with Pair(ROOT/'generated_extended') as pair:
            before=pair.snapshot()
            self.assertEqual(before['mobile']['body'],dict(count=2,seats=57))
            pair.stop('web')
            failed=pair.snapshot()
            self.assertEqual(failed['mobile']['status'],503)
            self.assertEqual(failed['mobile']['body'],{'error':'upstream unavailable'})
            pair.start('web')
            after=pair.snapshot()
            self.assertEqual(before['mobile'],after['mobile'])
            self.assertEqual(before['pid']['mobile'],after['pid']['mobile'])
