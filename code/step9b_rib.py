"""
Faz 9: Kaburga (T-bağlantı) etkisi. Duvar s = 2 mm, kaburga yüksekliği 6 mm, plaka yarı genişliği 10 mm.
Kriter: parçadaki EN SICAK nokta T_eject'in altına inince çıkarma (1D'deki merkez kriterinin 2D karşılığı).
"""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # outputs go to ../results and ../figures

import numpy as np, time, csv, sys
from plotstyle import plt, INK, INK2
from materials import Material
from solver2d import make_geometry, solve2d

MODE = sys.argv[1] if len(sys.argv) > 1 else "all"
MAT = {"iPP": "M3", "PC": "M2"}

if MODE in ("conv", "all"):
    print("Izgara yakınsaması (iPP M3, b = 2 mm):")
    m = Material("iPP", "M3")
    for d in (1e-4, 5e-5, 2.5e-5):
        t0 = time.time(); r = solve2d(m, make_geometry(b=2e-3, d=d))
        print(f"  d = {d*1e6:5.1f} um: t_eject = {r['t_eject']:.3f} s, sıcak nokta (x,y) = "
              f"({r['hot_xy_mm'][0]:.2f}, {r['hot_xy_mm'][1]:.2f}) mm, enerji hatası {r['energy_error']:+.0e} [{time.time()-t0:.0f} s]")

if MODE in ("runs", "all"):
    d = 5e-5
    B = [0.0, 1.0e-3, 1.2e-3, 1.6e-3, 2.0e-3]
    rows, res = [], {}
    for mat, mdl in MAT.items():
        m = Material(mat, mdl)
        t_plate = None
        for b in B:
            r = solve2d(m, make_geometry(b=b, d=d))
            if b == 0: t_plate = r["t_eject"]
            res[(mat, b)] = r["t_eject"]
            rows.append(dict(malzeme=mat, kaburga_kalinligi_mm=b*1e3, oran_b_s=b/2e-3,
                             t_eject_s=round(r["t_eject"], 3), plakaya_gore_pct=round(100*(r["t_eject"]-t_plate)/t_plate, 1),
                             sicak_nokta_x_mm=round(r["hot_xy_mm"][0], 2), sicak_nokta_y_mm=round(r["hot_xy_mm"][1], 2)))
            print(rows[-1])
    with open("../results/rib_2d.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

    # F9: sıcaklık haritaları, plakanın çıkarma anında (iPP, b = 1.2 ve 2.0 mm)
    m = Material("iPP", "M3")
    t_snap = res[("iPP", 0.0)]
    fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.6))
    for ax, b in zip(axs, (1.2e-3, 2.0e-3)):
        geo = make_geometry(b=b, d=d)
        r = solve2d(m, geo, save_times=[t_snap], t_end=t_snap + 0.01)
        T = np.where(geo["mask"], r["saved"][t_snap] - 273.15, np.nan)
        ext = [0, geo["L"]*1e3, 0, (geo["s"] + geo["h_r"])*1e3]
        im = ax.imshow(T, origin="lower", extent=ext, cmap="Blues_r" if False else "inferno", vmin=40, vmax=130, aspect="equal")
        cs = ax.contour(geo["xc"]*1e3, geo["yc"]*1e3, T, levels=[m.T_eject-273.15, m.Ttr-273.15], colors=["white", "#9ecbff"], linewidths=1.0)
        ax.clabel(cs, fmt={m.T_eject-273.15: "90 °C", m.Ttr-273.15: "115 °C"}, fontsize=7)
        ax.set_xlim(0, 6); ax.set_ylim(0, 8)
        ax.set_title(f"iPP, kaburga b = {b*1e3:.1f} mm (b/s = {b/2e-3:.1f})\nt = {t_snap:.2f} s (düz plakanın çıkarma anı)", fontsize=8, color=INK)
        ax.set_xlabel("x [mm] (0 = kaburga ortası)"); ax.set_ylabel("y [mm]"); ax.grid(False)
    fig.colorbar(im, ax=axs, shrink=0.85).set_label("T [°C]")
    fig.savefig("../figures/F9_rib_temperature_maps.png", bbox_inches="tight")

    # F10: t_eject vs b/s
    fig, ax = plt.subplots(figsize=(4.2, 3.2))
    COLM = {"iPP": "#00b894", "PC": "#257de0"}
    for mat in MAT:
        ax.plot([b/2e-3 for b in B], [res[(mat, b)] for b in B], "o-", color=COLM[mat], ms=5, label=f"{mat} ({MAT[mat]})")
    ax.axvspan(0.5, 0.6, color="#efefef", lw=0)
    ax.text(0.55, 12.3, "tipik tasarım\nkuralı", ha="center", fontsize=7, color=INK2)
    ax.set_xlabel("kaburga / duvar kalınlık oranı  b/s  (0 = düz plaka)")
    ax.set_ylabel(r"$t_{eject}$ (en sıcak nokta) [s]")
    ax.set_title("Kaburganın soğuma süresine etkisi (s = 2 mm)", fontsize=9, color=INK); ax.legend()
    fig.tight_layout(); fig.savefig("../figures/F10_rib_ratio.png")
