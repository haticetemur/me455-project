"""
Live demo: compare two (or more) cooling cases and report the ejection time.

Examples (run from the repository root):
  python code/demo.py                                  # iPP vs PC, default conditions
  python code/demo.py --material iPP --thickness 2 3   # effect of wall thickness
  python code/demo.py --material iPP --Tw 20 40 60     # effect of mold temperature
  python code/demo.py --material iPP --model M1 M3     # effect of latent heat / T-dependent properties
  python code/demo.py --material PC  --hc 1000         # contact resistance (BC B) instead of isothermal wall
  python code/demo.py --interactive                    # slider window (thickness, T_melt, T_w)

Models: M1 constant properties | M2 cp(T), k(T) | M3 = M2 + crystallization latent heat (iPP only)
"""
import argparse, itertools, os, time
import numpy as np
import matplotlib
from materials import Material
from solver import solve

C = 273.15
COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600"]


def run_case(mat, model, s_mm, Tm, Tw, hc, N=50):
    m = Material(mat, model, Tm=Tm, Tw=Tw)
    bc = "A" if hc is None else "B"
    r = solve(m, H=s_mm / 2 * 1e-3, N=N, bc=bc, h_c=hc or 1000.0)
    t_end = 1.4 * r["t_center"]
    times = list(np.round(np.linspace(t_end / 200, t_end, 200), 6))
    rh = solve(m, H=s_mm / 2 * 1e-3, N=N, bc=bc, h_c=hc or 1000.0, t_end=t_end, save_times=times)
    tt = np.array([0.0] + sorted(rh["saved"]))
    Tc = np.array([m.T_melt] + [rh["saved"][k][0] for k in sorted(rh["saved"])]) - C
    return m, r, tt, Tc


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--material", nargs="+", default=["iPP", "PC"], choices=["iPP", "PC"])
    p.add_argument("--model", nargs="+", default=None, help="M1, M2, M3 (default: M3 for iPP, M2 for PC)")
    p.add_argument("--thickness", nargs="+", type=float, default=[2.0], help="wall thickness s [mm]")
    p.add_argument("--Tmelt", nargs="+", type=float, default=[None], help="melt temperature [degC]")
    p.add_argument("--Tw", nargs="+", type=float, default=[None], help="mold wall temperature [degC]")
    p.add_argument("--hc", nargs="+", type=float, default=[None], help="contact conductance [W/m2K]; omit for isothermal wall")
    p.add_argument("--interactive", action="store_true")
    p.add_argument("--save", default="../figures/demo_comparison.png")
    a = p.parse_args()

    if a.interactive:
        return interactive()
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    cases = []
    for mat, s, Tm, Tw, hc in itertools.product(a.material, a.thickness, a.Tmelt, a.Tw, a.hc):
        models = a.model or ["M3" if mat == "iPP" else "M2"]
        for mdl in models:
            if mat == "PC" and mdl == "M3":
                mdl = "M2"  # PC has no latent heat
            cases.append((mat, mdl, s, Tm, Tw, hc))

    fig, ax = plt.subplots(figsize=(6, 3.8), dpi=150)
    print(f"{'case':44s} {'t_eject centre [s]':>18s} {'t_eject mean [s]':>16s}")
    for i, (mat, mdl, s, Tm, Tw, hc) in enumerate(cases):
        t0 = time.time()
        m, r, tt, Tc = run_case(mat, mdl, s, Tm, Tw, hc)
        lab = (f"{mat} {mdl}, s={s:g} mm, Tm={m.T_melt-C:.0f}, Tw={m.T_w-C:.0f} °C"
               + ("" if hc is None else f", hc={hc:.0f}"))
        print(f"{lab:44s} {r['t_center']:18.2f} {r['t_avg']:16.2f}   ({time.time()-t0:.1f} s)")
        c = COLORS[i % len(COLORS)]
        ax.plot(tt, Tc, color=c, lw=2, label=f"{lab}\n  t_eject = {r['t_center']:.2f} s")
        ax.axhline(m.T_eject - C, color=c, lw=0.8, ls=":")
        ax.plot(r["t_center"], m.T_eject - C, "o", color=c, ms=6)
    ax.set_xlabel("time t [s]"); ax.set_ylabel("centre temperature T(0,t) [°C]")
    ax.set_title("Centre cooling curves (dotted: ejection temperature)", fontsize=9)
    ax.grid(lw=0.3); ax.legend(fontsize=6.5, frameon=False)
    fig.tight_layout()
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), a.save)
    fig.savefig(out); print(f"figure saved: {os.path.normpath(out)}")


def interactive():
    import matplotlib.pyplot as plt
    from matplotlib.widgets import Slider, RadioButtons
    fig = plt.figure(figsize=(8, 5))
    ax = fig.add_axes([0.08, 0.35, 0.62, 0.58])
    rax = fig.add_axes([0.76, 0.6, 0.2, 0.3]); radio = RadioButtons(rax, ["iPP M3", "iPP M1", "PC M2"])
    s_sl = Slider(fig.add_axes([0.15, 0.20, 0.55, 0.03]), "s [mm]", 1.0, 4.0, valinit=2.0, valstep=0.25)
    tm_sl = Slider(fig.add_axes([0.15, 0.14, 0.55, 0.03]), "ΔT_melt [°C]", -30, 30, valinit=0, valstep=5)
    tw_sl = Slider(fig.add_axes([0.15, 0.08, 0.55, 0.03]), "ΔT_w [°C]", -20, 20, valinit=0, valstep=5)
    ref = {}

    def update(_=None):
        mat, mdl = radio.value_selected.split()
        m0 = Material(mat, mdl)
        m, r, tt, Tc = run_case(mat, mdl, s_sl.val, m0.T_melt - C + tm_sl.val, m0.T_w - C + tw_sl.val, None, N=40)
        ax.cla()
        if radio.value_selected in ref:
            ax.plot(*ref[radio.value_selected], color="0.7", lw=1.5, label="reference (defaults)")
        ax.plot(tt, Tc, color="#257de0", lw=2, label="current case")
        ax.axhline(m.T_eject - C, color="0.4", ls=":", lw=0.8)
        ax.plot(r["t_center"], m.T_eject - C, "o", color="#257de0")
        ax.set_title(f"{mat} {mdl}: t_eject (centre) = {r['t_center']:.2f} s", fontsize=10)
        ax.set_xlabel("t [s]"); ax.set_ylabel("T(0,t) [°C]"); ax.grid(lw=0.3); ax.legend(fontsize=8)
        if s_sl.val == 2.0 and tm_sl.val == 0 and tw_sl.val == 0:
            ref[radio.value_selected] = (tt, Tc)
        fig.canvas.draw_idle()

    for w in (s_sl, tm_sl, tw_sl): w.on_changed(update)
    radio.on_clicked(update)
    update(); plt.show()


if __name__ == "__main__":
    main()
