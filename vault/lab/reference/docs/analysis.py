"""Score synchronized reference logs. Keep gaps distinct from errors on emitted samples."""
from collections import defaultdict
import csv
import math
import sys


def quantile(values, p):
    return sorted(values)[math.ceil(p * len(values)) - 1]


def stats(label, values):
    if values:
        parts = [f"P{p} {quantile(values, p/100):.3f}" for p in (50, 95, 99)]
        print(label, f"n={len(values)}", *parts, f"max {max(values):.3f}")


def vector(row, prefix, axes, suffix="_m"):
    values = [float(row[prefix + a + suffix]) for a in axes]
    if not all(map(math.isfinite, values)):
        raise ValueError("Nonfinite coordinate")
    return values


def rotation(row):
    q = vector(row, "q", "xyzw", "")
    r = vector(row, "reference_q", "xyzw", "")
    scale = math.hypot(*q) * math.hypot(*r)
    if not math.isfinite(scale) or scale < 1e-12:
        raise ValueError("Invalid quaternion")
    dot = sum(a*b for a, b in zip(q, r)) / scale
    return math.degrees(2 * math.acos(min(1., abs(dot))))


def measure(rows):
    rows.sort(key=lambda r: int(r["sample_time_ns"]))
    times = [int(r["sample_time_ns"]) for r in rows]
    if len(set(times)) != len(times):
        raise ValueError("Duplicate sample time within a trial")
    if any(r["valid"] not in ("0", "1") for r in rows):
        raise ValueError("Expected 0 or 1 for valid")
    valid = [r for r in rows if r["valid"] == "1"]
    print(f"availability {len(valid)}/{len(rows)}")
    stats("sample interval ms", [(b-a)/1e6 for a, b in zip(times, times[1:])])
    for key, label in [("arrival_time_ns", "arrival lag ms"), ("light_time_ns", "sample to light ms")]:
        delays = [(int(r[key])-int(r["sample_time_ns"]))/1e6 for r in valid if r.get(key)]
        if any(d < 0 for d in delays):
            raise ValueError("Negative delay. Check clock domains.")
        stats(label, delays)
    start = None
    gaps, resumed = [], []
    for t, row in zip(times, rows):
        if row["valid"] == "0" and start is None:
            start = t
        if row["valid"] == "1" and start is not None:
            gaps.append((t-start)/1e6)
            resumed.append(row)
            start = None
    stats("closed gaps ms", gaps)
    if start is not None:
        print(f"unresolved final gap >= {(times[-1]-start)/1e6:.3f} ms")
    if not valid:
        print("no valid pose")
        return
    tip = [1000*math.dist(vector(r, "tip_", "xyz"), vector(r, "reference_", "xyz")) for r in valid]
    stats("tip mm", tip)
    print(f"tip over 20 mm {sum(x>20 for x in tip)}/{len(valid)}")
    angles = [rotation(r) for r in valid if all(r.get(p+a) for p in ("q","reference_q") for a in "xyzw")]
    stats("rotation deg", angles)
    for group, label in [(valid, "wall"), (resumed, "first wall after gap")]:
        hits = [r for r in group if all(r.get(p+a+"_m") for p in ("hit_", "reference_hit_") for a in "uv")]
        print(f"matched {label} hits {len(hits)}/{len(group)}")
        stats(label+" mm", [1000*math.dist(vector(r, "hit_", "uv"), vector(r, "reference_hit_", "uv")) for r in hits])


if __name__ == "__main__":
    runs = defaultdict(list)
    with open(sys.argv[1], encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            runs[row["run_id"], row["object_id"], row["scenario"], row["calibration_id"]].append(row)
    if not runs:
        raise SystemExit("Empty log. Supply an independent reference.")
    for key, group in runs.items():
        print(*key)
        measure(group)
