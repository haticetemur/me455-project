"""
Faz 4, Adım 3: Entalpi çözücüsünün testleri
  T1b: entalpi kodu M1'de step1 sonucunu tekrar üretiyor mu?
  T4 : enerji dengesi  E(0) - E(t) = Q_duvar
  T5 : cp_eff (T formu) ile entalpi yöntemi -> gizli ısı kaybı
  T2b: M3 (iPP) için ızgara yakınsaması
"""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))  # outputs go to ../results and ../figures

import numpy as np
from materials import Material
from solver import solve
from step1_m0_m1 import t_eject_M0

print("T1b: entalpi kodu, M1, N=50")
for name in ("iPP", "PC"):
    m = Material(name, "M1")
    r = solve(m, N=50)
    a = m.k_bar / (m.rho * m.cp_bar)
    t0 = t_eject_M0(1e-3, a, m.T_melt, m.T_w, m.T_eject, "center")
    print(f"  {name}: entalpi FDM {r['t_center']:.4f} s, M0 {t0:.4f} s, fark {100*(r['t_center']-t0)/t0:+.3f}%")

print("\nT4: enerji dengesi (göreli hata = (E0 - E - Q)/E0), N=50")
for name in ("iPP", "PC"):
    for model in ("M1", "M2", "M3"):
        if name == "PC" and model == "M3": continue
        r = solve(Material(name, model), N=50)
        print(f"  {name} {model}: {r['energy_error']:+.2e}")

print("\nT5: cp_eff (T formu) vs entalpi, iPP M3, ayni t'de (t = 15 s) enerji hatası ve t_eject")
m = Material("iPP", "M3")
for N in (25, 50, 100):
    re = solve(m, N=N, method="enthalpy")
    rc = solve(m, N=N, method="cpeff")
    re15 = solve(m, N=N, method="enthalpy", t_end=15.0)
    rc15 = solve(m, N=N, method="cpeff",    t_end=15.0)
    lost = rc15["energy_error"] * rc15["E0"]
    latent = m.rho * m.dH * 1e-3                       # yarım plakadaki toplam gizli ısı [J/m2]
    print(f"  N={N:3d}: t_merkez entalpi {re['t_center']:.3f} s | cp_eff {rc['t_center']:.3f} s"
          f" | enerji hatası entalpi {re15['energy_error']:+.1e}, cp_eff {rc15['energy_error']:+.2e}"
          f" (gizli ısının %{100*abs(lost)/latent:.1f}'i)")

print("\nT2b: M3 iPP ızgara yakınsaması (entalpi)")
ts = []
for N in (25, 50, 100, 200, 400):
    r = solve(m, N=N)
    ts.append(r["t_center"])
    print(f"  N={N:4d}: t_merkez = {r['t_center']:.5f} s, t_ort = {r['t_avg']:.5f} s, adım = {r['steps']}")
d = np.abs(np.diff(ts))
print("  ardışık farklar:", " ".join(f"{x:.2e}" for x in d))
print("  gözlenen mertebe:", " ".join(f"{np.log2(d[i]/d[i+1]):.2f}" for i in range(len(d)-1)))
