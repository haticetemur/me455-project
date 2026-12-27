"""
Parameter sweeps (full models: iPP M3, PC M2), wall (A) unless stated.
N = 50 (error ~1 ms). Output: results/sweeps.csv, figures/F5, F6
"""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # outputs go to ../results and ../figures

import numpy as np, csv
from plotstyle import plt, INK, INK2
from materials import Material
from solver import solve

N = 50
MDL = {"iPP": "M3", "PC": "M2"}
COLM = {"iPP": "#00b894", "PC": "#257de0"}
rows = []

def run(mat, H=1e-3, bc="A", h_c=1000.0, **kw):
    m = Material(mat, MDL[mat], **kw)
    r = solve(m, H=H, N=N, bc=bc, h_c=h_c)
    Xc = float(m.X(np.array([m.T_eject]))[0]) if mat == "iPP" else np.nan
    return r["t_center"], r["t_avg"], Xc

def rec(param, mat, val, t):
    rows.append(dict(parameter=param, material=mat, value=val, t_centre=t[0], t_mean=t[1]))

base = {mat: run(mat) for mat in MDL}

# 1) thickness
S = [1.0, 1.5, 2.0, 3.0, 4.0]
thick = {}
for mat in MDL:
    thick[mat] = [run(mat, H=s/2*1e-3) for s in S]
    for s, t in zip(S, thick[mat]): rec("thickness_mm", mat, s, t)
    sl = np.polyfit(np.log(S), np.log([t[0] for t in thick[mat]]), 1)[0]
    print(f"Thickness {mat}: " + ", ".join(f"{s} mm→{t[0]:.2f} s" for s, t in zip(S, thick[mat])) + f" | exponent = {sl:.3f}")

# 2) T_melt, 3) T_w
TMs = {"iPP": [200, 215, 230, 245, 260], "PC": [270, 285, 300, 315, 330]}
TWs = {"iPP": [20, 30, 40, 50, 60],      "PC": [70, 80, 90, 100, 110]}
tm, tw = {}, {}
for mat in MDL:
    tm[mat] = [run(mat, Tm=v) for v in TMs[mat]]
    tw[mat] = [run(mat, Tw=v) for v in TWs[mat]]
    for v, t in zip(TMs[mat], tm[mat]): rec("T_melt_C", mat, v, t)
    for v, t in zip(TWs[mat], tw[mat]): rec("T_w_C", mat, v, t)
    print(f"T_melt {mat}: " + ", ".join(f"{v}→{t[0]:.2f}" for v, t in zip(TMs[mat], tm[mat])))
    print(f"T_w    {mat}: " + ", ".join(f"{v}→{t[0]:.2f}" for v, t in zip(TWs[mat], tw[mat])))

# 4) alpha (k ±10%)
for mat in MDL:
    for f in (0.9, 1.1):
        t = run(mat, k_scale=f); rec("k_factor", mat, f, t)
        print(f"k x{f} {mat}: {t[0]:.2f} s ({100*(t[0]-base[mat][0])/base[mat][0]:+.1f}%)")

# 5) contact resistance
HC = [500, 1000, 2000, 5000, 20000]
hc = {}
for mat in MDL:
    hc[mat] = [run(mat, bc="B", h_c=v) for v in HC]
    for v, t in zip(HC, hc[mat]): rec("h_c", mat, v, t)
    print(f"h_c {mat}: " + ", ".join(f"{v}→{t[0]:.2f}" for v, t in zip(HC, hc[mat])) + f" | (A) {base[mat][0]:.2f}")

# 6) T_c shift (iPP)
SH = [0, -10, -20]
tc = []
for d in SH:
    m = Material("iPP", "M3", Ttr_shift=d)
    r = solve(m, N=N)
    Xc_at_eject = float(m.X(np.array([m.T_eject]))[0])
    tc.append((r["t_center"], r["t_avg"], Xc_at_eject))
    rec("Tc_shift_C", "iPP", d, tc[-1])
    print(f"T_c = {115+d} °C: t_centre = {r['t_center']:.2f} s, centre X(T_eject) = {Xc_at_eject:.3f}")

with open("../results/sweeps.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

# ---- sensitivity summary: % effect of a reasonable change ----
def pct(a, b): return 100*(a-b)/b
print("\nSensitivity summary (centre t_eject, % change):")
for mat in MDL:
    b = base[mat][0]
    print(f"  {mat}: s 2→1.5 mm {pct(thick[mat][1][0], b):+.0f}% | T_melt −15 °C {pct(tm[mat][1][0], b):+.0f}% | "
          f"T_w −10 °C {pct(tw[mat][1][0], b):+.0f}% | k +10% {pct(run(mat, k_scale=1.1)[0], b):+.0f}% | "
          f"h_c 1000 vs (A) {pct(hc[mat][1][0], b):+.0f}%")

# ---- F5: thickness ----
fig, ax = plt.subplots(figsize=(4.2, 3.2))
for mat in MDL:
    ts = [t[0] for t in thick[mat]]
    ax.loglog(S, ts, "o-", color=COLM[mat], ms=5, label=f"{mat} ({MDL[mat]})")
ref = np.array(S); ax.loglog(ref, base["iPP"][0]*(ref/2)**2, "--", color=INK2, lw=1, label=r"$\propto s^2$")
ax.set_xticks(S); ax.set_xticklabels([f"{s:g}" for s in S])
ax.set_xlabel("part thickness s [mm]"); ax.set_ylabel(r"$t_{eject}$ (centre) [s]")
ax.set_title("Effect of thickness", fontsize=9, color=INK); ax.legend()
fig.tight_layout(); fig.savefig("../figures/F5_thickness.png")

# ---- F6: 4 panel ----
fig, axs = plt.subplots(2, 2, figsize=(7.2, 5.6))
for mat in MDL:
    axs[0,0].plot(np.array(TMs[mat]) - TMs[mat][2], [t[0] for t in tm[mat]], "o-", color=COLM[mat], ms=4, label=mat)
    axs[0,1].plot(np.array(TWs[mat]) - TWs[mat][2], [t[0] for t in tw[mat]], "o-", color=COLM[mat], ms=4, label=mat)
    axs[1,0].semilogx(HC, [t[0] for t in hc[mat]], "o-", color=COLM[mat], ms=4, label=mat)
    axs[1,0].axhline(base[mat][0], color=COLM[mat], lw=0.8, ls=(0, (2, 2)))
axs[0,0].set_xlabel(r"$T_{melt} - T_{melt,0}$ [°C]  (iPP: 230, PC: 300)")
axs[0,1].set_xlabel(r"$T_w - T_{w,0}$ [°C]  (iPP: 40, PC: 90)")
axs[1,0].set_xlabel(r"contact conductance $h_c$ [W/m²K]  (dashed: wall A)")
for a in (axs[0,0], axs[0,1], axs[1,0]): a.set_ylabel(r"$t_{eject}$ [s]"); a.legend()
axs[1,1].bar([115+d for d in SH], [t[0] for t in tc], width=6, color=COLM["iPP"])
for d, t in zip(SH, tc):
    axs[1,1].text(115+d, t[0]+0.1, f"{t[0]:.2f} s", ha="center", fontsize=7, color=INK)
axs[1,1].set_xticks([115+d for d in SH]); axs[1,1].set_xlabel(r"iPP crystallization temperature $T_c$ [°C]")
axs[1,1].set_ylabel(r"$t_{eject}$ [s]")
for a, ttl in zip(axs.flat, ["Melt temperature", "Mold temperature", "Contact resistance", r"$T_c$ shift (stand-in for cooling-rate effect)"]):
    a.set_title(ttl, fontsize=9, color=INK)
fig.tight_layout(); fig.savefig("../figures/F6_sweeps.png")
