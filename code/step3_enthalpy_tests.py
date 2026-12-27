"""
Tests of the enthalpy solver
  T1b: does the enthalpy code reproduce step1 for M1?
  T4 : energy balance  E(0) - E(t) = Q_wall
  T5 : cp_eff (temperature form) vs enthalpy method -> lost latent heat
  T2b: grid convergence for M3 (iPP)
"""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # outputs go to ../results and ../figures

import numpy as np
from materials import Material
from solver import solve
from step1_m0_m1 import t_eject_M0

print("T1b: enthalpy code, M1, N=50")
for name in ("iPP", "PC"):
    m = Material(name, "M1")
    r = solve(m, N=50)
    a = m.k_bar / (m.rho * m.cp_bar)
    t0 = t_eject_M0(1e-3, a, m.T_melt, m.T_w, m.T_eject, "center")
    print(f"  {name}: enthalpy FDM {r['t_center']:.4f} s, M0 {t0:.4f} s, difference {100*(r['t_center']-t0)/t0:+.3f}%")

print("\nT4: energy balance (relative error = (E0 - E - Q)/E0), N=50")
for name in ("iPP", "PC"):
    for model in ("M1", "M2", "M3"):
        if name == "PC" and model == "M3": continue
        r = solve(Material(name, model), N=50)
        print(f"  {name} {model}: {r['energy_error']:+.2e}")

print("\nT5: cp_eff (temperature form) vs enthalpy, iPP M3: energy error at t = 15 s and t_eject")
m = Material("iPP", "M3")
for N in (25, 50, 100):
    re = solve(m, N=N, method="enthalpy")
    rc = solve(m, N=N, method="cpeff")
    re15 = solve(m, N=N, method="enthalpy", t_end=15.0)
    rc15 = solve(m, N=N, method="cpeff",    t_end=15.0)
    lost = rc15["energy_error"] * rc15["E0"]
    latent = m.rho * m.dH * 1e-3                       # total latent heat in the half plate [J/m2]
    print(f"  N={N:3d}: t_centre enthalpy {re['t_center']:.3f} s | cp_eff {rc['t_center']:.3f} s"
          f" | energy error: enthalpy {re15['energy_error']:+.1e}, cp_eff {rc15['energy_error']:+.2e}"
          f" ({100*abs(lost)/latent:.1f} % of the latent heat)")

print("\nT2b: M3 iPP grid convergence (enthalpy)")
ts = []
for N in (25, 50, 100, 200, 400):
    r = solve(m, N=N)
    ts.append(r["t_center"])
    print(f"  N={N:4d}: t_centre = {r['t_center']:.5f} s, t_mean = {r['t_avg']:.5f} s, steps = {r['steps']}")
d = np.abs(np.diff(ts))
print("  successive differences:", " ".join(f"{x:.2e}" for x in d))
print("  observed order:", " ".join(f"{np.log2(d[i]/d[i+1]):.2f}" for i in range(len(d)-1)))
