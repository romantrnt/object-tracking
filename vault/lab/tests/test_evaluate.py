import pytest
from evaluate import group
def slot(i):
    r=dict(valid='1',sample_time_ns=str(i*10000000),arrival_time_ns=str(i*10000000+2),light_time_ns=str(i*10000000+30000),stroke_id='7')
    for key in ['reference_','tip_']:
        for c in 'xyz':r[key+c+'_m']='1'
    for key in ['q','reference_q']:
        for c in 'xyzw':r[key+c]='1' if c=='w' else '0'
    for key in ['reference_hit_','hit_']:
        for c in 'uv':r[key+c+'_m']='1'
    return r
def test_sign_and_gaps():
    rows=[slot(i) for i in range(1,5)]
    rows[2]['qw']='-1'
    a=group(rows,10000000,10000000,4,1)
    assert a['rotation_deg']['max']==0 and a['continuous_tip']=='pass'
    assert group(rows,10000000,10000000,4)['continuous_tip']=='unassessed'
    rows[1]['valid']='0'
    b=group(rows,10000000,10000000,5,0)
    assert b['continuous_tip']=='fail' and b['missing']==1 and b['invalid']==1
    assert b['terminal_ms_lower']==0 and b['stroke_continued_over_gap']==1
def test_invalid_fields():
    for key,value in [('arrival_time_ns','4'),('light_time_ns','4'),('valid','2'),('tip_z_m','nan'),('hit_u_m',''),('hit_u_m','11'),('qw','0'),('sample_time_ns','9999999')]:
        with pytest.raises(ValueError):group([{**slot(1),key:value}],10000000,10000000,1)
    with pytest.raises(ValueError):group([slot(1)]*2,10000000,10000000,1)
