"""
Baseline runs. s = 2H = 2 mm, N = 100, wall (A).
iPP: M0', M1, M2, M3 ; PC: M1, M2 (for PC M0' = M1 and M3 = M2, because dH = 0)
Outputs: results/baseline_table.csv, figures/F1..F4
"""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # outputs go to ../results and ../figures

import numpy as np, csv, os
from plotstyle import plt, COL, LS, LBL, INK, INK2
from materials import Material
from solver import solve

H, N, T_END, DT_SAVE = 1.0e-3, 100, 16.0, 0.01
x = np.linspace(0, H, N + 1)
os.makedirs("../results", exist_ok=True)
C = 273.15
runs = {"iPP": ["M1", "M2", "M3", "M0p"], "PC": ["M1", "M2"]}
out, hist = [], {}

for mat, models in runs.items():
    for mdl in models:
        m = Material(mat, mdl)
        ts = np.round(np.arange(0, T_END + 1e-9, DT_SAVE), 6)
        r = solve(m, H=H, N=N, t_end=T_END, save_times=list(ts[1:]))
        tt = np.array([0.0] + sorted(r["saved"]))
        TT = np.array([np.full(N + 1, m.T_melt)] + [r["saved"][k] for k in sorted(r["saved"])])
        TT[0, -1] = m.T_w
        hist[(mat, mdl)] = (tt, TT, m)
        rate_c = np.gradient(TT[:, 0], tt)                      # centre cooling rate [K/s]
        out.append(dict(material=mat, model=mdl, t_center=r["t_center"], t_avg=r["t_avg"],
                        max_center_rate=-rate_c.min(), dt=r["dt"], energy_err=r["energy_error"]))

# ---- table ----
ref = {o["material"]: o for o in out if o["model"] == "M1"}
with open("../results/baseline_table.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["material", "model", "t_eject_centre_s", "t_eject_mean_s", "diff_vs_M1_centre_%",
                "max_centre_cooling_rate_C_s", "energy_error"])
    print(f"{'':4s}{'model':5s}{'t_centre':>9s}{'t_mean':>8s}{'vs M1':>8s}{'max rate':>9s}")
    for o in out:
        d = 100 * (o["t_center"] - ref[o["material"]]["t_center"]) / ref[o["material"]]["t_center"]
        w.writerow([o["material"], o["model"], f"{o['t_center']:.3f}", f"{o['t_avg']:.3f}", f"{d:+.1f}",
                    f"{o['max_center_rate']:.1f}", f"{o['energy_err']:.1e}"])
        print(f"{o['material']:4s}{o['model']:5s}{o['t_center']:9.3f}{o['t_avg']:8.3f}{d:+7.1f}%{o['max_center_rate']:9.1f}")

# ---- F1: centre cooling curves ----
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0), sharey=False)
for ax, mat in zip(axes, runs):
    for mdl in runs[mat]:
        tt, TT, m = hist[(mat, mdl)]
        ax.plot(tt, TT[:, 0] - C, LS[mdl], color=COL[mdl], label=LBL[mdl])
    ax.axhline(m.T_eject - C, color=INK2, lw=0.8)
    ax.text(T_END, m.T_eject - C + 3, r"$T_{eject}$", ha="right", color=INK2, fontsize=8)
    ax.axhline(m.T_w - C, color=INK2, lw=0.8, ls=(0, (2, 2)))
    ax.text(0.2, m.T_w - C + 3, r"$T_w$", ha="left", color=INK2, fontsize=8)
    ax.set_title(f"{mat}: centre temperature (s = 2 mm)", fontsize=9, color=INK)
    ax.set_xlabel("t [s]"); ax.set_xlim(0, T_END)
    ax.legend(loc="upper right", bbox_to_anchor=(1, 0.88))
axes[0].set_ylabel(r"$T(0,t)$ [°C]")
fig.tight_layout(); fig.savefig("../figures/F1_center_cooling.png")

# ---- F2: temperature profiles (full model) ----
times = [0.25, 0.5, 1, 2, 4, 8]
blues = plt.get_cmap("Blues")(np.linspace(0.35, 0.95, len(times)))
fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.0))
for ax, (mat, mdl) in zip(axes, [("iPP", "M3"), ("PC", "M2")]):
    tt, TT, m = hist[(mat, mdl)]
    for c, tk in zip(blues, times):
        i = np.argmin(abs(tt - tk))
        ax.plot(x * 1e3, TT[i] - C, color=c, lw=1.6, label=f"t = {tk:g} s")
    ax.axhline(m.Ttr - C, color=INK2, lw=0.8, ls=(0, (2, 2)))
    ax.text(1.0, m.Ttr - C + 3, r"$T_c$" if mat == "iPP" else r"$T_g$", ha="right", fontsize=8, color=INK2)
    ax.set_title(f"{mat} ({mdl}): temperature profiles T(x)", fontsize=9, color=INK)
    ax.set_xlabel("x [mm]   (0 = mid-plane, 1 = mold wall)"); ax.set_xlim(0, 1)
axes[0].set_ylabel("T [°C]")
axes[1].legend(loc="center left", bbox_to_anchor=(1.02, 0.5), fontsize=7)
fig.tight_layout(); fig.savefig("../figures/F2_profiles.png")

# ---- F3: effect of latent heat in iPP: centre T and X ----
tt3, TT3, m3 = hist[("iPP", "M3")]; tt2, TT2, _ = hist[("iPP", "M2")]
fig, axes = plt.subplots(2, 1, figsize=(4.2, 4.4), sharex=True, gridspec_kw=dict(height_ratios=[2, 1]))
axes[0].plot(tt2, TT2[:, 0] - C, LS["M2"], color=COL["M2"], label=LBL["M2"])
axes[0].plot(tt3, TT3[:, 0] - C, LS["M3"], color=COL["M3"], label=LBL["M3"])
axes[0].axhspan(m3.Ttr - C - 2*m3.width, m3.Ttr - C + 2*m3.width, color="#e9e9e9", lw=0)
axes[0].text(0.3, m3.Ttr - C + 8, r"crystallization range ($T_c \pm 2\sigma$)", fontsize=7, color=INK2)
axes[0].set_ylabel("T(0,t) [°C]"); axes[0].legend(loc="upper right")
axes[0].set_title("iPP centre: effect of latent heat", fontsize=9, color=INK)
for xi, lab, c in [(0, "mid-plane", "#00b894"), (int(0.5*N), "x = 0.5H", "#257de0"), (int(0.9*N), "x = 0.9H", "#f47230")]:
    axes[1].plot(tt3, m3.X(TT3[:, xi]), color=c, lw=1.6, label=lab)
axes[1].set_ylabel("X (relative crystallinity)"); axes[1].set_xlabel("t [s]")
axes[1].legend(loc="lower left", bbox_to_anchor=(0.06, 0.1)); axes[1].set_xlim(0, 10)
fig.tight_layout(); fig.savefig("../figures/F3_iPP_latent.png")

# ---- F4: local cooling rate at the transition ----
fig, ax = plt.subplots(figsize=(4.2, 3.0))
rates = {}
for (mat, mdl), lab, c in [(("iPP", "M3"), r"iPP, $T_c$ = 115 °C", "#00b894"),
                           (("PC", "M2"),  r"PC, $T_g$ = 147 °C", "#257de0")]:
    tt, TT, m = hist[(mat, mdl)]
    R = []
    for i in range(N):
        Ti = TT[:, i]
        k = np.where(Ti <= m.Ttr)[0]
        if len(k) == 0 or k[0] == 0: R.append(np.nan); continue
        k = k[0]
        R.append(-(Ti[k] - Ti[k-1]) / (tt[k] - tt[k-1]))
    R = np.array(R); rates[mat] = R
    ax.semilogy(x[:N] * 1e3, R, color=c, label=lab)
ax.axvspan(0.95, 1.0, color="#efefef", lw=0)
ax.text(0.94, 6, "close to the wall:\nlimited by output interval", ha="right", fontsize=7, color=INK2)
ax.set_xlabel("x [mm]   (0 = mid-plane, 1 = mold wall)")
ax.set_ylabel("cooling rate [°C/s]"); ax.set_xlim(0, 1)
ax.set_title("Local cooling rate when passing the transition temperature", fontsize=9, color=INK)
ax.legend(loc="upper left")
fig.tight_layout(); fig.savefig("../figures/F4_transition_cooling_rate.png")
for mat, R in rates.items():
    print(f"{mat}: cooling rate at transition  centre={R[0]:.1f}  0.5H={R[N//2]:.1f}  0.9H={R[int(0.9*N)]:.1f}  0.98H={R[int(0.98*N)]:.0f} °C/s")

# centre crystallization times
X0 = m3.X(TT3[:, 0])
print(f"iPP M3 centre: X=0.05 t={tt3[np.argmax(X0>0.05)]:.2f} s, X=0.95 t={tt3[np.argmax(X0>0.95)]:.2f} s")
