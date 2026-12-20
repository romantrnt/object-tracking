*Optical sensing   /   Base station to moving receiver*

# Where does the photodiode live?

Here fixed stations send optical sweeps. Sensors attached to the moving tracker receive them. In [[IR cameras]] the moving body emits light and the stationary cameras receive it. Blocking a receiver on the wand and blocking a set of LEDs are distinct interventions. One opaque obstacle can affect both.

## What can be computed?

For a teaching model with a calibrated rotating plane, assign a station origin $a$, a world-space plane normal $n(\phi)$ and a body receptor $l_j$. A sweep event satisfies

$$
n(\phi(t_j))^T\{p(t_j)+R(t_j)l_j-a\}=0.
$$

A single such event is one scalar constraint. For an ideal constant sweep rate $\Omega$, a time error $\delta t$ maps to an angle $\Omega\delta t$. Station geometry, protocol, offsets and a moving rigid array would all be needed for actual decoding.

The [source room](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/src/room.rs) checks **any upper station** among N1–N4 and an uncovered receiver. Its count can remain positive with few useful viewing directions. The [source layout](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/web/layout.mjs) compares N1/N3 against all four on exactly the same slice. These are line-of-sight diagnostics.

## What was actually simulated?

The Rust model corrects six coordinates at 100 Hz, 12 ms after capture. The delayed navigation model supplies independent noisy poses at 25 Hz, 20 ms later, with 7 mm and 0.30° per axis. Both abstractions skip raw photodiode decoding.

Keeping this stream alone during the nominal gap yields median peak 7.95 mm and 32/32 tip passes. This is conditional on the prescribed synthetic pose quality. Compare with [[Delayed fusion]] and the [per-trial rows](../lab/results/chain/draws.csv). If a real tracker already fuses an onboard [[IMU]], a second fusion pass must account for correlated information.

[Station reference](https://www.valvesoftware.com/en/index/base-stations) · [Tracker hardware](https://tundra-labs.github.io/tundra-tracker-docs/tracker_hardware/) · [[Packet clocks]]

[[Sweep observability]] reconstructs a moving receiver from idealized individual plane events, including the N3 phase fault in [[26 Receiver timing]].

[[Stationary returns]] separates measured inter-frame jitter, interval errors and recovery dispersion from a public data release.

[[Paired returns]] compares simultaneous instruments after optical recovery and finds 817.35 versus 5.41 mm between the same two placements. The study used a 2017 headset. It supplies a failure test to repeat on newer receivers.
