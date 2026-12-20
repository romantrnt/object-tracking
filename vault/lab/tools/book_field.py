from workbooks import chapter,md,py
def chapters():
    yield chapter(11,'Field-check','What counts as a failed run?',
        'Score the source-format synthetic records and remove a single row in memory. Never let a missing epoch disappear from a denominator.',
        py("""
        from evaluate import read,group,run as score_log
        path=run/'field/observations-SYNTHETIC.csv'
        args=(10_000_000,10_000_000,420)
        table=pd.DataFrame(score_log(path,*args,allowance=2.))
        display(table[['scenario','valid','invalid','missing','tip_over20','unmatched_wall','continuous_tip']])
        """),
        md('The 2 mm allowance is illustrative only. The missing-wall run passes the tip-only test while leaving 84 display samples unscored. A physical claim needs an independent uncertainty budget.'),
        py("""
        clean=next(iter(read(path).values()))
        assert group(clean,*args)['continuous_tip']=='unassessed'
        lost=group(clean[:40]+clean[41:],*args,allowance=2.)
        assert lost['continuous_tip']=='fail'
        print('Missing',lost['missing'],'   Closed gap',lost['closed_gaps_ms']['max'],'ms')
        """),
        md('### Audit the beginning too\n\nThe first IR and Lighthouse deliveries are marked by the blue and green rules. The published gap study evaluates a later time interval.'),
        py("""
        d=np.load(run/'chain/visible.npz')
        for start in (0,2,5):
            e=d['tip_mm'][start:].max(axis=0)
            print('First scored publication',10*(start+1),'ms   ·  ',(e<=20).sum(),'of 32 passes')
        figure('cold-start')
        """),
        md('Predeclare the start of requested tracking. If output is held for initialization inside that time window, preserve those slots as unavailable.'))
