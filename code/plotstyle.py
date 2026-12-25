"""Ortak grafik stili (statik PNG, açık zemin). Model renkleri sabit sırada, asla döngü değil."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

COL = {"M1": "#257de0", "M2": "#f47230", "M3": "#00b894", "M0p": "#f2a600"}   # kategorik slot 1-4
LS  = {"M1": "-", "M2": "--", "M3": "-", "M0p": ":"}                          # ikincil kodlama
LBL = {"M1": "M1: sabit özellik", "M2": r"M2: $c_p(T)$, $k(T)$",
       "M3": "M3: M2 + gizli ısı", "M0p": "M0′: eşdeğer sabit $c_p$"}
INK, INK2, GRID = "#1a1a1a", "#6b6b6b", "#e3e3e3"

plt.rcParams.update({
    "figure.dpi": 100, "savefig.dpi": 300, "font.size": 9,
    "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "lines.linewidth": 2.0, "legend.frameon": False, "legend.fontsize": 8,
})
