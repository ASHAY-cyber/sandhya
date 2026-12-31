"""python -B test.py selfcheck   scores the old Bangladesh evenings, which must match folder 19.   python -B test.py sealed   once, and only if the locked files are unchanged. See PLAN.md."""
import copy, hashlib, os, sys; sys.dont_write_bytecode = True
for v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS"): os.environ[v] = "1"
from concurrent.futures import ProcessPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(H); PART = sys.argv[1]; sys.argv = ["replay.py", ROOT]; sys.path.insert(0, os.path.join(ROOT, "17 Equal risk replay"))
import replay as R; from replay import np, K
M = "given firm miss over kwh no asked lent promise".split(); REF = np.datetime64("2020-05-01", "D").astype(int); B = 2000
PLANS = {"counts, no limit": ("count", 0), "counts, 90%": ("count", .9), "reader, no limit": ("model", 0), "reader, 90%": ("model", .9), "reader, 79%": ("model", .79)}
def load(part):
    z = np.load(os.path.join(H, "cache", "demand.npz")); D = {}
    for k in sorted({n.split("|")[1] for n in z.files if n.startswith(part + "|")}):
        s = {n.split("|", 2)[2]: z[n] for n in z.files if n.startswith(f"{part}|{k}|")}; s["Z"] = s["truth"] * K.LOAD; s["C"] = np.quantile(s["Z"][s["day"] < REF].max(1), .8); D[k] = s
    return D
def one(t):
    packs, cap, k, w = t; s = R.setup(k, w); c = copy.deepcopy(R.CONFIG)
    if cap: c["service"] = cap
    r = K.play(k, s, 24000 + w, "rule", packs, c, kind="test", seed_data=None); return np.stack([r[m] for m in M], 1)[s["day"] >= R.START]
def run(D, worlds):
    R.D = D; J = [(*p, k, w) for p in PLANS.values() for k in D for w in worlds]
    with ProcessPoolExecutor(14) as x: z = list(x.map(one, J, chunksize=1))
    n = len(worlds); it = iter(range(0, len(z), n)); return {p: [np.mean(z[i:i + n], 0) for k, i in zip(D, it)] for p in PLANS}
def score(D, O, keep=lambda d: d > 0):
    """Point estimate and week redraws of [kept, weakest, missed, overloaded, kWh above, refused, sets, promise], lines equal."""
    day = [s["day"][s["day"] >= R.START] for s in D.values()]; q = [keep(d) for d in day]; wk = [(d[a] + 3) // 7 for d, a in zip(day, q)]; u = np.unique(np.concatenate(wk)); g = np.random.default_rng(5); W = np.stack([np.ones(len(u))] + [np.bincount(g.integers(0, len(u), len(u)), None, len(u)) for _ in range(B)])
    def est(X):
        r = []
        for a, b, w in zip(X, q, wk): j = np.searchsorted(u, w); T = np.stack([np.bincount(j, v, len(u)) for v in a[b].T] + [np.bincount(j, None, len(u))], 1); s = W @ T; r.append(np.c_[s[:, :5] / s[:, 9:], s[:, 5:6] / s[:, 6:7], s[:, 7:9] / s[:, 9:]])
        return np.nanmean(r, 0)
    bare = np.mean([(s["Z"][s["day"] >= R.START][a].max(1) > s["C"]).mean() for s, a in zip(D.values(), q)]); return {n: est(O[n]) for n in PLANS}, bare, sum(map(sum, q))
def show(title, D, O, keep=lambda d: d > 0):
    E, bare, n = score(D, O, keep); print(f"\n{title}: {n} evenings; over the limit with no equipment on {100*bare:.1f}%\n{'':18}{'promise':>8}{'kept kW':>9}{'weakest':>9}{'missed%':>9}{'overload%':>10}{'above kWh':>10}{'refused%':>9}{'sets':>6}")
    for p, e in E.items(): e = e[0]; print(f"{p:18}{e[7]:8.1f}{e[0]:9.1f}{e[1]:9.1f}{100*e[2]:9.1f}{100*e[3]:10.2f}{e[4]:10.1f}{100*e[5]:9.2f}{e[6]:6.1f}")
    return E, bare
def gap(E, a, b, j, m=1): d = m * (E[a][:, j] - E[b][:, j]); return d[0], *np.quantile(d[1:], [.025, .975])
def main():
    if PART == "selfcheck": D = R.load(); show("Bangladesh, all evenings, draws 100 to 105", D, run(D, range(100, 106))); return
    out = os.path.join(H, "sealed-test.txt"); lock = [l.split("  ") for l in open(os.path.join(H, "FROZEN.sha256")).read().splitlines()]
    bad = [f for h, f in lock if hashlib.sha256(open(os.path.join(H, f), "rb").read()).hexdigest() != h]
    if bad or not lock: sys.exit(f"changed since the lock: {bad}")
    if os.path.exists(out) and os.path.getsize(out) > 0: sys.exit("already run once")
    sys.stdout = open(out, "w"); R.START = REF; T = range(200, 212); D = load("main"); O = run(D, T); E, bare = show("MAIN TEST, Bareilly and Mathura, May 2020 on", D, O); ok = lambda v: "PASS" if v else "FAIL"; f = lambda d: f"{d[0]:+.2f} ({d[1]:+.2f} to {d[2]:+.2f})"; r, c = "reader, 90%", "counts, 90%"
    m = 100 * E[r][:, 2]; lo, hi = np.quantile(m[1:], [.025, .975]); print(f"\n0. Strain: over the limit with no equipment on {100*bare:.1f}% of evenings   {ok(bare >= .1)}"); print(f"1. Promise missed on {m[0]:.1f}% of evenings ({lo:.1f} to {hi:.1f})   {ok(m[0] <= 10 and hi <= 15)}")
    d = gap(E, r, "reader, no limit", 2, 100); print(f"2. Misses, 90% limit minus no limit: {f(d)} points   {ok(d[0] <= -30 and d[2] < 0)}")
    a, b = gap(E, r, c, 0), gap(E, r, c, 2, 100); no = 100 * E[r][0, 5]; print(f"3. Reader minus counts: kept {f(a)} kW, missed {f(b)} points, refused {no:.2f}%   {ok(a[0] >= 2 and a[1] > 0 and b[2] <= 1 and no <= .5)}")
    d = gap(E, r, c, 3, 100); print(f"4. Overloaded evenings, reader minus counts: {f(d)} points   {ok(d[2] <= .5)}")
    print("\n--- Side checks, no marks ---"); hot = lambda d: np.isin(d.astype("datetime64[D]").astype("datetime64[M]").astype(int) % 12, (3, 4, 5))
    show("April to June", D, O, hot); [show({"f7": "Bareilly", "f8": "Mathura"}[k], {k: D[k]}, {p: [v[i]] for p, v in O.items()}) for i, k in enumerate(D)]
    for part, name in (("pooled", "Both cities' homes as one line"), ("fixed", "One fixed scale, heavy summers")): D = load(part); O = run(D, T); show(name, D, O); show(name + ", April to June", D, O, hot)
    sys.stdout.flush()
if __name__ == "__main__": main()
