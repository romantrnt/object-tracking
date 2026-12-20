*Instrument   /   Boundary to the renderer*   ·   [[27 Drawing test]]

# A fresh message can still be unfit to draw

The pinned single-instrument example has no visit number. For simultaneous output use [[Device identity]] and [[Two independent outputs]].

The [project contract, p. 22](https://github.com/romantrnt/object-tracking/blob/5e98fcf37e4c6dd621b0ee91a004971c18347181/dist/Object-Tracking-EN.pdf#page=22) supplies the payload. The [OSC 1.0 specification](https://opensoundcontrol.stanford.edu/spec-1_0.html) defines its byte encoding. The [receiver](../lab/src/output.py) is an offline implementation of one application profile. Neither TouchDesigner nor a physical device is attached.

| Offset, bytes | Content | Example |
|---:|---|---|
| 0 | Address, zero-padded | `/object/1/pose` |
| 16 | OSC type tags | `,iiifffffffiiif` |
| 32 | Index, seconds, microseconds | 42, 12, 50000 |
| 44 | Tip X, Y, Z in m | 5, 5.18, 1.5 |
| 56 | Quaternion x, y, z, w | 0, 0, 0, 1 |
| 72 | Validity, trigger, stroke ID | 1, 1, 7 |
| 84 | Estimated tip error in mm | 8.0 |

The [example](../lab/results/output/example.osc) is 88 bytes. The [stream](../lab/results/output/poses.oscstream) contains 420 messages, each prefixed by its four-byte big-endian length. All payload words are big-endian int32 or float32. For the known example, recover the centre $(5,5,1.5)$ and wall XZ $(5,1.5)$ m using [[Frames and units]]. The [tests](../lab/tests/test_output.py) include a reversed ray, a nonfinite float, a malformed timestamp, a truncated packet and both signs of a quaternion.

## Receiver policy

The host and sender have one aligned session clock. Enforce alignment before enabling age checks, as in [[Clock alignment]]. The packet contains no session UUID. A real transport must exclude previous-session traffic before resetting the receiver. A reset clears sequence tracking on both sides. The host monotonic clock continues to advance.

- Ignore older or duplicate sequence numbers. Break continuity on a sequence gap or a changed stroke ID.
- Clear an active stroke if no fresh timestamp arrives within 40 ms. A separate clock tick drives the watchdog. Test this while the sender is silent.
- Require validity, trigger down, finite forward intersection and a known quality between 0 and 20 mm. A value of −1 disables precision drawing. This replay supplies the filter’s tip RMS estimate. It cannot bound the true maximum or the wall miss.
- Here the sender clears validity above 80 ms of optical age. A new segment can start at the next qualified sample. [[Release rule]] evaluates why the product may need a stronger requirement.

![[stroke.svg]]

*Fig. O1 · Left, draw zero with clean radio, a 2 ms transport, scripted trigger changes, an unknown quality and nine missing packets. Five red starts survive. Right, a distinct visible-path experiment with a 30 ms display horizon.*

The replay times out at 1.032 s and restarts at 1.092 s. Segment 5 begins at 3.512 s. The [ledger](../lab/results/output/receiver.csv) retains all suppressed times. The [184 completed cubics](../lab/results/output/curves.csv) never join two segments. Their endpoint tangents may use the next known point. The live test in [[Display prediction]] scores only causal endpoints.

For a future [OSC In CHOP](https://docs.derivative.ca/OSC_In_CHOP) integration, first check that sample boundaries, integer precision and axis order survive the chosen receiver. Test invalidity, session reset and stalled input with the [fixture](../lab/results/output/audit.json) before drawing. A separate transport carries hardware observations, see [[MCAP files]].

## Scope

This historical address covers one instrument. [[72 Which instrument came back]] adds a stable physical identity on every result and separates sequence and stroke state for each visit. The old payload alone cannot satisfy that contract.
