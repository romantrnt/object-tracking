import struct,pytest
import numpy as np
from output import Sample,Receiver,replace
def ref(i=1):return Sample(i,10000*i,(5.,5.18,1.5),(0.,0.,0.,1.),1,1,7,8.)
def test_known_header_and_body():
    p=replace(ref(42),time_us=12050000).encode()
    assert len(p)==88 and p[:16]==b'/object/1/pose\0\0' and p[16:32]==b',iii'+b'f'*7+b'iiif\0'
    assert p[32:44].hex()=='0000002a0000000c0000c350'
    assert p[44:48].hex()=='40a00000'
    s=Sample.decode(p)
    np.testing.assert_allclose(s.geometry()[0],[5.,5.,1.5])
    np.testing.assert_allclose(s.geometry()[1],[5.,1.5])
    with pytest.raises(ValueError):Sample.decode(p[:40]+struct.pack('>i',1000000)+p[44:])
    with pytest.raises(ValueError):Sample.decode(p[:-4])
    with pytest.raises(ValueError):Sample.decode(p[:44]+struct.pack('>f',float('nan'))+p[48:])
    with pytest.raises(ValueError):replace(s,xyzw=(0.,)*4).encode()
def test_monotonicity_and_timeout():
    r=Receiver()
    def deliver(i,now,**kw):return r.read(replace(ref(i),**kw).encode(),now)[0]
    assert deliver(1,11000)=='start'
    assert deliver(2,22000)=='append'
    assert deliver(2,22001)=='old' and deliver(1,22002)=='old'
    assert r.tick(60000)=='idle' and r.tick(60001)=='timeout'
    assert deliver(3,89000)=='stale'
    assert deliver(9,90001)=='start' and deliver(11,110001)=='start'
    assert deliver(12,120001,stroke=8)=='start'
    assert deliver(13,130001,valid=0)=='invalid_pose'
    assert deliver(14,140001,quality=-1)=='unknown_quality'
    assert deliver(15,150001,quality=21)=='uncertain'
    assert deliver(16,160001,trigger=0)=='trigger_up'
    assert deliver(17,170001,xyzw=(1.,0.,0.,0.))=='no_hit'
    assert deliver(18,180001,xyzw=(0.,0.,0.,-1.))=='start'
    assert deliver(19,180002)=='stale'
    assert deliver(1,190001,time_us=190000)=='old'
    r.reset()
    assert deliver(1,190002,time_us=190000)=='start'
    assert r.read(b'broken',190003)==('invalid_message',None)
    assert r.active is None
    with pytest.raises(ValueError):r.tick(3)
