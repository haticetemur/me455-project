"""
Tests T6 and T7:
  T6: stability -> Fo_d = 0.45 (stable) and 0.55 (unstable), M1 iPP
  T7: boundary condition (B), contact resistance
      a) very large h_c -> must approach (A)
      b) Bi = 5: compare with the series solution, Incropera Eq. 5.39
         theta = sum C_n exp(-zeta_n^2 Fo) cos(zeta_n xi),
         zeta_n tan(zeta_n) = Bi,  C_n = 4 sin(zeta_n) / (2 zeta_n + sin(2 zeta_n))
"""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # outputs go to ../results and ../figures

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from materials import Material
from solver import solve

H = 1.0e-3
m = Material("iPP", "M1")
alpha = m.k_bar / (m.rho * m.cp_bar)

# ---------------- T6 ----------------
print("T6: stability (M1 iPP, N = 20, t = 2 s)")
fig, axes = plt.subplots(1, 2, figsize=(8, 3.2), dpi=200, sharey=False)
for ax, Fo in zip(axes, (0.45, 0.55)):
    r = solve(m, H=H, N=20, Fo_d=Fo, t_end=2.0, method="cpeff")
    re = solve(m, H=H, N=20, Fo_d=Fo, t_end=2.0)
    x = np.linspace(0, H, 21) * 1e3
    T = r["T"] - 273.15
    status = "unstable" if "blew_up_at_step" in r else "stable"
    print(f"  Fo_d = {Fo}: T form {r['steps']} steps, max|T| = {np.max(np.abs(T)):.3g} °C -> {status}"
          f" | enthalpy form: {'left the table, stopped (step ' + str(re['blew_up_at_step']) + ')' if re.get('out_of_table') else 'stable'}")
    ax.plot(x, np.clip(T,-1e4,1e4) if Fo>0.5 else T, "o-", ms=3, color="#1f4e79" if Fo < 0.5 else "#b22222")
    ax.set_title(rf"$\mathrm{{Fo}}_\Delta = {Fo}$ ({status})", fontsize=10)
    ax.set_xlabel(r"$x$ [mm] (0 = centre, 1 = wall)")
    ax.grid(lw=0.3)
axes[0].set_ylabel(r"$T$ [°C]")
fig.suptitle("T6: stability limit of the explicit method (iPP, M1, t = 2 s)", fontsize=10)
fig.tight_layout()
fig.savefig("../figures/T6_stability.png")

# ---------------- T7a ----------------
print("\nT7a: (B) -> (A) as h_c grows (M1 iPP, N = 50)")
rA = solve(m, H=H, N=50)
print(f"  (A) isothermal wall  : t_centre = {rA['t_center']:.4f} s")
for hc in (1e3, 1e4, 1e5, 1e6):
    r = solve(m, H=H, N=50, bc="B", h_c=hc)
    Bi = hc * H / m.k_bar
    print(f"  (B) h_c = {hc:8.0e}, Bi = {Bi:8.1f}: t_centre = {r['t_center']:.4f} s "
          f"({100*(r['t_center']-rA['t_center'])/rA['t_center']:+.2f}%)")

# ---------------- T7b ----------------
def zetas(Bi, n):
    z = []
    for j in range(n):
        lo, hi = j*np.pi + 1e-12, j*np.pi + np.pi/2 - 1e-12
        for _ in range(200):
            mid = 0.5*(lo+hi)
            if mid*np.tan(mid) - Bi < 0: lo = mid
            else: hi = mid
        z.append(0.5*(lo+hi))
    return np.array(z)

def theta_center_robin(Fo, Bi, n=200):
    z = zetas(Bi, n)
    C = 4*np.sin(z) / (2*z + np.sin(2*z))
    return np.sum(C*np.exp(-z**2*Fo))

Bi = 5.0
hc = Bi * m.k_bar / H
z1 = zetas(Bi, 1)[0]
print(f"\nT7b: Bi = {Bi} (h_c = {hc:.0f} W/m2K)")
print(f"  zeta_1 (root of zeta tan zeta = Bi) = {z1:.4f}   [Incropera Table 5.1: 1.3138]")
theta_e = (m.T_eject - m.T_w) / (m.T_melt - m.T_w)
lo, hi = 1e-4, 20.0
for _ in range(200):
    mid = 0.5*(lo+hi)
    if theta_center_robin(mid, Bi) > theta_e: lo = mid
    else: hi = mid
t_an = 0.5*(lo+hi) * H**2 / alpha
for N in (50, 100):
    r = solve(m, H=H, N=N, bc="B", h_c=hc)
    print(f"  N = {N:3d}: FDM t_centre = {r['t_center']:.4f} s, analytical = {t_an:.4f} s, "
          f"difference = {100*(r['t_center']-t_an)/t_an:+.3f}%, energy error = {r['energy_error']:+.1e}")
print(f"  ratio to (A): {t_an/rA['t_center']:.3f}  (estimate (pi/2 / zeta_1)^2 = {(np.pi/2/z1)**2:.3f})")
print("\nFigure: figures/T6_stability.png")
