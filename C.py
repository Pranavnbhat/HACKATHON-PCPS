from pathlib import Path
import subprocess, sys, tempfile, os, json, csv

merged_code = '''"""EventPro — Module C: Merged Event Analytics & 3 Core Graphs."""
import csv, json, os, sys
from collections import defaultdict
try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None

# --- Set your values here ---
EVENTS_FILE = ""         # CSV path from Modules A/D
REGS_FILE = ""           # JSON path from Modules B/D
OUTPUT_IMG = ""          # Output PNG path (blank = don't save)
LOW_CUTOFF = None        # % fill threshold for C.6 (e.g., 25)
CURRENCY = ""            # Currency symbol (e.g., "₹")
CONFIRMED_STATUS = ""    # Active status label in JSON
CANCELLED_STATUS = ""    # Cancelled status label in JSON
CSV_COLS = {}            # Map: id, name, date, venue, category, capacity
JSON_KEYS = {}           # Map: event_id, participant_id, name, contact, fee, status
SHOW_PLOTS = None        # True = show popup window, False = don't

def load_data(events_file, regs_file):
    events, regs = {}, defaultdict(list)
    if os.path.exists(events_file):
        with open(events_file, encoding="utf-8") as f:
            for row in csv.DictReader(f):
                eid = row[CSV_COLS["id"]].strip()
                events[eid] = {
                    "id": eid, "name": row[CSV_COLS["name"]].strip(),
                    "date": row[CSV_COLS["date"]].strip(),
                    "venue": row[CSV_COLS["venue"]].strip(),
                    "category": row[CSV_COLS["category"]].strip().title(),
                    "cap": int(row[CSV_COLS["capacity"]]),
                }
    else:
        print(f"Warning: {events_file} not found.")
    if os.path.exists(regs_file):
        try:
            with open(regs_file, encoding="utf-8") as f:
                records = json.load(f)
        except json.JSONDecodeError:
            print(f"Warning: {regs_file} is invalid JSON."); records = []
        for r in records:
            eid = r[JSON_KEYS["event_id"]].strip()
            if eid in events:
                regs[eid].append({
                    "pid": r[JSON_KEYS["participant_id"]].strip(),
                    "name": r[JSON_KEYS["name"]].strip(),
                    "contact": r[JSON_KEYS["contact"]].strip(),
                    "fee": float(r.get(JSON_KEYS["fee"], 0)),
                    "status": r.get(JSON_KEYS["status"], CONFIRMED_STATUS).strip().title(),
                })
    else:
        print(f"Warning: {regs_file} not found.")
    return events, regs

def analyze(events, regs, low_cutoff):
    rows, cats = [], defaultdict(int)
    ok, canc_lbl = CONFIRMED_STATUS.strip().title(), CANCELLED_STATUS.strip().title()
    for eid, ev in events.items():
        conf = [r for r in regs[eid] if r["status"] == ok]
        canc = [r for r in regs[eid] if r["status"] == canc_lbl]
        cnt, cap = len(conf), ev["cap"]
        rows.append({
            **ev, "count": cnt, "fill": (cnt / cap * 100) if cap > 0 else 0.0,
            "rev": sum(r["fee"] for r in conf), "canc_rev": sum(r["fee"] for r in canc),
        })
        cats[ev["category"]] += cnt
    by_pop = sorted(rows, key=lambda x: (-x["count"], -x["fill"], -x["rev"], x["date"], x["id"]))
    peak = max((x["count"] for x in rows), default=0)
    return {
        "rows": rows, "by_pop": by_pop, "top3": by_pop[:3], "peak": peak,
        "max_events": [x for x in rows if x["count"] == peak] if rows else [],
        "avg": round(sum(x["count"] for x in rows) / len(rows), 2) if rows else 0.0,
        "net_rev": sum(x["rev"] for x in rows), "canc_rev": sum(x["canc_rev"] for x in rows),
        "cats": dict(sorted(cats.items(), key=lambda kv: (-kv[1], kv[0]))),
        "low": sorted([x for x in rows if x["cap"] > 0 and x["fill"] < low_cutoff],
                      key=lambda x: (x["fill"], x["id"])),
        "cutoff": low_cutoff,
    }

def print_report(res):
    c = CURRENCY
    print("1. Top 3 Events:")
    for i, x in enumerate(res["top3"], 1):
        print(f"   #{i} {x['name']} ({x['id']}): {x['count']}/{x['cap']} ({x['fill']:.1f}%) | {c}{x['rev']:,.0f}")
    print(f"2. Total Revenue: {c}{res['net_rev']:,.2f} (Cancelled: {c}{res['canc_rev']:,.2f})")
    print("3. Max Participation:", [f"{x['name']} ({x['count']})" for x in res["max_events"]] or "None")
    print(f"4. Average per Event: {res['avg']:.2f}")
    print("5. Category-Wise:", res["cats"] or "None")
    print(f"6. Low Registration (< {res['cutoff']}%):")
    for x in res["low"]:
        tag = "no sign-ups yet" if x["count"] == 0 else "low"
        print(f"   {x['name']} ({x['id']}): {x['count']}/{x['cap']} ({x['fill']:.1f}%) [{tag}]")

def show_graphs(res, output_img, show):
    if plt is None:
        return print("Install matplotlib: pip install matplotlib")
    fig, axes = plt.subplots(1, 3, constrained_layout=True)
    if not res["rows"]:
        for ax in axes: ax.text(0.5, 0.5, "No data", ha="center", va="center")
    else:
        r_pop, c = res["by_pop"], CURRENCY
        axes[0].bar([x["name"] for x in r_pop], [x["count"] for x in r_pop])
        axes[0].axhline(res["avg"], linestyle="--", label=f"Avg: {res['avg']:.2f}")
        axes[0].set(title="1. Participation (Top 3, Max & Avg)", xlabel="Event", ylabel="Confirmed")
        axes[0].tick_params(axis="x", rotation=25); axes[0].legend()
        r_rev = sorted(res["rows"], key=lambda x: (-x["rev"], x["id"]))
        axes[1].bar([x["name"] for x in r_rev], [x["rev"] for x in r_rev])
        axes[1].set(title=f"2. Revenue (Net: {c}{res['net_rev']:,.0f})", xlabel="Event", ylabel=f"Revenue ({c})")
        axes[1].tick_params(axis="x", rotation=25)
        r_fill = sorted([x for x in res["rows"] if x["cap"] > 0], key=lambda x: (x["fill"], x["id"]))[::-1]
        axes[2].barh([f"{x['name']} ({x['count']}/{x['cap']})" for x in r_fill], [x["fill"] for x in r_fill])
        axes[2].axvline(res["cutoff"], linestyle="--", label=f"{res['cutoff']}% Cutoff")
        axes[2].set(title="3. Fill Rate % (Low Reg)", xlabel="Fill %", ylabel="Event"); axes[2].legend()
    if output_img: fig.savefig(output_img)
    plt.show() if show else plt.close(fig)

if __name__ == "__main__":
    required = {
        "EVENTS_FILE": EVENTS_FILE, "REGS_FILE": REGS_FILE, "LOW_CUTOFF": LOW_CUTOFF,
        "CONFIRMED_STATUS": CONFIRMED_STATUS, "CANCELLED_STATUS": CANCELLED_STATUS,
        "CSV_COLS": CSV_COLS, "JSON_KEYS": JSON_KEYS, "SHOW_PLOTS": SHOW_PLOTS,
    }
    missing = [k for k, v in required.items() if v in ("", None, {})]
    if missing:
        sys.exit(f"Fill in config values before running: {', '.join(missing)}")
    events, regs = load_data(EVENTS_FILE, REGS_FILE)
    res = analyze(events, regs, LOW_CUTOFF)
    print_report(res)
    show_graphs(res, OUTPUT_IMG, SHOW_PLOTS)
'''

out_path = Path("eventpro_module_c_merged.py")
out_path.write_text(merged_code, encoding="utf-8")

# Check line counts precisely
for name, p in [
    ("eventpro_module_c-v4_3.py (v4)", Path("eventpro_module_c-v4.py")),
    ("eventpro_module_c_2.py (simple)", Path("eventpro_module_c.py")),
    ("eventpro_module_c_merged.py", out_path),
]:
    lines = p.read_text(encoding="utf-8").splitlines()
    nb = [l for l in lines if l.strip()]
    nc = [l for l in nb if not l.strip().startswith("#")]
    print(f"{name:34s}: total={len(lines):3d}, non_blank={len(nb):3d}, non_comment={len(nc):3d}")

# Test 1: Unconfigured run should exit cleanly with message listing missing keys
res_unconf = subprocess.run([sys.executable, str(out_path)], capture_output=True, text=True)
print("\nTEST 1 (unconfigured):", res_unconf.returncode, repr(res_unconf.stderr.strip()), repr(res_unconf.stdout.strip()))

# Test 2: Populated config run in temp dir (checking real logic + graphs + empty dataset)
with tempfile.TemporaryDirectory() as tmp:
    tdir = Path(tmp)
    ev_p = tdir / "e.csv"
    rg_p = tdir / "r.json"
    img_p = tdir / "g.png"
    with ev_p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["event_id", "name", "date", "venue", "category", "max_capacity"])
        w.writerows([
            ["E1", "Alpha", "2027-01-10", "H1", "tech", 100],
            ["E2", "Beta", "2027-01-12", "H2", "Art", 50],
            ["E3", "Gamma", "2027-01-14", "H3", "Design", 80],
            ["E4", "Delta", "2027-01-16", "H4", "Science", 40],
        ])
    regs_data = (
        [{"event_id": "E1", "participant_id": f"P{i}", "name": "U", "contact_number": "1", "registration_fee": 100, "status": "Confirmed"} for i in range(90)]
        + [{"event_id": "E2", "participant_id": f"Q{i}", "name": "U", "contact_number": "1", "registration_fee": 50, "status": "Confirmed"} for i in range(40)]
        + [{"event_id": "E3", "participant_id": f"R{i}", "name": "U", "contact_number": "1", "registration_fee": 75, "status": "Confirmed"} for i in range(40)]
        + [{"event_id": "E1", "participant_id": "X1", "name": "U", "contact_number": "1", "registration_fee": 100, "status": "Cancelled"}]
        + [{"event_id": "E99", "participant_id": "G1", "name": "Ghost", "contact_number": "0", "registration_fee": 999, "status": "Confirmed"}]
    )
    rg_p.write_text(json.dumps(regs_data), encoding="utf-8")

    test_script = f'''
import os, importlib.util
os.environ["MPLBACKEND"] = "Agg"
spec = importlib.util.spec_from_file_location("m", "{out_path.resolve()}")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
m.EVENTS_FILE = r"{ev_p}"
m.REGS_FILE = r"{rg_p}"
m.OUTPUT_IMG = r"{img_p}"
m.LOW_CUTOFF = 25.0
m.CURRENCY = "₹"
m.CONFIRMED_STATUS = "Confirmed"
m.CANCELLED_STATUS = "Cancelled"
m.CSV_COLS = {{"id":"event_id","name":"name","date":"date","venue":"venue","category":"category","capacity":"max_capacity"}}
m.JSON_KEYS = {{"event_id":"event_id","participant_id":"participant_id","name":"name","contact":"contact_number","fee":"registration_fee","status":"status"}}
m.SHOW_PLOTS = False
ev, rg = m.load_data(m.EVENTS_FILE, m.REGS_FILE)
res = m.analyze(ev, rg, m.LOW_CUTOFF)
m.print_report(res)
m.show_graphs(res, m.OUTPUT_IMG, m.SHOW_PLOTS)
print("IMG EXISTS:", os.path.exists(m.OUTPUT_IMG))
# Also test empty
ev0, rg0 = m.load_data("missing.csv", "missing.json")
res0 = m.analyze(ev0, rg0, m.LOW_CUTOFF)
m.print_report(res0)
m.show_graphs(res0, r"{tdir / 'g0.png'}", False)
'''
    env = dict(**os.environ, MPLBACKEND="Agg")
    res2 = subprocess.run([sys.executable, "-c", test_script], cwd=tmp, env=env, capture_output=True, text=True)
    print("\nTEST 2 (populated + empty):", res2.returncode)
    print(res2.stdout)
    if res2.stderr:
        print("STDERR:", res2.stderr)

