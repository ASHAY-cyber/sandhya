"""python -B prepare.py   Turns the CEEW meter files into evening demand and simple-rule forecasts: cache/demand.npz. Describes the data; scores no plan.
City load = mean kW per home over homes that have power (volts above zero). A home counts in a quarter-hour with at least 3 of its 5 readings; a quarter-hour counts with at least 15 homes.
The steps after that are folder 16's own code: load in units of the usual evening load of the past 28 days, and the five-day rule at 17:45 and 18:45."""
import glob, os, sys; sys.dont_write_bytecode = True
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "..", "13 Sunset planner test")); import forecast as F
CITY = {"f7": "BR", "f8": "MH"}; LEAST = 15; REF = np.datetime64("2020-05-01", "D").astype(int)
def panel():
    """Quarter-hour kW of every home: rows are quarter-hours since 1 May 2019, columns are homes."""
    o = []
    for f in sorted(glob.glob(os.path.join(H, "data", "*.csv"))):
        d = pd.read_csv(f, names=["t", "kwh", "v", "a", "hz", "m"], header=0, usecols=["t", "kwh", "v", "m"], parse_dates=["t"]); d = d[d.v > 0]; g = d.groupby([d.t.dt.floor("15min"), "m"]).kwh.agg(["mean", "size"]); o.append((g["mean"] * 20)[g["size"] >= 3])
    p = pd.concat(o); assert not p.index.duplicated().any(); p = p.unstack(); return p.reindex(pd.date_range("2019-05-01", "2021-10-31 23:45", freq="15min"))
def line(p):
    n = p.notna().sum(axis=1); return p.mean(axis=1).where(n >= LEAST).to_numpy()
def evenings(y, fixed=False):
    """Folder 16's `simple` for the rule. fixed: one scale for all time (mean evening before May 2020) instead of the past 28 days."""
    t = (np.datetime64("2019-05-01T00:00") - np.datetime64("1970-01-01T00:00")).astype(int) + 15 * np.arange(len(y)); S = {}; old = F.LAST
    for T in (70, 74):
        F.LAST = T; s = F.days(t, y, {}, {})
        if fixed: a = s["Y"][s["day"] < REF][:, 72:]; s["ev"] = np.full(len(s["Y"]), np.nanmean(a)); s["z"] = s["Y"] / s["ev"][:, None]
        s["rule"], _ = F.rule(s, **F.RULE); s["ok"] = np.isfinite(s["rule"]).all(1) & np.isfinite(s["z"][:, T]); s["full"] = s["ok"] & np.isfinite(s["z"][:, 72:]).all(1); S[T] = s
    F.LAST = old; a, b = S[70], S[74]; q = np.where(a["full"] & b["ok"])[0]
    return {"day": a["day"][q], "truth": a["z"][q][:, 72:], "rule|70": a["rule"][q], "rule|74": b["rule"][q] * (b["ev"][q] / a["ev"][q])[:, None]}
def noise(p):
    """Share of quarter-hour wobble that comes from having few homes: two random halves of the homes, half their difference, against the evening mean."""
    e = p[p.index.hour >= 18]; e = e[e.notna().sum(axis=1) >= LEAST]; r = []
    for i in range(20): c = np.random.default_rng(i).permutation(e.shape[1]); k = len(c) // 2; d = (e.iloc[:, c[:k]].mean(axis=1) - e.iloc[:, c[k:]].mean(axis=1)) / 2; r.append(d.std() / e.stack().mean())
    d = e.mean(axis=1); return np.mean(r), (d.diff()[d.index.hour > 18].std() / d.mean())
if __name__ == "__main__":
    P = panel(); o = {}; C = {k: P[[c for c in P if c.startswith(v)]] for k, v in CITY.items()}; both = P.loc["2019-08-01":"2021-02-20"].reindex(P.index)
    L = {"main|f7": (line(C["f7"]), 0), "main|f8": (line(C["f8"]), 0), "pooled|f9": (line(both.where(both.notna().sum(axis=1) >= 40)), 0), "fixed|f7": (line(C["f7"]), 1), "fixed|f8": (line(C["f8"]), 1)}
    for n, (y, fx) in L.items():
        s = evenings(y, fx); [o.__setitem__(n + "|" + a, v) for a, v in s.items()]; d = s["day"]; print(n, "history evenings", (d < REF).sum(), "scored", (d >= REF).sum(), "of them April to June", (np.isin(d[d >= REF].astype("datetime64[D]").astype("datetime64[M]").astype(int) % 12, (3, 4, 5))).sum(), d[[0, -1]].astype("datetime64[D]"))
    for k in C: a, b = noise(C[k]); print(k, CITY[k], "homes", C[k].shape[1], f"few-homes noise {100*a:.0f}% of the evening mean, quarter-hour step {100*b:.0f}%")
    m = pd.DataFrame({CITY[k]: pd.Series(line(C[k]), P.index)[P.index.hour >= 18].resample("MS").mean() for k in C}); print("mean evening kW per home\n", m.round(2).T.to_string())
    np.savez_compressed(os.path.join(H, "cache", "demand.npz"), **o)
