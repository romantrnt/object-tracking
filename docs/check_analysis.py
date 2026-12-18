"""Synthetic fixture for the log scorer. No hardware observations."""
import contextlib
import io
from pathlib import Path
from analysis import measure, quantile

keys = Path(__file__).with_name("observations.csv").read_text().strip().split(",")
rows = []
for i in range(6):
    t = i*1000000
    row = dict.fromkeys(keys, "0")
    row.update(valid=str(int(i in (0, 3, 4))), sample_time_ns=str(t),
               arrival_time_ns=str(t+1000000), light_time_ns=str(t+5000000),
               reference_qw="1", qw="-1", tip_x_m=".021" if i==3 else ".020",
               hit_v_m=".031" if i==3 else "0")
    rows.append(row)
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    measure(rows)
for expected in ("availability 3/6","tip over 20 mm 1/3","closed gaps ms n=1 P50 2.000",
                 "unresolved final gap >= 0.000", "rotation deg n=3 P50 0.000",
                 "first wall after gap mm n=1 P50 31.000","sample to light ms n=3 P50 5.000"):
    assert expected in buf.getvalue(), buf.getvalue()
assert quantile(range(1,101),.99)==99
print("Reference log fixture passed")
