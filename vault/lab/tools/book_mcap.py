from workbooks import chapter,md,py
def chapters():
    yield chapter(10,'MCAP','Replay without the trajectory',
        'Open a sensor-only MCAP. Verify timestamp semantics, then replay using actual receipt order. No truth array is loaded into the filter.',
        py("""
        from mcap.reader import make_reader
        rows=[]
        for name in ('chain','rail','jitter'):
            with (run/'mcap'/(name+'.mcap')).open('rb') as stream:
                r=make_reader(stream,validate_crcs=True)
                for schema,ch,msg in r.iter_messages(log_time_order=True):
                    rows.append((name,ch.topic.split('/')[-1],msg.sequence,msg.publish_time/1e6,msg.log_time/1e6))
        log=pd.DataFrame(rows,columns=['case','stream','seq','capture_ms','receipt_ms'])
        assert len(log)==1811 and (log.receipt_ms>=log.capture_ms).all()
        display(pd.crosstab(log.stream,log['case']))
        """),
        md('### Reordering within a channel\n\nTransport jitter can reverse the order of two captures at the same sensor. Use the stored receipt time to decide which packets were available.'),
        py("""
        j=log.query("case=='jitter' and stream=='ir'").copy()
        reversed_pairs=j.capture_ms.diff()<0
        print('Adjacent IR reversals',reversed_pairs.sum())
        assert reversed_pairs.sum()==12
        display(j.loc[reversed_pairs|reversed_pairs.shift(-1,fill_value=False)].head(8))
        """),
        md('### Reconstruct the published position\n\nThe player opens the file, validates the fields and hands an event list to the square-root filter. The final comparison uses a previously saved estimate as a regression target.'),
        py("""
        from capture import play
        (states,bits,rejected,_,depth,_),_=play(run/'mcap/chain.mcap')
        tip=np.array([s.tip()[0] for s in states])
        other=pd.read_csv(run/'chain/ranges.csv')
        delta=tip-other[['tip_m_x','tip_m_y','tip_m_z']].values
        assert len(states)==420 and abs(delta).max()<1e-10
        print(len(states),'published poses  ·  max coordinate difference',abs(delta).max(),'m')
        print('Peak replay depth',10*depth.max(),'ms')
        """),
        md('The MCAP reader accepts this documented fixed-rate schema. A hardware importer must map device clocks, identify the session and handle arbitrary missing IMU intervals before this stage.'))
