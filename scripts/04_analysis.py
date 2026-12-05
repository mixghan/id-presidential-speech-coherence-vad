"""Analisis inferensial (padanan Python dari 03_analysis.R). Studi percontohan N=8: laporkan CI, bukan klaim konfirmatori.
Keluaran: results/*.txt dan results/*.png
"""
import pathlib, itertools, warnings
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
warnings.filterwarnings("ignore")

R = pathlib.Path(__file__).resolve().parent.parent
OUT = R / "results"; OUT.mkdir(exist_ok=True)
d = pd.read_csv(R / "data" / "features_sentence.csv")
d["logn"] = np.log(d.n_sent)
d["intl"] = (d.context == "international").astype(int)
d["pos2"] = (d.pos - .5) ** 2
log = []
def P(*a):
    s = " ".join(str(x) for x in a); print(s); log.append(s)

def lmm(formula, data, label):
    m = smf.mixedlm(formula, data, groups=data["speech_id"]).fit(reml=True)
    ci = m.conf_int().loc[[i for i in m.params.index if i not in ("Group Var",)]]
    t = pd.DataFrame({"est": m.params, "se": m.bse, "lo": ci[0], "hi": ci[1], "p": m.pvalues}).loc[ci.index].round(3)
    P(f"\n== {label} (n_kalimat={len(data)}, n_pidato={data.speech_id.nunique()}) ==\n{formula}\n{t}")
    return m

def perm_test(g, col):
    """Uji permutasi pada rata-rata per pidato: internasional vs domestik."""
    y = g[col].values; lab = g.intl.values; obs = y[lab == 1].mean() - y[lab == 0].mean()
    n1 = lab.sum(); diffs = []
    for idx in itertools.combinations(range(len(y)), n1):
        m = np.zeros(len(y), bool); m[list(idx)] = True
        diffs.append(y[m].mean() - y[~m].mean())
    diffs = np.array(diffs)
    return obs, (np.abs(diffs) >= abs(obs) - 1e-12).mean(), len(diffs)

# ---- Tingkat pidato (unit independen, n=8)
sp = d.groupby("speech_id").agg(intl=("intl", "first"), n=("sent_idx", "count"),
        local=("local_coh", "mean"), glob=("global_coh", "mean"),
        V=("valence", "mean"), A=("arousal", "mean"), D=("dominance", "mean")).reset_index()
P("== UJI PERMUTASI (rata-rata per pidato; 5 internasional vs 3 domestik) ==")
for c in ["local", "glob", "V", "A", "D"]:
    o, p, k = perm_test(sp, c); P(f"{c:6s} selisih(int-dom)={o:+.3f}  p_perm={p:.3f}  ({k} permutasi; p minimum yang mungkin = {2/k:.3f})")

# ---- Model campuran (kalimat dalam pidato)
dc = d.dropna(subset=["local_coh"])
lmm("local_coh ~ intl + logn", dc, "Koherensi lokal ~ konteks + log(n)")
lmm("global_coh ~ intl + logn", d, "Koherensi global ~ konteks + log(n)")
lmm("local_coh ~ intl", dc[dc.speech_id != 8], "SENSITIVITAS tanpa pidato 8: koherensi lokal")
lmm("global_coh ~ intl", d[d.speech_id != 8], "SENSITIVITAS tanpa pidato 8: koherensi global")
dv = d[(d.coverage > 0.2) & d.valence.notna()]
for v in ["valence", "arousal", "dominance"]:
    lmm(f"{v} ~ intl + logn", dv, f"{v} ~ konteks + log(n) (cakupan>0.2)")
# Posisi: efek linear + kuadratik (pendekatan sederhana pengganti GAMM)
lmm("local_coh ~ pos + pos2", dc, "Posisi -> koherensi lokal")
lmm("global_coh ~ pos + pos2", d, "Posisi -> koherensi global")
lmm("valence ~ pos + pos2", dv, "Posisi -> valence")
# RQ4
d4 = d.sort_values(["speech_id", "sent_idx"]).copy()
d4["d_ar"] = d4.groupby("speech_id").arousal.diff().abs()
d4 = d4.dropna(subset=["d_ar", "local_coh"])
lmm("d_ar ~ local_coh", d4, "RQ4: |delta arousal| ~ koherensi lokal")

# ---- Grafik
d["bin"] = pd.cut(d.pos, np.linspace(0, 1, 6), include_lowest=True, labels=[10, 30, 50, 70, 90])
fig, ax = plt.subplots(1, 3, figsize=(14, 4))
for k, (col, t) in enumerate([("local_coh", "Koherensi lokal"), ("global_coh", "Koherensi global"), ("valence", "Valence")]):
    for sid, g in d.groupby("speech_id"):
        s = g.groupby("bin", observed=True)[col].mean()
        ax[k].plot(s.index.astype(int), s.values, color="tab:blue" if g.intl.iloc[0] else "tab:red",
                   alpha=.55, lw=1 + (sid == 8)); 
    mean = d.groupby("bin", observed=True)[col].mean()
    ax[k].plot(mean.index.astype(int), mean.values, "k", lw=3)
    ax[k].set_title(t); ax[k].set_xlabel("Posisi dalam pidato (%)")
ax[0].plot([], [], color="tab:blue", label="Internasional"); ax[0].plot([], [], color="tab:red", label="Domestik")
ax[0].legend(); plt.tight_layout(); plt.savefig(OUT / "lintasan.png", dpi=150)
(OUT / "hasil_inferensial.txt").write_text("\n".join(log), encoding="utf-8")
print("\nTersimpan di", OUT)
