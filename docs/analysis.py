"""Score a synchronized bench log. An empty log is never a successful trial."""
import csv, sys, math
from collections import defaultdict
def measure(rows):
    rows.sort(key=lambda row:int(row["sample_time_ns"]))
    valid=[r for r in rows if r["valid"]=="1"]
    print(f"availability {len(valid)}/{len(rows)}")
    if not valid:
        print("no valid pose")
        return
    def xyz(r,stem,axes):
        values=[float(r[stem+a+"_m"]) for a in axes]
        if not all(map(math.isfinite,values)):raise ValueError("Nonfinite coordinate")
        return values
    def stats(name,values):
        values.sort()
        print(f"{name}  P95 {values[math.ceil(.95*len(values))-1]:.3f}  max {values[-1]:.3f}")
    stats("tip mm",[1000*math.dist(xyz(r,"tip_","xyz"),xyz(r,"reference_","xyz")) for r in valid])
    hits=[r for r in valid if all(r[key] for key in ["hit_u_m","hit_v_m","reference_hit_u_m","reference_hit_v_m"])]
    print(f"matched wall hits {len(hits)}/{len(rows)}")
    if hits:stats("wall mm",[1000*math.dist(xyz(r,"hit_","uv"),xyz(r,"reference_hit_","uv")) for r in hits])
    stats("arrival lag ms",[(int(r['arrival_time_ns'])-int(r['sample_time_ns']))/1e6 for r in rows])
    if len(rows)>1:stats("sample interval ms",[(int(b["sample_time_ns"])-int(a["sample_time_ns"]))/1e6 for a,b in zip(rows,rows[1:])])
if __name__=="__main__":
    runs=defaultdict(list)
    with open(sys.argv[1],encoding='utf-8-sig') as f:
        for row in csv.DictReader(f): runs[row['run_id'],row['object_id'],row['scenario']].append(row)
    if not runs:raise SystemExit("Empty log. Supply an independent reference.")
    for k,group in runs.items():print(*k);measure(group)
