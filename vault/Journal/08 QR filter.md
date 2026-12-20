*08  /  20 December 2026  /  Reconstruction*    ·    [[Lab Notebook]]

# Can a second estimator reproduce the covariance?

**Question.** A full-state trace is harder to fake with a matching headline number. Check the transition, lever-arm derivatives, conditional mean and covariance before comparing trials.

**Design.** The [upstream code](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/docs/inertial.py) stores $P$ and uses the Joseph form. I store a factor $L$ such that $P=LL^T$. Multiplying $[FL\ D]$ by an orthogonal transform on the right preserves its product with its transpose. QR on the transpose therefore produces the predicted factor. A joint innovation–state factor supplies the conditional mean and covariance before the right-attitude reset.

**First tests.** Four tests passed. A finite difference check covers the transition and every range derivative for the tip and tag. The Lie-map test includes a near-half-turn. A dense Joseph update cross-checks the one- and six-dimensional measurements. A rejected scalar correction leaves the state unchanged.

```sh
cd vault/lab
export OT_RUN=dev
. tools/env.sh
python -m pytest -q -p no:cacheprovider tests/test_square_root.py
python -c "from synthetic import create; create('chain',export=True); create('sync',export=True)"
```

[Implementation](../lab/src/sqrt_filter.py) · [Generator](../lab/src/synthetic.py) · [Change](../lab/history/development/08-square-root.patch) · [Test log](../lab/history/development/08-square-root.log) · [Synchronous sensors](../lab/results/raw/sync_sensors.npz) · [Delayed experiment inputs](../lab/results/raw/chain_sensors.npz) · [Schema](../lab/results/raw/chain_schema.json)

The synthetic generator uses the two original root seeds 271828 and 6319. It exports noisy potential observations before masking, initial priors and a separate reference. No field sensor was connected.

The block factorization is derived in [[Square root ESKF]]. The finite-difference test includes the antenna arm in [[UWB]].

**Next.** Match each seed, observe failure under biased ranges and test packet timing. Separate regression checks from an independent physical model in MuJoCo.
