"""When does an exact optical interruption signal help a consumer?
All measurements here are synthetic. This signal makes no pose correction.
Rebuild with python docs/reentry.py. See bounds.md#reentry.
"""

import csv
import json
import numpy as np
from chain import run, N, LAST, ROOT

# name, innovation seed, rate, first missing capture, first allowed capture, jitter seed
CASES = [
    ('original', 6319, 1.0, 150, 350, 0),
    ('short', 41298, 1.0, 167, 242, 0),
    ('late', 52906, 1.0, 133, 333, 85),
    ('fast', 85316, 1.6, 101, 351, 86),
    ('slow', 202701, 0.72, 62, 362, 87),
]
HOLD = [20, 70, 90, 150]


def policies(t, age, rms, loss, end):
    """Two oracle comparisons and fixed holds that use only observable age."""
    trusted = (t >= 60)[:, None] & (rms <= 20) & (age < 100000)[:, None]
    fresh = age <= 80
    valid = trusted & fresh[:, None]
    # A stale-to-fresh transition after initial acquisition starts the hold timer.
    acquired = fresh & ~np.r_[False, fresh[:-1]]
    acquired[np.flatnonzero(acquired)[0]] = False
    elapsed = t - np.maximum.accumulate(np.where(acquired, t, -100000))
    # Retrospective matched-count control. Skip the same number per draw at re-entry.
    post = valid & (t >= end)[:, None]
    withheld = post & (np.cumsum(post, axis=0) <= valid[loss].sum(0))
    veto = valid & ~loss[:, None]
    matched = valid & ~withheld
    np.testing.assert_array_equal(matched.sum(0), veto.sum(0))
    return {
        'confidence': trusted,
        'confidence_hint': trusted & ~loss[:, None],
        'fresh80': valid,
        'exact': veto,
        'equal': matched,
        **{'hold' + str(k): valid & (elapsed >= k)[:, None] for k in HOLD},
    }


def evaluate():
    t = np.arange(1, LAST + 1) * 10
    results, by_trial, panels = [], [], {}
    signals = ['centre', 'tip', 'forecast', 'any']
    for case, *settings in CASES:
        names, age, rms, p, tip, wall = run(settings)
        begin, end = 10 * settings[2], 10 * settings[3]
        loss = (t >= begin) & (t < end)
        rows = {}
        for j, name in enumerate(names):
            rules = policies(t, age, rms[:, j], loss, end)
            errors = [p[:, j] > 20, tip[:, j] > 20, wall[:, j] > 50]
            assert np.isfinite(np.stack([p[:, j], tip[:, j], wall[:, j]])).all()
            errors.append(np.logical_or.reduce(errors))
            modes, profiles = {}, {}
            view = (t >= end - 50) & (t <= end + 400)
            for rule, accept in rules.items():
                sent = int(accept.sum())
                wrong = [int((accept & bad).sum()) for bad in errors]
                bad = accept & errors[-1]
                first = np.where(accept & (t >= end)[:, None], t[:, None] - end, np.inf).min(0)
                assert np.all(np.isfinite(first))
                per = [int(bad[t < begin].sum()), int(bad[loss].sum()), int(bad[t >= end].sum())]
                assert sum(per) == wrong[-1]
                # Offline score only. Do not give truth to any release policy.
                ok = accept & ~errors[-1] & (t >= end)[:, None]
                five = np.lib.stride_tricks.sliding_window_view(ok, 5, axis=0).all(-1)
                confirmed = np.where(five, t[4:, None] - end, np.inf).min(0)
                seen = np.isfinite(confirmed)
                assert np.all(confirmed[seen] >= first[seen] + 40)
                pct = np.percentile(confirmed[seen], [50, 95]) if seen.any() else [None, None]
                subsequent = (bad & (t[:, None] > end + confirmed)).sum(0)
                profiles[rule] = np.column_stack(
                    [t - end, age, *[(accept & b).sum(1) for b in errors], accept.sum(1)]
                )[view].tolist()
                modes[rule] = [
                    sent,
                    *wrong,
                    *per,
                    int(first.min()),
                    int(first.max()),
                    int(bad.any(0).sum()),
                    int(seen.sum()),
                    *pct,
                    int((subsequent > 0).sum()),
                    int(subsequent.sum()),
                ]
                results.append([case, name, rule, int(N * (t >= 60).sum()), *modes[rule]])
                for r in range(N):
                    by_trial.append(
                        [
                            case,
                            name,
                            rule,
                            r,
                            int(accept[:, r].sum()),
                            int(bad[:, r].sum()),
                            int(first[r]),
                            int(confirmed[r]) if seen[r] else None,
                            int(subsequent[r]),
                        ]
                    )
            rows[name] = dict(rules=modes, profiles=profiles)
        panels[case] = dict(settings=settings, modes=rows)
        print(case, rows['biased']['rules']['exact'], rows['biased']['rules']['hold90'], flush=True)
    table = panels['original']['modes']['biased']['rules']
    assert [
        (table[k][0], table[k][4]) for k in ('fresh80', 'exact', 'equal', 'hold70', 'hold90')
    ] == [(7072, 88), (6848, 88), (6848, 1), (6848, 1), (6784, 0)]
    assert table['exact'][7] == 88
    assert panels['original']['modes']['gate']['rules']['fresh80'][4] == 0
    names = [
        'case',
        'mode',
        'rule',
        'requested',
        'sent',
        *signals,
        'before',
        'during',
        'after',
        'first_min_ms',
        'first_max_ms',
        'affected_draws',
        'confirmed_draws',
        'confirmed50_ms',
        'confirmed95_ms',
        'later_affected',
        'later_wrong',
    ]
    for stem, head, data in [
        ('reentry', names, results),
        (
            'reentry-trials',
            [
                'case',
                'mode',
                'rule',
                'draw',
                'sent',
                'wrong',
                'first_ms',
                'confirmed_ms',
                'later_wrong',
            ],
            by_trial,
        ),
    ]:
        with (ROOT / (stem + '.csv')).open('w', newline='') as file:
            writer = csv.writer(file, lineterminator='\n')
            writer.writerow(head)
            writer.writerows(data)
    (ROOT / 'reentry.json').write_text(
        json.dumps(
            dict(requested=int(N * (t >= 60).sum()), cases=panels),
            allow_nan=False,
            separators=(',', ':'),
        )
        + '\n'
    )


if __name__ == '__main__':
    evaluate()
