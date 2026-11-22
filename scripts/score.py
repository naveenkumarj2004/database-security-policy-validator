import sys, re, pathlib
d = pathlib.Path(sys.argv[1])
U3 = ["emp_alice","emp_bob","emp_dave"]
exp = {
 "c1": set(), "c2": set(),
 "m1": {f"denied|{u}|employees|salary" for u in U3},
 "m2": {f"rows|{u}|employees|" for u in U3},
 "m3": {f"rows|{u}|customers|" for u in U3+["mgr_carol","mgr_erin"]},
 "m4": {"masked|aud_grace|employees_masked|email_masked"},
 "m5": {"denied|aud_grace|employees_masked|salary"},
 "m6": {f"rows|{u}|employees_masked|" for u in U3},
 "m7": {"rows|hr_frank|employees|"},
 "m8": {"rows|mgr_carol|employees|","rows|mgr_erin|employees|","rows|mgr_carol|customers|","rows|mgr_erin|customers|"},
 "m9": set(),
 "m10": {f"function|{u}|department_of|execute" for u in U3},
}
OVER = {"m7","m8"}   # over-restriction (availability), not leaks
def parse(f):
    res = {}; err = 0; secs = None
    for line in f.read_text().splitlines():
        p = line.split()
        if not p: continue
        if p[0] in ("PASS","VIOLATION","ERROR"):
            st, chk, user, tbl = p[0], p[1], p[2], p[3]
            tgt = p[4] if chk != "rows" else ""
            res[f"{chk}|{user}|{tbl}|{tgt}"] = st
        m = re.search(r"\(([\d.]+)s\)", line)
        if m: secs = float(m.group(1))
    return res, secs
def score(leaks_only):
    T = dict(TP=0,FP=0,FN=0,TN=0); errs = 0; excl = 0; times = []
    for s in exp:
        res, secs = parse(d/f"{s}.txt"); times.append(secs)
        assert len(res) == 78, (s, len(res))
        for cid, st in res.items():
            if leaks_only and s in OVER and cid in exp[s]:
                excl += 1; continue
            if st == "ERROR": errs += 1; continue
            gt = cid in exp[s]; tool = st == "VIOLATION"
            T["TP" if gt and tool else "FP" if tool else "FN" if gt else "TN"] += 1
    return T, errs, excl, times
# per-scenario mismatches
for s in exp:
    res,_ = parse(d/f"{s}.txt")
    got = {c for c,st in res.items() if st=="VIOLATION"}
    print(s, "expected", len(exp[s]), "got", len(got), "missed:", sorted(exp[s]-got), "extra:", sorted(got-exp[s]))
for name, lo in (("ALL MISTAKES", False), ("LEAKS ONLY", True)):
    T, errs, excl, times = score(lo)
    tp,fp,fn,tn = T["TP"],T["FP"],T["FN"],T["TN"]
    div = lambda a,b: a/b if b else float("nan")
    print(f"\n{name}: {T} total={tp+fp+fn+tn} errors={errs} excluded={excl}")
    print(f"  precision={div(tp,tp+fp):.3f} recall={div(tp,tp+fn):.3f} FPR={div(fp,fp+tn):.3f}")
print("\ntimes:", times, "mean=%.3f" % (sum(times)/len(times)), "max=", max(times))
