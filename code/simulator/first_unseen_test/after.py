"""python -B after.py   Written after the locked result, so it explains and proves nothing. Where do the reader's missed promises come from?"""
import sys; sys.dont_write_bytecode = True; sys.argv = ["test.py", "after"]
import test as T, copy; from test import np, R, K
R.START = T.REF
def one(t):
    k, w, kind, cap = t; s = R.setup(k, w)
    if kind in ("no strain", "neither"): s["C"] = 1e6
    if kind in ("no breakdowns", "neither"): s["world"]["fail"] = np.full_like(s["world"]["fail"], 99)
    c = copy.deepcopy(R.CONFIG); c["service"] = cap; r = K.play(k, s, 24000 + w, "rule", "model", c, kind="test", seed_data=None); q = s["day"] >= R.START; f = (s["world"]["fail"][q] < 12).any(1); tight = s["Z"][q].max(1) > s["C"]; m = r["miss"][q]
    return [m.mean(), f.mean(), (m * f).mean(), (m * ~f * tight).mean(), (m * ~f * ~tight).mean(), r["given"][q].mean(), r["over"][q].mean()]
if __name__ == "__main__":
    R.D = T.load("main"); V = [("as tested", c) for c in (.9, .875, .85, .825, .8)] + [(k, .9) for k in ("no breakdowns", "no strain", "neither")]
    with T.ProcessPoolExecutor(14) as x: z = np.array(list(x.map(one, [(k, w, *v) for v in V for k in R.D for w in range(200, 212)]))).reshape(len(V), -1, 7).mean(1)
    print(f"{'':24}{'missed%':>8}{'kept kW':>9}{'overload%':>10}   misses split: surprise breakdown before 21:00 / else line over its limit / else calm evening")
    for (n, c), a in zip(V, z): print(f"{n + f', {c:.1%}':24}{100*a[0]:8.1f}{a[5]:9.1f}{100*a[6]:10.1f}   {100*a[2]:.1f} / {100*a[3]:.1f} / {100*a[4]:.1f}")
    print(f"evenings with a surprise breakdown before 21:00: {100*z[0][1]:.1f}%")
    for part in ("main", "fixed"):
        D = T.load(part); print("\n" + part + ": how far evenings go over the limit with no equipment, from May 2020")
        for k, s in D.items(): e = np.maximum(0, s["Z"][s["day"] >= T.REF] - s["C"]); h = e.max(1) > 0; print(f"  {k}: on {100*h.mean():.0f}% of evenings; on those, median {np.median(e.max(1)[h]):.0f} kW and {np.median(e.sum(1)[h]/4):.0f} kWh, worst tenth above {np.quantile(e.max(1)[h],.9):.0f} kW and {np.quantile(e.sum(1)[h]/4,.9):.0f} kWh. Limit {s['C']:.0f} kW")
