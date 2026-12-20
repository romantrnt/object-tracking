from paired import *
def test():
    data={};g={}
    for d in IDS:data[d],g[d]=samples(d,n=1)
    for budget in ('reserved','phase'):
        for mask in ('clear','mixed'):
            z=simulate(Experiment('probe',profile='both',budget=budget,mask=mask),IDS,data,g)
            for d in IDS:
                a=z['summary'][d]
                events=z['trace'][d]['event']
                print(budget,mask,d,a['camera'],a['sweep'],a['radio'],a['draw0_segments'],Counter(events))
                if mask=='clear' and budget=='phase':
                    assert a['draw0_segments']==1 and (events[20:]=='current').all()
if __name__=='__main__':test()
