"""
Faz 7: Çevrim süresi optimizasyonu (tam modeller: iPP M3, PC M2), N = 50.
Karar değişkenleri: T_melt, T_w (işlem penceresi içinde). Kalınlık: tasarım değişkeni, ayrı senaryo.
Çıkarma kriteri: merkez T <= T_eject  VE (iPP) merkez X >= 0.99
Çevrim süresi varsayımı: taban koşulda soğuma çevrimin %70'i (Mercado-Colmenero 2018)
  -> t_diğer = t_soğuma,0 * 0.3/0.7 (dolum + ütüleme + kalıp açma/kapama), sabit kabul.
"""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # outputs go to ../results and ../figures

import numpy as np, csv
from plotstyle import plt, INK, INK2
from materials import Material
from solver import solve

N = 50
MDL = {"iPP": "M3", "PC": "M2"}
WIN = {"iPP": dict(Tm=np.arange(200, 281, 10), Tw=np.arange(20, 61, 5), base=(230, 40)),
       "PC":  dict(Tm=np.arange(280, 321, 10), Tw=np.arange(80, 121, 5), base=(300, 90))}

def t_eject(mat, Tm, Tw, H=1e-3, bc="A", h_c=1000.0):
    m = Material(mat, MDL[mat], Tm=float(Tm), Tw=float(Tw))
    r = solve(m, H=H, N=N, bc=bc, h_c=h_c)
    t = r["t_center"]
    if mat == "iPP":
        X_ok = float(m.X(np.array([m.T_eject]))[0]) >= 0.99
        assert X_ok, "kristalleşme çıkarmada tamamlanmamış"
    return t

grids, rows = {}, []
for mat, w in WIN.items():
    G = np.array([[t_eject(mat, Tm, Tw) for Tm in w["Tm"]] for Tw in w["Tw"]])
    grids[mat] = G
    for i, Tw in enumerate(w["Tw"]):
        for j, Tm in enumerate(w["Tm"]):
            rows.append(dict(malzeme=mat, T_melt_C=Tm, T_w_C=Tw, t_eject_s=round(G[i, j], 3)))
with open("../results/optimization_grid.csv", "w", newline="") as f:
    wr = csv.DictWriter(f, fieldnames=list(rows[0])); wr.writeheader(); wr.writerows(rows)

# ---- senaryolar ----
summary = {}
for mat, w in WIN.items():
    Tm0, Tw0 = w["base"]
    t0 = t_eject(mat, Tm0, Tw0)
    t_other = t0 * 0.3 / 0.7
    Tm_b, Tw_b = w["Tm"].min(), w["Tw"].min()
    sc = [("Taban", Tm0, Tw0, 1e-3, "A"),
          ("En iyi işlem\n(min $T_{melt}$, min $T_w$)", Tm_b, Tw_b, 1e-3, "A"),
          ("+ tasarım:\ns = 1.5 mm", Tm_b, Tw_b, 0.75e-3, "A"),
          ("Taban, gerçekçi\ntemas ($h_c$=1000)", Tm0, Tw0, 1e-3, "B")]
    res = []
    for name, Tm, Tw, H, bc in sc:
        t = t_eject(mat, Tm, Tw, H=H, bc=bc)
        res.append((name, Tm, Tw, H, bc, t, t + t_other))
    summary[mat] = (res, t_other)
    print(f"\n{mat}: t_diğer (varsayım) = {t_other:.2f} s")
    for name, Tm, Tw, H, bc, t, tc in res:
        print(f"  {name.replace(chr(10),' '):38s} Tm={Tm} Tw={Tw} s={2*H*1e3:.1f}mm {bc}: "
              f"t_soğuma={t:.2f} s ({100*(t-res[0][5])/res[0][5]:+.1f}%), t_çevrim={tc:.2f} s ({100*(tc-res[0][6])/res[0][6]:+.1f}%)")
    i_min = np.unravel_index(np.argmin(grids[mat]), grids[mat].shape)
    print(f"  ızgaradaki minimum: T_w={w['Tw'][i_min[0]]}, T_melt={w['Tm'][i_min[1]]} -> {grids[mat][i_min]:.2f} s")
    # hangisi daha etkili: pencerenin tamamında T_melt ve T_w aralığı
    G = grids[mat]; j0 = list(w["Tm"]).index(Tm0); i0 = list(w["Tw"]).index(Tw0)
    print(f"  pencere boyunca: T_melt etkisi {G[i0,0]:.2f}..{G[i0,-1]:.2f} s, T_w etkisi {G[0,j0]:.2f}..{G[-1,j0]:.2f} s")

# ---- F7: kontur haritaları ----
fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.2))
for ax, (mat, w) in zip(axs, WIN.items()):
    G = grids[mat]
    cs = ax.contourf(w["Tm"], w["Tw"], G, levels=12, cmap="Blues")
    cl = ax.contour(w["Tm"], w["Tw"], G, levels=6, colors="white", linewidths=0.6)
    ax.clabel(cl, fmt="%.1f s", fontsize=7)
    ax.plot(*w["base"], "o", ms=7, mfc="white", mec=INK, label="taban", zorder=5)
    ax.plot(w["Tm"].min(), w["Tw"].min(), "s", ms=8, mfc="#f2a600", mec=INK, label="en iyi (pencere içi)", clip_on=False, zorder=5)
    ax.set_xlabel(r"$T_{melt}$ [°C]"); ax.set_ylabel(r"$T_w$ [°C]")
    ax.set_title(f"{mat} ({MDL[mat]}): $t_{{eject}}$ [s], s = 2 mm", fontsize=9, color=INK)
    ax.grid(False)
    fig.colorbar(cs, ax=ax, shrink=0.9).set_label(r"$t_{eject}$ [s]")
axs[0].legend(loc="upper left", fontsize=7, frameon=True)
fig.tight_layout(); fig.savefig("../figures/F7_process_window.png")

# ---- F8: senaryo karşılaştırması (çevrim süresi, yığılmış: soğuma + diğer) ----
fig, axs = plt.subplots(1, 2, figsize=(7.6, 3.4), sharey=True)
for ax, mat in zip(axs, WIN):
    res, t_other = summary[mat]
    names = [r[0] for r in res]; tcool = [r[5] for r in res]
    y = np.arange(len(res))[::-1]
    ax.barh(y, tcool, color="#257de0", height=0.55, label="soğuma (model)")
    ax.barh(y, [t_other]*len(res), left=tcool, color="#c9d9ef", height=0.55,
            edgecolor="white", linewidth=2, label="diğer (varsayım)")
    for yi, r in zip(y, res):
        ax.text(r[6] + 0.2, yi, f"{r[6]:.1f} s ({100*(r[6]-res[0][6])/res[0][6]:+.0f}%)" if r is not res[0] else f"{r[6]:.1f} s",
                va="center", fontsize=7, color=INK)
    ax.set_yticks(y); ax.set_yticklabels(names, fontsize=7)
    ax.set_xlabel("çevrim süresi [s]"); ax.set_title(f"{mat}", fontsize=9, color=INK)
    ax.set_xlim(0, max(r[6] for r in res) * 1.3); ax.grid(axis="y", visible=False)
for ax in axs: ax.set_axisbelow(True)
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, l, loc="upper center", ncol=2, fontsize=7, bbox_to_anchor=(0.5, 1.0))
fig.tight_layout(rect=(0, 0, 1, 0.93)); fig.savefig("../figures/F8_cycle_scenarios.png")
