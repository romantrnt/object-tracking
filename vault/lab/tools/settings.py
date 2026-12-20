"""Application checks and external data for this laboratory version."""
BOOKS=["01-Blackout","06-Mechanics","14-Sweeps","18-Returns","25-Block","26-Axis","27-Order","29-Channel","31-Cue","33-Prism","34-Empty","36-Confirmed","37-Winding"]
VIEWS=["four-streams","fixed-gain","pivot","cradle","centroids","twins","flight","block","order","passive"]
STUDIOS=["pivot","rail","cradle","balance"]
RELEASE='a1b4f0b02a072add1b7d21f3f60de26fedce2664'
REFERENCE_BRANCH='5e98fcf37e4c6dd621b0ee91a004971c18347181'
SOURCE_TREES=['library/datasets','.runtime/ot-record/tensorflow']
CATALOGUE=['library/catalog/'+s+'.json' for s in ('5996710','vive-data','util-data')]
