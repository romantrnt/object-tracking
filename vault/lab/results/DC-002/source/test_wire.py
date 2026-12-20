"""Executable tests of output identity and lifecycle. Inputs are analytic numbers, no RF model."""
import unittest,itertools,copy
from wire import *
A,B=IDS
def sample(dev,t,x,visit=1,seq=None,age=0,**kw):
    return make(dev,visit,t//10_000 if seq is None else seq,t,t-age,centre=[x,4,1.4],
                q=[0,0,0,1],trigger=True,stroke=7,**kw)
class Contract(unittest.TestCase):
    def test_ages(self):
        for age,status in [(0,'current'),(30000,'current'),(30001,'predicted'),(80000,'predicted'),(80001,'unavailable')]:
            d=sample(A,90000,3.,age=age)
            self.assertEqual(decode(encode(d)),d)
            self.assertEqual(d['status'],status)
            self.assertEqual(d['wall_xz_m'],None if age>80000 else [3.,1.4])
        with self.assertRaises(ValueError):sample(A,10000,2,age=-1)
    def test_bad_frames(self):
        d=sample(A,10000,3.)
        for key,bad in [('visit',0),('seq',True),('optical_us',12000),('device_id',''),('xyzw',[0,0,0,2]),
                        ('wall_xz_m',[2.,1.4]),('status','predicted'),('tip_m',[3,4,1.4]),('trigger',1),
                        ('centre_m',[1,float('inf'),3]),('axis',[1.,0.,0.])]:
            with self.subTest(key=key),self.assertRaises(ValueError):validate(dict(d,**{key:bad}))
        with self.assertRaises(ValueError):decode(encode(d).replace(b'{',b'{"visit":1,',1))
        with self.assertRaises(ValueError):decode(encode(d)*2)
        with self.assertRaises(ValueError):validate(dict(sample(A,100000,3.,age=90000),tip_m=[1,1,1]))
    def test_no_hit(self):
        for q in [[0,0,1,0],[0,0,math.sqrt(.5),math.sqrt(.5)]]:
            d=make(A,1,1,20000,15000,centre=[5.,4.,1.5],q=q)
            self.assertEqual(d['status'],'current')
            self.assertFalse(d['valid']['wall'])
            self.assertTrue(d['valid']['tip'])
            self.assertIsNone(d['wall_xz_m'])
    def test_crossings_permutations(self):
        # The endpoints exchange x, meet at x=5 and separate again. Incoming list order changes every tick.
        for ids in [(A,),(B,),(A,B),(B,A)]:
            for order in itertools.product((0,1),repeat=5):
                sink=Sink()
                for dev in ids:sink.begin(dev,1,0)
                for i,b in enumerate(order):
                    t=i*10000
                    x={A:4+i*.5,B:6-i*.5}
                    for dev in (ids[::-1] if b else ids):
                        v=sink.receive(dev,encode(sample(dev,t,x[dev])),t)
                        self.assertEqual(v,'start' if not i else 'append')
                    for dev in IDS:
                        seen=sink.view(dev,t)
                        self.assertEqual(dev,seen['device_id'])
                        if dev in ids:self.assertEqual(seen['pose']['wall_xz_m'][0],x[dev])
                        else:self.assertIsNone(seen['pose'])
    def test_episodes(self):
        for stay,leave in [IDS,IDS[::-1]]:
            s=Sink()
            for k in IDS:
                s.begin(k,1,0)
                self.assertEqual(s.receive(k,encode(sample(k,0,4)),0),'start')
            def add(t,dev=stay):return s.receive(dev,encode(sample(dev,t,4)),t)
            self.assertEqual(add(10000),'append')
            d=make(leave,1,1,10000,None,reason='absent')
            self.assertEqual(s.receive(leave,encode(d),10000),'hold')
            self.assertEqual(s.view(leave,10000)['status'],'unavailable')
            s.begin(leave,2,20000)
            self.assertEqual(add(20000),'append')
            self.assertEqual(add(20000,leave),'wrong_visit')
            self.assertEqual(s.receive(leave,encode(sample(leave,20000,5,visit=2,seq=0)),20000),'start')
            self.assertEqual(add(30000),'append')
            self.assertEqual(s.lanes[stay].segments,1)
            self.assertEqual(s.lanes[leave].segments,2)
            with self.assertRaises(ValueError):s.begin(leave,1,40000)
    def test_late_or_closed(self):
        s=Sink()
        s.begin(A,1,0)
        self.assertEqual(s.receive(A,encode(sample(A,10000,3.,age=10000)),40000),'late')
        self.assertIsNone(s.view(A,40000)['pose'])
        self.assertEqual(s.receive(A,encode(make(A,1,2,50000,None,reason='absent')),50000),'hold')
        self.assertEqual(s.receive(A,encode(sample(A,60000,3.,seq=3)),60000),'closed_visit')
        self.assertEqual(s.view(A,60000)['status'],'unavailable')
        s.begin(A,2,70000)
        self.assertEqual(s.receive(A,encode(sample(A,70000,3.,visit=2,seq=0)),70000),'start')
    def test_disruption(self):
        s=Sink()
        for k in IDS:s.begin(k,1,0)
        def insert(t,seq,age=0):
            return s.receive(A,encode(sample(A,t,3.,seq=seq,age=age)),t)
        self.assertEqual(insert(0,0),'start')
        self.assertEqual(insert(10000,1,10000),'append')
        self.assertEqual(insert(10000,1),'old')
        self.assertEqual(insert(20000,4),'start')
        self.assertEqual(insert(40000,5,30000),'old_evidence')
        self.assertEqual(insert(50000,6,30000),'start')
        self.assertEqual(insert(60000,7,40000),'hold')
        self.assertEqual(s.view(A,60000)['status'],'predicted')
        self.assertEqual(insert(70000,8),'start')
        self.assertEqual(s.view(A,100000)['status'],'current')
        self.assertEqual(s.view(A,100001)['status'],'unavailable')
        self.assertEqual(insert(110000,9),'start')
    def test_route_errors_do_not_steal_a_track(self):
        s=Sink()
        for k in IDS:
            s.begin(k,1,0)
            s.receive(k,encode(sample(k,0,4)),0)
        saved={k:copy.deepcopy(vars(s.lanes[k])) for k in IDS}
        for key,raw,cause in [('UNKNOWN',b'','unknown'),(A,encode(sample(B,10000,5)),'wrong_device'),
                              (A,b'bad\n','invalid'),(A,encode(sample(A,30000,4)),'time')]:
            self.assertEqual(s.receive(key,raw,10000),cause)
            for k in IDS:self.assertEqual(saved[k],vars(s.lanes[k]))
if __name__=='__main__':unittest.main(verbosity=2)
