"""Buat Figure 1 (ID & EN) beresolusi 300 DPI yang bersih dengan garis rata-rata per konteks dan label angka."""
import pathlib
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = pathlib.Path(__file__).resolve().parent.parent
d = pd.read_csv(R / "data" / "features_sentence.csv")
d["intl"] = (d.context == "international").astype(int)
bins = [10, 30, 50, 70, 90]
d["bin5"] = pd.cut(d.pos, np.linspace(0, 1, 6), include_lowest=True, labels=bins)

def make_fig(out_path, lang="en"):
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#444444", "axes.linewidth": 0.8})
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8), dpi=300)
    if lang == "en":
        panels = [("local_coh", "A. Local Coherence", "Cosine Similarity"),
                  ("global_coh", "B. Global Coherence", "Cosine Similarity"),
                  ("valence", "C. Affective Valence", "Valence Score (1-9)")]
        lbl_int, lbl_dom, lbl_ind = "International Mean (n = 6)", "Domestic Mean (n = 4)", "Individual speeches"
        xlab = "Relative Speech Position (%)"
    else:
        panels = [("local_coh", "A. Koherensi Lokal", "Kesamaan Kosinus"),
                  ("global_coh", "B. Koherensi Global", "Kesamaan Kosinus"),
                  ("valence", "C. Valence Afektif", "Skor Valence (1-9)")]
        lbl_int, lbl_dom, lbl_ind = "Rata-rata Internasional (n = 6)", "Rata-rata Domestik (n = 4)", "Pidato individual"
        xlab = "Posisi Relatif dalam Pidato (%)"

    # Hitung rata-rata dan SE tingkat pidato per konteks x bin
    sp_bin = d.groupby(["context", "speech_id", "bin5"], observed=True)[["local_coh", "global_coh", "valence"]].mean().reset_index()

    for ax, (col, title, ylab) in zip(axes, panels):
        # Garis individual samar di latar belakang
        for idx, (sid, g) in enumerate(d.groupby("speech_id")):
            s = g.groupby("bin5", observed=True)[col].mean()
            c = "#9ecae1" if g.intl.iloc[0] else "#fcae91"
            ax.plot(s.index.astype(int), s.values, color=c, alpha=0.35, lw=0.9, zorder=1,
                    label=lbl_ind if idx == 0 else None)

        # Ringkasan per konteks (speech-weighted mean +/- 1 SE)
        stats_ctx = {}
        for ctx, color, marker, ls, lbl in [
            ("international", "#1f77b4", "o", "-", lbl_int),
            ("domestic", "#d62728", "s", "--", lbl_dom),
        ]:
            sub = sp_bin[sp_bin.context == ctx].groupby("bin5", observed=True)[col]
            m = sub.mean()
            se = sub.std() / np.sqrt(sub.count())
            x = m.index.astype(int).values
            y = m.values
            stats_ctx[ctx] = (x, y)
            ax.fill_between(x, y - se.values, y + se.values, color=color, alpha=0.14, zorder=2)
            ax.plot(x, y, color=color, marker=marker, markersize=6, lw=2.4, ls=ls, label=lbl, zorder=4)

        # Tambahkan label angka tanpa saling bertumpuk
        xi, yi = stats_ctx["international"]
        xd, yd = stats_ctx["domestic"]
        ymin, ymax = ax.get_ylim()
        yrange = ymax - ymin
        ax.set_ylim(ymin - 0.08 * yrange, ymax + 0.08 * yrange)
        off = 0.045 * yrange

        for k in range(len(xi)):
            fmt = "{:.2f}" if col == "valence" else "{:.3f}"
            if yi[k] >= yd[k]:
                ax.text(xi[k], yi[k] + off, fmt.format(yi[k]), color="#124e78", fontsize=8.5,
                        fontweight="bold", ha="center", va="bottom", zorder=5)
                ax.text(xd[k], yd[k] - off, fmt.format(yd[k]), color="#991b1b", fontsize=8.5,
                        fontweight="bold", ha="center", va="top", zorder=5)
            else:
                ax.text(xi[k], yi[k] - off, fmt.format(yi[k]), color="#124e78", fontsize=8.5,
                        fontweight="bold", ha="center", va="top", zorder=5)
                ax.text(xd[k], yd[k] + off, fmt.format(yd[k]), color="#991b1b", fontsize=8.5,
                        fontweight="bold", ha="center", va="bottom", zorder=5)

        ax.set_title(title, fontsize=11.5, fontweight="bold", pad=8)
        ax.set_xlabel(xlab, fontsize=10)
        ax.set_ylabel(ylab, fontsize=10)
        ax.set_xticks(bins)
        ax.grid(True, linestyle=":", alpha=0.45, zorder=0)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    handles, labels = axes[0].get_legend_handles_labels()
    # Urutkan legenda: Int, Dom, Individual
    order = [1, 2, 0]
    fig.legend([handles[i] for i in order], [labels[i] for i in order],
               loc="upper center", ncol=3, frameon=False, fontsize=10, bbox_to_anchor=(0.5, 1.02))
    plt.tight_layout(rect=[0, 0, 1, 0.92])
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Saved:", out_path)

def make_fig2(out_path, lang="en"):
    """Figure 2: Perbandingan Internasional vs Domestik pada 5 ukuran tingkat pidato (N=10)."""
    import itertools
    plt.rcParams.update({"font.size": 9.5, "axes.edgecolor": "#444444", "axes.linewidth": 0.8})
    sp = d.groupby("speech_id").agg(
        intl=("intl", "first"),
        local_coh=("local_coh", "mean"),
        global_coh=("global_coh", "mean"),
        valence=("valence", "mean"),
        arousal=("arousal", "mean"),
        dominance=("dominance", "mean"),
    ).reset_index()

    if lang == "en":
        vars_meta = [
            ("local_coh", "Local\nCoherence", "Cosine Sim."),
            ("global_coh", "Global\nCoherence", "Cosine Sim."),
            ("valence", "Valence", "Score (1-9)"),
            ("arousal", "Arousal", "Score (1-9)"),
            ("dominance", "Dominance", "Score (1-9)"),
        ]
        xlabels = ["Int.\n(n=6)", "Dom.\n(n=4)"]
        lbl_int, lbl_dom = "International (n = 6)", "Domestic (n = 4)"
    else:
        vars_meta = [
            ("local_coh", "Koherensi\nLokal", "Kos. Sim."),
            ("global_coh", "Koherensi\nGlobal", "Kos. Sim."),
            ("valence", "Valence", "Skor (1-9)"),
            ("arousal", "Arousal", "Skor (1-9)"),
            ("dominance", "Dominance", "Skor (1-9)"),
        ]
        xlabels = ["Int.\n(n=6)", "Dom.\n(n=4)"]
        lbl_int, lbl_dom = "Internasional (n = 6)", "Domestik (n = 4)"

    fig, axes = plt.subplots(1, 5, figsize=(15.5, 4.2), dpi=300)
    rng = np.random.default_rng(42)
    for ax, (col, title, ylab) in zip(axes, vars_meta):
        y = sp[col].values; lab = sp.intl.values
        obs = y[lab == 1].mean() - y[lab == 0].mean()
        diffs = [y[list(idx)].mean() - np.delete(y, list(idx)).mean() for idx in itertools.combinations(range(len(y)), lab.sum())]
        p_perm = (np.abs(diffs) >= abs(obs) - 1e-12).mean()

        for g_val, xpos, color, marker, lbl in [(1, 0, "#1f77b4", "o", lbl_int), (0, 1, "#d62728", "s", lbl_dom)]:
            vals = sp.loc[sp.intl == g_val, col].values
            jit = rng.uniform(-0.10, 0.10, size=len(vals))
            ax.scatter(np.full_like(vals, xpos, dtype=float) + jit, vals, color=color, alpha=0.45, s=36, zorder=2)
            m = vals.mean(); se = vals.std(ddof=1) / np.sqrt(len(vals))
            ax.errorbar(xpos, m, yerr=se, fmt=marker, color=color, markersize=7.5, capsize=4, lw=2.0, zorder=4,
                        label=lbl if col == "local_coh" else None)
            fmt_s = "{:.3f}"
            ax.text(xpos, m + se + 0.03 * (sp[col].max() - sp[col].min() + 0.05), fmt_s.format(m),
                    color=color, fontsize=8.5, fontweight="bold", ha="center", va="bottom", zorder=5)

        ymin, ymax = ax.get_ylim()
        yr = ymax - ymin
        ax.set_ylim(ymin - 0.05 * yr, ymax + 0.14 * yr)
        p_txt = "p < .001" if p_perm < 0.001 else f"p = {p_perm:.3f}".replace("0.", ".")
        ax.set_title(f"{title}\n({p_txt})", fontsize=10, fontweight="bold", pad=6)
        ax.set_xticks([0, 1]); ax.set_xticklabels(xlabels, fontsize=9)
        ax.set_xlim(-0.45, 1.45)
        ax.set_ylabel(ylab, fontsize=8.5)
        ax.grid(True, axis="y", linestyle=":", alpha=0.45)
        ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=2, frameon=False, fontsize=10, bbox_to_anchor=(0.5, 1.04))
    plt.tight_layout(rect=[0, 0, 1, 0.92])
    plt.savefig(out_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Saved:", out_path)

if __name__ == "__main__":
    make_fig(R / "results" / "lintasan.png", lang="id")
    make_fig(R / "results" / "lintasan_en.png", lang="en")
    make_fig2(R / "results" / "perbandingan_konteks.png", lang="id")
    make_fig2(R / "results" / "perbandingan_konteks_en.png", lang="en")
