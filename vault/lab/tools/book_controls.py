from workbooks import chapter,md,py

def chapters():
    yield chapter(36,'Confirmed','Five good poses, then another miss',
        'When is it safe to continue a stroke? Replay 32 synthetic draws of the same slow route under positive range bias. The fifth consecutive correct output is a scoring event. The receiver never sees truth.',
        md('### What the receiver can see\nUse the predicted tip RMS and the age of the optical observation at each 10 ms request. The shutter opens at 3.62 s. A request without a pose remains in the denominator.'),
        py("""
        base = run/'wifi'
        cases = json.loads((base/'return-config.json').read_text())['cases']
        _, seed, rate, start, length, jitter = next(c for c in cases if c[0]=='slow')
        t = np.arange(10,4201,10)
        opening = 10*(start+length)
        assert (seed,rate,jitter,opening)==(202701,.72,87,3620)
        with np.load(base/'return-cue.npz') as data:
            age, q, centre, tip, wall = [data['slow_biased_'+f] for f in ('age','q','centre','tip','forecast')]
        publish = (q<=20) & ((age<=80)&(t>=60))[:,None]
        post = (t>=opening)[:,None]
        print('First post-opening pose (ms), median over draws',np.median(t[(publish&post).argmax(axis=0)]-opening))
        print('Full timeline: %d of %d requests emitted' % (publish.sum(),publish.size))
        """),
        md('### Score the timeline offline\nA correct response meets all three illustrative limits. The body origin and tip must each be within 20 mm. The forecast wall hit must be within 50 mm. These are separate errors.'),
        py("""
        correct = (centre<=20)&(tip<=20)&(wall<=50)
        from numpy.lib.stride_tricks import sliding_window_view
        def evaluate(n):
            windows = sliding_window_view(correct&publish&post,n,axis=0).all(axis=-1)
            found = windows.any(axis=0)
            index = np.where(found,windows.argmax(axis=0)+n-1,len(t))
            later = np.arange(len(t))[:,None] > index
            faults = (~correct)&publish&later
            return index, faults, found
        end, faults, found = evaluate(5)
        assert found.all()
        audit = pd.read_csv(base/'confirmed.csv').query("case=='slow' and mode=='biased' and rule=='fresh80'").sort_values('draw')
        np.testing.assert_array_equal(t[end]-opening,audit.confirmed_ms)
        np.testing.assert_array_equal(faults.sum(axis=0),audit.later_wrong)
        assert (faults.sum(),faults.any(0).sum()) == (43,16)
        print('43 later misses across 16 of 32 draws')
        print('Confirmation, median and P95 in ms',np.percentile(t[end]-opening,[50,95]))
        """),
        py("""
        import io
        from matplotlib.figure import Figure
        from matplotlib.lines import Line2D
        f = Figure(figsize=(9.5,3.05),facecolor='#faf9f6')
        ax = f.subplots()
        ax.set_facecolor('#faf9f6')
        k,d = np.where(post&publish)
        ax.scatter(t[k]-opening,d+1,s=6,marker='s',color='#b9d1c3',linewidth=0)
        k,d = np.where((~correct)&publish&post)
        ax.scatter(t[k]-opening,d+1,s=11,marker='s',color='#9b702a',linewidth=0)
        k,d = np.where(faults)
        ax.scatter(t[k]-opening,d+1,s=13,marker='s',color='#b63731',linewidth=0)
        ax.scatter(t[end]-opening,np.arange(1,33),s=16,marker='|',color='#184c72')
        ax.spines[['right','top']].set_visible(False)
        ax.set(xlabel='Time from optical return (ms)',ylabel='Noise draw',yticks=[1,8,16,24,32],xlim=(-5,590),ylim=(0,33))
        keys = [('Within limits','#b9d1c3'),('Early miss','#9b702a'),('Fifth good pose','#184c72'),('Later miss','#b63731')]
        ax.legend(handles=[Line2D([],[],label=l,color=c,lw=3) for l,c in keys],frameon=False,ncol=4,loc='lower center',bbox_to_anchor=(.5,1))
        f.tight_layout()
        buf=io.BytesIO()
        f.savefig(buf,format='png',dpi=145)
        display(Image(data=buf.getvalue(),width=900))
        """),
        py("""
        rows=[]
        for n in [1,3,5,10,20,40,60]:
            ix,bad,hit = evaluate(n)
            rows.append([n,hit.sum(),np.median(t[ix[hit]]-opening) if hit.any() else np.nan,
                         int(bad.sum()),int(((np.arange(len(t))[:,None]>ix)&publish).sum())])
        display(pd.DataFrame(rows,columns=['Streak','Confirmed draws','Median ms','Later misses','Later poses']))
        """),
        md('A longer streak also shortens the period available for a later failure. A blank median means that no confirmation occurred. Each row shares the same route and overlapping time windows. It cannot measure field reliability. [Earlier cue comparison](31-Cue.ipynb).'))

    yield chapter(37,'Winding','One feasible phase can still be wrong',
        'Start from Cao and Dhekne’s [UTrack3D archive](https://doi.org/10.5281/zenodo.11496545), example 2, CC BY 4.0. Retain the released peak choices. Erase twelve observations on each of three boards. Which integer cycle counts survive?',
        md('### Reference and clock\nUse relative packet times from the three board logs. A clean window includes the four preceding readings, both endpoints and the twelve hidden readings. Nothing from the hidden interval enters the test of admissibility. We use its presence to define the trial set.'),
        py("""
        from shape import board_times,record
        from reentry import readings
        raw = record(2,'archive')['raw']
        clock,_ = board_times(2)
        z = readings(raw)
        wavelength = 299792458e3/3.993e9 # mm
        scale = wavelength/(2*np.pi)
        hidden = 12
        width = hidden + 6
        valid = np.isfinite(z).all(axis=1)
        starts = np.flatnonzero(np.lib.stride_tricks.sliding_window_view(valid,width).all(axis=1))
        i,j = starts+4,starts+width-1
        gap_ms = 1000*(clock[j]-clock[i])
        step = np.angle(np.exp(1j*(z[j]-z[i]))) * scale
        reference = np.diff(raw['accum_phasediff'][[i,j]],axis=0)[0] * scale
        np.testing.assert_allclose((reference-step)/wavelength,np.rint((reference-step)/wavelength),rtol=0,atol=1e-8)
        print(len(i),'windows · median gap',round(np.median(gap_ms),2),'ms · wavelength', round(wavelength,3),'mm')
        """),
        md(r"""### Enumerate instead of rounding
        Direct path lengths are 1-Lipschitz in transmitter location. The difference of two paths can change by at most $2v\Delta t$ for a translating phase centre with speed bounded by $v$. Add a 4 mm allowance for the *change* in noise. Look for integers $k$ with $|\Delta s + k\lambda|\leq 2v\Delta t + 4$ mm. A unique vector requires exactly one candidate on every board.
        """),
        py("""
        def classify(v,allowance=4):
            limit = 2*v*gap_ms + allowance
            kmax = int(np.ceil(limit.max()/wavelength+.5))
            candidates = step[:,:,None] + wavelength*np.arange(-kmax,kmax+1)
            feasible = np.abs(candidates)<=limit[:,None,None]
            counts = feasible.sum(axis=2)
            empty = (counts==0).any(axis=1)
            unique = (counts==1).all(axis=1)
            chosen = (candidates*feasible).sum(axis=2)
            bad = unique & (np.abs(chosen-reference).max(axis=1)>wavelength/2)
            outside = (np.abs(reference) > limit[:,None]+1e-7).any(axis=1)
            assert not (bad & ~outside).any()
            return empty, unique, bad, outside, chosen
        rows = []
        for v in [.1,.35,.65,1.45]:
            empty, unique, bad, outside, chosen = classify(v)
            rows.append([v,empty.sum(),(~(empty|unique)).sum(),unique.sum(),bad.sum(),outside.sum()])
        assert rows[0][1:5]==[0,0,1783,266]
        print('266 false unique decisions in 1783 windows')
        display(pd.DataFrame(rows,columns=['Assumed m/s','Impossible','Ambiguous','Unique','Wrong unique','Outside bound']))
        """),
        py("""
        empty, unique, bad, outside, chosen = classify(.10)
        a = np.flatnonzero(bad)[0]
        print('Return at packet',j[a]+1,'from',i[a]+1,'· bound',round(.2*gap_ms[a]+4,2),'mm')
        display(pd.DataFrame(dict(wrapped_mm=step[a],selected_mm=chosen[a],continuous_mm=reference[a],
                   cycle_error=np.rint((chosen[a]-reference[a])/wavelength).astype(int)),index=['Board 1','Board 2','Board 3']).round(3))
        """),
        md('An artificially low speed bound makes a wrong branch look certain. A looser bound also admits alternatives. The complete phase history is a continuity reference with its own processing assumptions. It supplies neither surveyed XYZ nor a physical error rate. Windows overlap. [Earlier return analysis](28-Phase.ipynb).'))
